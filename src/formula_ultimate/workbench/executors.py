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

from formula_ultimate.workbench.studies import StudySpec, full_race_inputs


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


def _not_mapped(study: StudySpec, parameters: Mapping[str, float], seed: int) -> StudyResult:
    raise StudyNotMappedError(
        f"study {study.study_id} has a parameter schema but no model mapping yet"
    )


Executor = Callable[[StudySpec, Mapping[str, float], int], StudyResult]

EXECUTORS: dict[str, Executor] = {
    "full_race": run_full_race_study,
    "digital_race": _not_mapped,
    "corridor_lap": _not_mapped,
}
