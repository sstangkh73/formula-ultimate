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
import copy
import json
from functools import lru_cache
import math
from typing import Any, Callable, Mapping

from formula_ultimate.workbench.studies import (
    CIRCUIT_CATALOG_PATH,
    FULL_RACE_CIRCUIT_ID,
    REPOSITORY_ROOT,
    StudySpec,
    aero_lap_inputs,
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


CORRIDOR_LAP_CONFIG_PATH = (
    REPOSITORY_ROOT / "config" / "vehicle" / "integrated_level0_lap_gate_v1.json"
)
CORRIDOR_LAP_VEHICLE_ROOT = REPOSITORY_ROOT / "config" / "vehicle"
CORRIDOR_LAP_PARAMETERS = (
    "throttle",
    "heading_gain",
    "cross_track_gain_rad_per_m",
    "maximum_steer_angle_rad",
    "initial_lateral_error_m",
    "initial_heading_error_rad",
    "time_step_s",
    "timeout_s",
)


@lru_cache(maxsize=1)
def _corridor_lap_static_chain():
    from formula_ultimate.physics.corridor import load_corridors
    from formula_ultimate.simulation.closed_loop_corridor_controller import (
        load_closed_loop_controller_config,
    )
    from formula_ultimate.simulation.coupled_planar_differential import load_coupled_planar_config
    from formula_ultimate.simulation.differential_drive_coupling import load_differential_drive_config
    from formula_ultimate.simulation.integrated_lap_gate import (
        load_integrated_lap_gate_config,
    )
    from formula_ultimate.simulation.powertrain_dynamics import load_powertrain_config
    from formula_ultimate.simulation.planar_support_gate import (
        load_support_gate_config,
        materialize_architecture_variant,
    )
    from formula_ultimate.simulation.sprung_body_vertical_coupling import load_sprung_body_vertical_config
    from formula_ultimate.simulation.transient_suspension_coupling import load_transient_suspension_config
    from formula_ultimate.simulation.linkage_motion_ratio import (
        apply_linkage_motion_ratios,
        load_linkage_motion_ratio_config,
    )

    raw = json.loads(CORRIDOR_LAP_CONFIG_PATH.read_text(encoding="utf-8"))
    vehicle_root = CORRIDOR_LAP_VEHICLE_ROOT
    controller_raw = json.loads((vehicle_root / raw["controller_source"]).read_text(encoding="utf-8"))
    linkage_raw = json.loads((vehicle_root / raw["linkage_source"]).read_text(encoding="utf-8"))
    vertical_raw = json.loads(
        (vehicle_root / linkage_raw["sprung_body_vertical_source"]).read_text(encoding="utf-8")
    )
    transient_raw = json.loads(
        (vehicle_root / vertical_raw["transient_suspension_source"]).read_text(encoding="utf-8")
    )
    coupled_raw = json.loads(
        (vehicle_root / transient_raw["coupled_planar_source"]).read_text(encoding="utf-8")
    )
    differential_raw = json.loads(
        (vehicle_root / coupled_raw["differential_source"]).read_text(encoding="utf-8")
    )
    variant_raw = json.loads(
        (vehicle_root / differential_raw["architecture_variant_source"]).read_text(encoding="utf-8")
    )
    base_raw = json.loads(
        (vehicle_root / variant_raw["base_architecture_source"]).read_text(encoding="utf-8")
    )
    support_raw = json.loads(
        (vehicle_root / differential_raw["support_gate_source"]).read_text(encoding="utf-8")
    )
    powertrain_raw = json.loads(
        (vehicle_root / differential_raw["powertrain_source"]).read_text(encoding="utf-8")
    )
    architecture = materialize_architecture_variant(base_raw, variant_raw)
    support = load_support_gate_config(support_raw)
    powertrain = load_powertrain_config(powertrain_raw)
    differential = load_differential_drive_config(
        differential_raw,
        powertrain=powertrain,
        architecture_raw=architecture,
        support_config=support,
    )
    coupled = load_coupled_planar_config(
        coupled_raw,
        differential=differential,
        architecture_raw=architecture,
        support_config=support,
    )
    transient = load_transient_suspension_config(
        transient_raw, coupled=coupled, architecture_raw=architecture
    )
    vertical = load_sprung_body_vertical_config(
        vertical_raw, transient=transient, architecture_raw=architecture
    )
    controller_source = load_closed_loop_controller_config(controller_raw)
    linkage = apply_linkage_motion_ratios(
        load_linkage_motion_ratio_config(linkage_raw), vertical
    )
    corridor_path = (vehicle_root / controller_raw["corridor_source"]).resolve()
    corridors = {item.corridor_id: item for item in load_corridors(corridor_path)}
    config = load_integrated_lap_gate_config(raw, controller_source=controller_source)
    return raw, config, linkage.transformed_vertical, powertrain, corridors[config.corridor_id], controller_source


def corridor_lap_inputs(parameters: Mapping[str, float], seed: int) -> dict[str, Any]:
    """Map workbench parameters to the deterministic integrated lap model."""
    from formula_ultimate.simulation.integrated_lap_gate import load_integrated_lap_gate_config

    del seed
    base_raw, _, vertical, powertrain, corridor, controller_source = _corridor_lap_static_chain()
    raw = copy.deepcopy(base_raw)
    for name in CORRIDOR_LAP_PARAMETERS:
        raw["lap"][name] = float(parameters[name])
    config = load_integrated_lap_gate_config(raw, controller_source=controller_source)
    return {
        "config": config,
        "vertical": vertical,
        "powertrain": powertrain,
        "corridor": corridor,
        "raw": raw,
    }


def run_corridor_lap_study(
    study: StudySpec, parameters: Mapping[str, float], seed: int
) -> StudyResult:
    from formula_ultimate.simulation.integrated_lap_gate import (
        IntegratedLapGateError,
        run_integrated_lap_gate,
    )

    try:
        inputs = corridor_lap_inputs(parameters, seed)
        result = run_integrated_lap_gate(
            inputs["config"],
            inputs["vertical"],
            inputs["powertrain"],
            inputs["corridor"],
            sample_stride=1,
        )
    except IntegratedLapGateError as exc:
        raise ModelInputError(f"{type(exc).__name__}: {exc}") from exc

    config = inputs["config"]
    records = result.trace
    corridor = inputs["corridor"]
    normal = (-math.sin(corridor.start_heading_rad), math.cos(corridor.start_heading_rad))
    initial_x = corridor.start_x_m + config.controller.initial_lateral_error_m * normal[0]
    initial_y = corridor.start_y_m + config.controller.initial_lateral_error_m * normal[1]
    first = records[0] if records else None

    time_s = [0.0] + [record.vertical.time_s for record in records]
    x_values = [initial_x]
    y_values = [initial_y]
    speed_values = [first.spatial_distance_m / config.time_step_s if first else 0.0]
    progress_values = [0.0]
    cross_track_values = [config.controller.initial_lateral_error_m]
    steer_values = [first.command.applied_steer_rad if first else 0.0]
    travel_values = [0.0]
    load_values = [
        min((contact.actual_normal_load_n for contact in first.vertical.contacts), default=0.0)
        if first
        else 0.0
    ]
    energy_values = [0.0]
    for record in records:
        heading = record.projection.desired_heading_rad
        error = record.projection.cross_track_error_m
        x_values.append(record.projection.x_m - error * math.sin(heading))
        y_values.append(record.projection.y_m + error * math.cos(heading))
        speed_values.append(record.spatial_distance_m / config.time_step_s)
        progress_values.append(record.unwrapped_progress_m)
        cross_track_values.append(error)
        steer_values.append(record.command.applied_steer_rad)
        travel_values.append(max((abs(c.suspension_end_m) for c in record.vertical.contacts), default=0.0))
        load_values.append(min((c.actual_normal_load_n for c in record.vertical.contacts), default=0.0))
        energy_values.append(record.vertical.total_global_relative_energy_residual)

    channels = {
        "x_m": {"unit": "m", "values": x_values},
        "y_m": {"unit": "m", "values": y_values},
        "speed_mps": {"unit": "m/s", "values": speed_values},
        "progress_m": {"unit": "m", "values": progress_values},
        "cross_track_error_m": {"unit": "m", "values": cross_track_values},
        "applied_steer_rad": {"unit": "rad", "values": steer_values},
        "maximum_abs_suspension_travel_m": {"unit": "m", "values": travel_values},
        "minimum_normal_load_n": {"unit": "N", "values": load_values},
        "total_global_relative_energy_residual": {"unit": "1", "values": energy_values},
    }
    invalid = result.status == "failed" or result.outcome == "invalid"
    error = None
    if invalid:
        error = f"terminal reason: {result.terminal_reason}"
        if result.maximum_total_global_relative_energy_residual > config.energy_relative_tolerance:
            error += (
                "; energy residual "
                f"{result.maximum_total_global_relative_energy_residual} exceeds tolerance "
                f"{config.energy_relative_tolerance}"
            )
    metrics = {
        "lap_time_s": _finite_or_none(result.elapsed_time_s if result.outcome == "finished" else None),
        "maximum_abs_cross_track_error_m": _finite_or_none(result.maximum_abs_cross_track_error_m),
        "maximum_abs_heading_error_rad": _finite_or_none(result.maximum_abs_heading_error_rad),
        "steering_saturation_count": _finite_or_none(float(result.steering_saturation_count)),
        "maximum_abs_suspension_travel_m": _finite_or_none(result.maximum_abs_suspension_travel_m),
        "maximum_relative_energy_residual": _finite_or_none(result.maximum_total_global_relative_energy_residual),
        "credited_progress_m": _finite_or_none(result.credited_progress_m),
        "minimum_actual_normal_load_n": _finite_or_none(result.minimum_actual_normal_load_n),
    }
    replay = {
        "model": study.model,
        "model_version": result.model_version,
        "protocol_id": result.protocol_id,
        "corridor_id": result.corridor_id,
        "time_step_s": config.time_step_s,
        "timeout_s": config.timeout_s,
        "model_result_sha256": result.result_sha256,
        "executed_steps": result.executed_steps,
        "terminal_reason": result.terminal_reason,
        "sample_stride": 1,
        "controller_enabled": True,
        "deterministic_model": True,
    }
    finish = result.finish
    residuals = {
        "maximum_total_global_relative_energy_residual": result.maximum_total_global_relative_energy_residual,
        "energy_relative_tolerance": config.energy_relative_tolerance,
        "maximum_abs_progress_spatial_residual_m": result.maximum_abs_progress_spatial_residual_m,
        "finish_position_closure_residual_m": finish.position_closure_residual_m if finish else None,
        "finish_heading_closure_residual_rad": finish.heading_closure_residual_rad if finish else None,
    }
    return StudyResult(
        status="invalid" if invalid else "completed",
        outcome=result.outcome,
        reason=result.terminal_reason,
        metrics=metrics,
        replay=replay,
        time_s=time_s,
        channels=channels,
        error=error,
        residuals=residuals,
    )


def run_aero_lap_study(
    study: StudySpec, parameters: Mapping[str, float], seed: int
) -> StudyResult:
    from formula_ultimate.physics.aero_lap import (
        AeroLapInputError,
        simulate_aero_lap_race,
    )

    try:
        inputs = aero_lap_inputs(parameters)
        result = simulate_aero_lap_race(inputs)
    except AeroLapInputError as exc:
        raise ModelInputError(f"{type(exc).__name__}: {exc}") from exc

    time_s = list(result.telemetry["time_s"])
    channels = {
        "distance_m": {"unit": "m", "values": list(result.telemetry["distance_m"])},
        "speed_mps": {"unit": "m/s", "values": list(result.telemetry["speed_mps"])},
        "x_m": {"unit": "m", "values": list(result.telemetry["x_m"])},
        "y_m": {"unit": "m", "values": list(result.telemetry["y_m"])},
        "downforce_n": {"unit": "N", "values": list(result.telemetry["downforce_n"])},
        "fuel_remaining_l": {
            "unit": "L", "values": list(result.telemetry["fuel_remaining_l"])
        },
        "lap": {"unit": "1", "values": list(result.telemetry["lap"])},
        "mass_kg": {"unit": "kg", "values": list(result.telemetry["mass_kg"])},
    }
    metrics = {
        "race_time_s": _finite_or_none(result.race_time_s),
        "laps_completed": _finite_or_none(float(result.laps_completed)),
        "first_lap_time_s": _finite_or_none(result.first_lap_time_s),
        "best_lap_time_s": _finite_or_none(result.best_lap_time_s),
        "fuel_used_l": _finite_or_none(result.fuel_used_l),
        "fuel_remaining_l": _finite_or_none(result.fuel_remaining_l),
        "maximum_speed_mps": _finite_or_none(result.maximum_speed_mps),
        "minimum_corner_speed_mps": _finite_or_none(result.minimum_corner_speed_mps),
        "maximum_abs_energy_residual_j": _finite_or_none(
            result.maximum_abs_energy_residual_j
        ),
    }
    replay = {
        "model": study.model,
        "model_version": study.model_version,
        "circuit_name": result.circuit_name,
        "lap_length_m": result.lap_length_m,
        "distance_step_m": inputs.distance_step_m,
        "race_laps": inputs.race_laps,
        "random_seed": int(seed),
        "deterministic_model": True,
        "lap_count_simulated": len(result.laps),
    }
    residuals = {
        "maximum_abs_energy_residual_j": result.maximum_abs_energy_residual_j,
        "lap_energy_residuals_j": [record.energy_residual_j for record in result.laps],
    }
    if result.outcome == "finished":
        reason = "race distance completed"
    else:
        reason = f"fuel ran out on lap {result.laps[-1].lap}"
    return StudyResult(
        status="completed",
        outcome=result.outcome,
        reason=reason,
        metrics=metrics,
        replay=replay,
        time_s=time_s,
        channels=channels,
        error=None,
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
    "corridor_lap": run_corridor_lap_study,
    "aero_lap_race": run_aero_lap_study,
}
