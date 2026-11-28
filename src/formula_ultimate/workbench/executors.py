"""Study executors: run one existing Level-0 model and report its result.

An executor takes resolved parameters and a seed, calls the model through its
public API and returns a ``StudyResult``. It never clamps or retries. Model
input errors raise ``ModelInputError`` so the run manager records the run as
``invalid``; a numerically invalid model outcome is returned with status
``invalid`` and its reason. Any other exception propagates and the run
manager records it as ``failed``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Callable, Mapping

from formula_ultimate.workbench.studies import (
    CIRCUIT_CATALOG_PATH,
    FULL_RACE_CIRCUIT_ID,
    StudySpec,
    full_race_inputs,
)


class ModelInputError(ValueError):
    """The model rejected its inputs before running."""


class StudyNotMappedError(RuntimeError):
    """The study has a schema but no model mapping yet."""


@dataclass(frozen=True, slots=True)
class StudyResult:
    status: str  # "completed" or "invalid"
    outcome: str
    reason: str
    metrics: dict[str, float | None]
    replay: dict[str, Any]
    time_s: list[float]
    channels: dict[str, dict[str, Any]]  # name -> {"unit", "values"}
    error: str | None = None
    residuals: dict[str, Any] = field(default_factory=dict)


def _finite_or_none(value: float | None) -> float | None:
    if value is None:
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def run_full_race_study(study: StudySpec, parameters: Mapping[str, float], seed: int) -> StudyResult:
    from formula_ultimate.physics.race import RaceInputError, run_full_race
    from formula_ultimate.physics.thermal import ThermalInputError

    try:
        inputs = full_race_inputs(parameters, seed)
    except (RaceInputError, ThermalInputError, ValueError) as exc:
        raise ModelInputError(f"{type(exc).__name__}: {exc}") from exc
    try:
        result = run_full_race(**inputs)
    except (RaceInputError, ThermalInputError) as exc:
        raise ModelInputError(f"{type(exc).__name__}: {exc}") from exc

    steps = result.telemetry
    final = result.final_state
    initial_temperature_k = inputs["vehicle"].initial_temperature_k

    # Zero-order hold: sample i is the state at the start of step i with that
    # step's applied quantities; the final sample holds the end state with
    # the last step's applied quantities.
    time_s = [s.start_time_s for s in steps]
    distance = [s.start_distance_m for s in steps]
    speed = [s.start_speed_mps for s in steps]
    energy = [inputs["vehicle"].initial_onboard_energy_j] + [s.remaining_energy_j for s in steps[:-1]]
    temperature = [initial_temperature_k] + [s.end_temperature_k for s in steps[:-1]]
    derating = [s.start_derating_factor for s in steps]
    force = [s.applied_tractive_force_n for s in steps]
    residual = [s.energy_accounting_residual_j for s in steps]
    if steps:
        time_s.append(final.time_s)
        distance.append(final.distance_m)
        speed.append(final.speed_mps)
        energy.append(final.remaining_energy_j)
        temperature.append(final.thermal_state.temperature_k)
        derating.append(derating[-1])
        force.append(force[-1])
        residual.append(residual[-1])

    channels = {
        "distance_m": {"unit": "m", "values": distance},
        "speed_mps": {"unit": "m/s", "values": speed},
        "remaining_energy_j": {"unit": "J", "values": energy},
        "temperature_k": {"unit": "K", "values": temperature},
        "derating_factor": {"unit": "1", "values": derating},
        "applied_tractive_force_n": {"unit": "N", "values": force},
        "energy_accounting_residual_j": {"unit": "J", "values": residual},
    }

    abs_residuals = [abs(s.energy_accounting_residual_j) for s in steps]
    metrics = {
        "race_time_s": final.time_s if result.outcome == "finished" else None,
        "distance_m": final.distance_m,
        "consumed_energy_j": result.consumed_energy_j,
        "remaining_energy_j": final.remaining_energy_j,
        "final_speed_mps": final.speed_mps,
        "maximum_temperature_k": max([initial_temperature_k] + [s.end_temperature_k for s in steps]),
        "minimum_derating_factor": min(derating) if derating else None,
        "maximum_abs_energy_residual_j": max(abs_residuals) if abs_residuals else 0.0,
    }

    replay = {
        "model": study.model,
        "model_version": result.replay.model_version,
        "schema_version": result.replay.schema_version,
        "circuit_id": result.replay.circuit_id,
        "layout_reference": result.replay.layout_reference,
        "vehicle_id": result.replay.vehicle_id,
        "time_step_s": result.replay.time_step_s,
        "timeout_s": result.replay.timeout_s,
        "random_seed": result.replay.random_seed,
        "event_bisection_iterations": result.replay.event_bisection_iterations,
        "stochastic_draw_count": result.replay.stochastic_draw_count,
        "step_count": len(steps),
    }
    residuals = {
        "maximum_abs_energy_accounting_residual_j": metrics["maximum_abs_energy_residual_j"],
        "terminal_energy_boundary_residual_j": result.terminal_energy_boundary_residual_j,
        "finish_distance_residual_m": result.finish_distance_residual_m,
        "depletion_energy_residual_j": result.depletion_energy_residual_j,
    }

    invalid = result.outcome == "invalid"
    return StudyResult(
        status="invalid" if invalid else "completed",
        outcome=result.outcome,
        reason=result.reason,
        metrics=metrics,
        replay=replay,
        time_s=time_s,
        channels=channels,
        error=result.reason if invalid else None,
        residuals=residuals,
    )


DIGITAL_RACE_SECTOR_FRACTIONS = (0.3, 0.4, 0.3)
DIGITAL_RACE_TRAFFIC_EVENT = (1, 0)  # (lap index, sector index)


def digital_race_inputs(parameters: Mapping[str, float], seed: int):
    """Map resolved ``digital_race`` parameters to ``run_digital_race`` inputs.

    Three sectors share the schema rates; one pace command per published lap;
    the weather multiplier applies to every sector from lap ``race_laps // 2``
    onwards; one traffic event at ``DIGITAL_RACE_TRAFFIC_EVENT``. Model input
    errors propagate unchanged.
    """
    from formula_ultimate.physics.circuit import load_circuit_catalog
    from formula_ultimate.physics.digital_race import (
        DigitalRaceControl,
        DigitalRaceScenario,
        DigitalRaceSector,
        DigitalRaceStrategy,
        DigitalRaceVehicle,
        LapStrategyCommand,
        TrafficCondition,
        TrafficEvent,
        WeatherCondition,
        WeatherEvent,
    )

    p = parameters
    circuit = next(
        c for c in load_circuit_catalog(CIRCUIT_CATALOG_PATH)
        if c.circuit_id == FULL_RACE_CIRCUIT_ID
    )
    sectors = tuple(
        DigitalRaceSector(
            sector_id=f"sector-{index + 1}",
            lap_fraction=fraction,
            base_speed_mps=p["base_speed_mps"],
            base_energy_j_per_m=p["base_energy_j_per_m"],
            degradation_per_m=p["degradation_per_m"],
            damage_per_m=p["damage_per_m"],
        )
        for index, fraction in enumerate(DIGITAL_RACE_SECTOR_FRACTIONS)
    )
    strategy = DigitalRaceStrategy(
        strategy_id="workbench-constant-pace",
        lap_commands=tuple(
            LapStrategyCommand(f"lap-{lap + 1}", p["pace_factor"])
            for lap in range(circuit.race_laps)
        ),
    )
    weather = WeatherCondition("workbench-weather", speed_multiplier=p["weather_speed_multiplier"])
    traffic = TrafficCondition("workbench-traffic", delay_s=p["traffic_delay_s"])
    weather_events = tuple(
        WeatherEvent(lap, sector, weather)
        for lap in range(circuit.race_laps // 2, circuit.race_laps)
        for sector in range(len(sectors))
    )
    traffic_events = (
        (TrafficEvent(*DIGITAL_RACE_TRAFFIC_EVENT, traffic),)
        if circuit.race_laps > DIGITAL_RACE_TRAFFIC_EVENT[0] else ()
    )
    scenario = DigitalRaceScenario(
        scenario_id="workbench-digital-race",
        sectors=sectors,
        strategy=strategy,
        weather_events=weather_events,
        traffic_events=traffic_events,
    )
    vehicle = DigitalRaceVehicle(
        vehicle_id="workbench-digital-race",
        initial_onboard_energy_j=p["initial_onboard_energy_j"],
        auxiliary_power_w=p["auxiliary_power_w"],
        initial_degradation=0.0,
        degradation_limit=p["degradation_limit"],
        degradation_speed_loss_per_unit=p["degradation_speed_loss_per_unit"],
        initial_damage=0.0,
        damage_limit=p["damage_limit"],
        base_reliability_hazard_per_s=p["base_reliability_hazard_per_s"],
        hazard_degradation_coefficient=0.0,
        hazard_damage_coefficient=0.0,
        hazard_pace_exponent=p["hazard_pace_exponent"],
    )
    control = DigitalRaceControl(timeout_s=p["timeout_s"], random_seed=int(seed))
    return {"circuit": circuit, "scenario": scenario, "vehicle": vehicle, "control": control}


def run_digital_race_study(study: StudySpec, parameters: Mapping[str, float], seed: int) -> StudyResult:
    from formula_ultimate.physics.digital_race import DigitalRaceInputError, run_digital_race

    try:
        inputs = digital_race_inputs(parameters, seed)
        result = run_digital_race(**inputs)
    except DigitalRaceInputError as exc:
        raise ModelInputError(f"{type(exc).__name__}: {exc}") from exc

    events = result.telemetry
    final = result.final_state
    vehicle = inputs["vehicle"]

    # Sample 0 is the start state; sample i > 0 is the end of event i - 1 with
    # that event's applied quantities (pace, speed, lap, residual).
    time_s = [0.0] + [e.start_time_s + e.executed_duration_s for e in events]
    # The model advances distance by exactly this sum, in this order.
    distance = [0.0]
    for e in events:
        distance.append(distance[-1] + e.executed_distance_m)
    first = events[0] if events else None
    channels = {
        "distance_m": {"unit": "m", "values": distance},
        "speed_mps": {"unit": "m/s", "values": [
            first.effective_travel_speed_mps if first else 0.0
        ] + [e.effective_travel_speed_mps for e in events]},
        "remaining_energy_j": {"unit": "J", "values": [vehicle.initial_onboard_energy_j]
                               + [e.end_remaining_energy_j for e in events]},
        "degradation": {"unit": "1", "values": [vehicle.initial_degradation]
                        + [e.end_degradation for e in events]},
        "damage": {"unit": "1", "values": [vehicle.initial_damage] + [e.end_damage for e in events]},
        "pace_factor": {"unit": "1", "values": [first.pace_factor if first else 0.0]
                        + [e.pace_factor for e in events]},
        "lap_index": {"unit": "1", "values": [0] + [e.lap_index for e in events]},
        "energy_accounting_residual_j": {"unit": "J", "values": [0.0]
                                         + [e.energy_accounting_residual_j for e in events]},
    }

    abs_residuals = [abs(e.energy_accounting_residual_j) for e in events]
    metrics = {
        "race_time_s": final.time_s if result.outcome == "finished" else None,
        "distance_m": final.distance_m,
        "consumed_energy_j": result.consumed_energy_j,
        "final_degradation": final.degradation,
        "final_damage": final.damage,
        "completed_laps": float(final.completed_laps),
    }
    replay = {
        "model": study.model,
        "model_version": result.replay.model_version,
        "schema_version": result.replay.schema_version,
        "circuit_id": result.replay.circuit_id,
        "layout_reference": result.replay.layout_reference,
        "scenario_id": result.replay.scenario_id,
        "vehicle_id": result.replay.vehicle_id,
        "strategy_id": result.replay.strategy_id,
        "failure_mode": result.failure_mode,
        "sector_lap_fractions": list(DIGITAL_RACE_SECTOR_FRACTIONS),
        "weather_event_count": len(result.replay.weather_schedule),
        "traffic_schedule": [list(item) for item in result.replay.traffic_schedule],
        "random_seed": result.replay.random_seed,
        "entered_event_count": result.replay.entered_event_count,
        "stochastic_draw_count": result.replay.stochastic_draw_count,
    }
    residuals = {
        "maximum_abs_energy_accounting_residual_j": max(abs_residuals) if abs_residuals else 0.0,
        "total_energy_accounting_residual_j": result.total_energy_accounting_residual_j,
        "finish_distance_residual_m": result.finish_distance_residual_m,
        "maximum_abs_distance_accounting_residual_m": max(
            (abs(e.distance_accounting_residual_m) for e in events), default=0.0
        ),
    }

    invalid = result.outcome == "invalid"
    return StudyResult(
        status="invalid" if invalid else "completed",
        outcome=result.outcome,
        reason=result.reason,
        metrics=metrics,
        replay=replay,
        time_s=time_s,
        channels=channels,
        error=result.reason if invalid else None,
        residuals=residuals,
    )


def _not_mapped(study: StudySpec, parameters: Mapping[str, float], seed: int) -> StudyResult:
    raise StudyNotMappedError(
        f"study {study.study_id} has a parameter schema but no model mapping yet"
    )


Executor = Callable[[StudySpec, Mapping[str, float], int], StudyResult]

EXECUTORS: dict[str, Executor] = {
    "full_race": run_full_race_study,
    "digital_race": run_digital_race_study,
    "corridor_lap": _not_mapped,
}
