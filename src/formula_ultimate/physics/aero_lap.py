"""Deterministic Level-0 quasi-steady aerodynamic lap model.

This synthetic four-corner circuit and point-mass model are Level-0 evidence,
not a physical validation of a vehicle or a real racetrack.

Euler distance steps mean lap times depend on ``distance_step_m``. Mass is
constant within a lap and updated at each lap start. On fuel exhaustion, the
uncovered remainder of less than one step counts as used. The energy residual
is a bookkeeping identity over the speed profile.
"""

from __future__ import annotations

from dataclasses import dataclass
import math


G = 9.80665
DEFAULT_CIRCUIT_NAME = "synthetic four-corner circuit (Level-0, not a real track)"


class AeroLapInputError(ValueError):
    """Raised when an aero-lap input violates its contract."""


class AeroLapNumericalError(ArithmeticError):
    """Raised when a non-finite or otherwise invalid numerical state occurs."""


def _finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise AeroLapInputError(f"{name} must be finite; received {value!r}")


def _positive(name: str, value: float) -> None:
    _finite(name, value)
    if value <= 0.0:
        raise AeroLapInputError(f"{name} must be > 0; received {value!r}")


def _nonnegative(name: str, value: float) -> None:
    _finite(name, value)
    if value < 0.0:
        raise AeroLapInputError(f"{name} must be >= 0; received {value!r}")


def corner_speed_limit_mps(
    *,
    mass_kg: float,
    friction_coefficient: float,
    downforce_area_m2: float,
    air_density_kg_per_m3: float,
    radius_m: float,
    gravity_mps2: float = G,
) -> float:
    """Return the lateral-grip speed limit, or infinity when unbounded."""
    _positive("mass_kg", mass_kg)
    _nonnegative("friction_coefficient", friction_coefficient)
    _nonnegative("downforce_area_m2", downforce_area_m2)
    _positive("air_density_kg_per_m3", air_density_kg_per_m3)
    _positive("radius_m", radius_m)
    _positive("gravity_mps2", gravity_mps2)
    denominator = mass_kg - 0.5 * friction_coefficient * air_density_kg_per_m3 * downforce_area_m2 * radius_m
    if denominator <= 0.0:
        return math.inf
    value = friction_coefficient * mass_kg * gravity_mps2 * radius_m / denominator
    if not math.isfinite(value) or value < 0.0:
        raise AeroLapNumericalError("corner speed squared became invalid")
    return math.sqrt(value)


def power_limited_top_speed_mps(
    *,
    mass_kg: float,
    power_w: float,
    drag_area_m2: float,
    downforce_area_m2: float,
    rolling_resistance_coefficient: float,
    air_density_kg_per_m3: float,
    gravity_mps2: float = G,
) -> float:
    """Return the positive monotonic-cubic power-limited speed."""
    _positive("mass_kg", mass_kg)
    _nonnegative("power_w", power_w)
    _nonnegative("drag_area_m2", drag_area_m2)
    _nonnegative("downforce_area_m2", downforce_area_m2)
    _nonnegative("rolling_resistance_coefficient", rolling_resistance_coefficient)
    _positive("air_density_kg_per_m3", air_density_kg_per_m3)
    _positive("gravity_mps2", gravity_mps2)
    if power_w == 0.0:
        return 0.0
    aero_area = drag_area_m2 + rolling_resistance_coefficient * downforce_area_m2
    linear = rolling_resistance_coefficient * mass_kg * gravity_mps2
    if aero_area == 0.0:
        return power_w / linear if linear > 0.0 else math.inf
    cubic = 0.5 * air_density_kg_per_m3 * aero_area

    def residual(speed: float) -> float:
        return cubic * speed**3 + linear * speed - power_w

    high = max(1.0, power_w / max(linear, 1.0))
    while residual(high) < 0.0:
        high *= 2.0
    low = 0.0
    for _ in range(256):
        middle = 0.5 * (low + high)
        if residual(middle) < 0.0:
            low = middle
        else:
            high = middle
        if high - low <= 1.0e-14 * max(1.0, high):
            break
    result = 0.5 * (low + high)
    if not math.isfinite(result):
        raise AeroLapNumericalError("top speed became non-finite")
    return result


@dataclass(frozen=True, slots=True)
class CircuitSegment:
    length_m: float
    radius_m: float | None = None

    def __post_init__(self) -> None:
        _positive("length_m", self.length_m)
        if self.radius_m is not None:
            _positive("radius_m", self.radius_m)


@dataclass(frozen=True, slots=True)
class DiscreteCircuit:
    distance_m: tuple[float, ...]
    x_m: tuple[float, ...]
    y_m: tuple[float, ...]
    radius_m: tuple[float | None, ...]
    lap_length_m: float
    step_m: float


def default_circuit() -> tuple[CircuitSegment, ...]:
    return (
        CircuitSegment(2715.0),
        CircuitSegment(25.0 * math.pi / 2.0, 25.0),
        CircuitSegment(685.0),
        CircuitSegment(90.0 * math.pi / 2.0, 90.0),
        CircuitSegment(2510.0),
        CircuitSegment(200.0 * math.pi / 2.0, 200.0),
        CircuitSegment(540.0),
        CircuitSegment(60.0 * math.pi / 2.0, 60.0),
    )


def _segment_at(segments: tuple[CircuitSegment, ...], distance: float) -> tuple[int, float]:
    travelled = 0.0
    for index, segment in enumerate(segments):
        end = travelled + segment.length_m
        if distance <= end or index == len(segments) - 1:
            return index, max(0.0, distance - travelled)
        travelled = end
    raise AeroLapNumericalError("distance did not map to a circuit segment")


def _point_at(segments: tuple[CircuitSegment, ...], distance: float) -> tuple[float, float, float]:
    x, y, heading = 60.0, 0.0, 0.0
    remaining = distance
    for segment in segments:
        travel = min(remaining, segment.length_m)
        if segment.radius_m is None:
            x += travel * math.cos(heading)
            y += travel * math.sin(heading)
        else:
            radius = segment.radius_m
            x += radius * (math.sin(heading + travel / radius) - math.sin(heading))
            y += radius * (-math.cos(heading + travel / radius) + math.cos(heading))
            heading += travel / radius
        remaining -= travel
        if remaining <= 0.0:
            break
    return x, y, heading


def discretise_circuit(segments, distance_step_m: float) -> DiscreteCircuit:
    """Sample exact segment geometry at a deterministic effective step."""
    try:
        material = tuple(segments)
    except TypeError as exc:
        raise AeroLapInputError("segments must be iterable") from exc
    if not material:
        raise AeroLapInputError("segments must contain at least one segment")
    total = 0.0
    for index, segment in enumerate(material):
        if not isinstance(segment, CircuitSegment):
            raise AeroLapInputError(f"segments[{index}] must be a CircuitSegment")
        total += segment.length_m
    _positive("distance_step_m", distance_step_m)
    if distance_step_m > total:
        raise AeroLapInputError("distance_step_m must be <= lap length")
    count = math.ceil(total / distance_step_m)
    step = total / count
    distances = tuple(index * step for index in range(count + 1))
    xs: list[float] = []
    ys: list[float] = []
    radii: list[float | None] = []
    for distance in distances:
        x, y, _ = _point_at(material, distance)
        segment_index, local = _segment_at(material, distance)
        radius = material[segment_index].radius_m
        if radius is None and local == material[segment_index].length_m and segment_index + 1 < len(material):
            radius = material[segment_index + 1].radius_m
        xs.append(x)
        ys.append(y)
        radii.append(radius)
    return DiscreteCircuit(distances, tuple(xs), tuple(ys), tuple(radii), total, step)


@dataclass(frozen=True, slots=True)
class AeroLapInputs:
    dry_mass_kg: float
    drag_area_m2: float
    downforce_area_m2: float
    tyre_friction_coefficient: float
    maximum_power_w: float
    rolling_resistance_coefficient: float
    engine_efficiency: float
    fuel_load_l: float
    fuel_energy_density_j_per_l: float
    fuel_density_kg_per_l: float
    race_laps: int
    air_density_kg_per_m3: float
    distance_step_m: float

    def __post_init__(self) -> None:
        _positive("dry_mass_kg", self.dry_mass_kg)
        _nonnegative("drag_area_m2", self.drag_area_m2)
        _nonnegative("downforce_area_m2", self.downforce_area_m2)
        _positive("tyre_friction_coefficient", self.tyre_friction_coefficient)
        _positive("maximum_power_w", self.maximum_power_w)
        _nonnegative("rolling_resistance_coefficient", self.rolling_resistance_coefficient)
        _positive("engine_efficiency", self.engine_efficiency)
        if self.engine_efficiency > 1.0:
            raise AeroLapInputError("engine_efficiency must be <= 1")
        _nonnegative("fuel_load_l", self.fuel_load_l)
        _positive("fuel_energy_density_j_per_l", self.fuel_energy_density_j_per_l)
        _positive("fuel_density_kg_per_l", self.fuel_density_kg_per_l)
        _positive("air_density_kg_per_m3", self.air_density_kg_per_m3)
        _positive("distance_step_m", self.distance_step_m)
        _finite("race_laps", float(self.race_laps))
        if isinstance(self.race_laps, bool) or int(self.race_laps) != self.race_laps or self.race_laps < 1:
            raise AeroLapInputError("race_laps must be an integer >= 1")
        object.__setattr__(self, "race_laps", int(self.race_laps))


@dataclass(frozen=True, slots=True)
class AeroLapRecord:
    lap: int
    completed: bool
    lap_time_s: float
    start_mass_kg: float
    fuel_used_l: float
    tractive_work_j: float
    drag_work_j: float
    rolling_work_j: float
    brake_work_j: float
    delta_kinetic_energy_j: float
    energy_residual_j: float


@dataclass(frozen=True, slots=True)
class AeroLapRaceResult:
    outcome: str
    laps: tuple[AeroLapRecord, ...]
    laps_completed: int
    race_time_s: float | None
    first_lap_time_s: float | None
    best_lap_time_s: float | None
    fuel_used_l: float
    fuel_remaining_l: float
    maximum_speed_mps: float
    minimum_corner_speed_mps: float | None
    maximum_abs_energy_residual_j: float
    lap_length_m: float
    circuit_name: str
    telemetry: dict[str, tuple[float, ...]]


def _forces(inputs: AeroLapInputs, mass: float, speed: float) -> tuple[float, float, float, float]:
    downforce = 0.5 * inputs.air_density_kg_per_m3 * inputs.downforce_area_m2 * speed * speed
    drag = 0.5 * inputs.air_density_kg_per_m3 * inputs.drag_area_m2 * speed * speed
    rolling = inputs.rolling_resistance_coefficient * (mass * G + downforce)
    grip = inputs.tyre_friction_coefficient * (mass * G + downforce)
    values = downforce, drag, rolling, grip
    if not all(math.isfinite(value) for value in values):
        raise AeroLapNumericalError("aerodynamic force became non-finite")
    return values


def simulate_aero_lap_race(inputs: AeroLapInputs, circuit=None) -> AeroLapRaceResult:
    """Simulate the requested synthetic Level-0 race deterministically."""
    if not isinstance(inputs, AeroLapInputs):
        raise AeroLapInputError("inputs must be an AeroLapInputs instance")
    using_default_circuit = circuit is None
    segments = default_circuit() if using_default_circuit else tuple(circuit)
    discrete = discretise_circuit(segments, inputs.distance_step_m)
    fuel = inputs.fuel_load_l
    elapsed = 0.0
    distance = 0.0
    previous_final_speed = 0.0
    records: list[AeroLapRecord] = []
    channels = {name: [] for name in ("time_s", "distance_m", "speed_mps", "x_m", "y_m", "downforce_n", "fuel_remaining_l", "lap", "mass_kg")}
    maximum_speed = 0.0
    corner_speeds: list[float] = []
    max_residual = 0.0
    exhausted = False

    def append_point(index: int, lap: int, speed: float, mass: float, fuel_value: float) -> None:
        nonlocal maximum_speed
        values = (elapsed, distance, speed, discrete.x_m[index], discrete.y_m[index], fuel_value, mass)
        if not all(math.isfinite(value) for value in values):
            raise AeroLapNumericalError("telemetry value became non-finite")
        channels["time_s"].append(elapsed)
        channels["distance_m"].append(distance)
        channels["speed_mps"].append(speed)
        channels["x_m"].append(discrete.x_m[index])
        channels["y_m"].append(discrete.y_m[index])
        channels["downforce_n"].append(_forces(inputs, mass, speed)[0])
        channels["fuel_remaining_l"].append(fuel_value)
        channels["lap"].append(float(lap))
        channels["mass_kg"].append(mass)
        maximum_speed = max(maximum_speed, speed)
        if discrete.radius_m[index] is not None:
            corner_speeds.append(speed)

    for lap in range(1, inputs.race_laps + 1):
        mass = inputs.dry_mass_kg + fuel * inputs.fuel_density_kg_per_l
        v_top = power_limited_top_speed_mps(
            mass_kg=mass, power_w=inputs.maximum_power_w, drag_area_m2=inputs.drag_area_m2,
            downforce_area_m2=inputs.downforce_area_m2,
            rolling_resistance_coefficient=inputs.rolling_resistance_coefficient,
            air_density_kg_per_m3=inputs.air_density_kg_per_m3,
        )
        limits = [v_top] * len(discrete.distance_m)
        for index, radius in enumerate(discrete.radius_m):
            if radius is not None:
                limits[index] = min(v_top, corner_speed_limit_mps(
                    mass_kg=mass, friction_coefficient=inputs.tyre_friction_coefficient,
                    downforce_area_m2=inputs.downforce_area_m2,
                    air_density_kg_per_m3=inputs.air_density_kg_per_m3, radius_m=radius,
                ))
        backward = list(limits)
        for _ in range(2):
            for index in range(len(backward) - 2, -1, -1):
                speed = backward[index + 1]
                downforce, drag, rolling, grip = _forces(inputs, mass, speed)
                deceleration = (grip + drag + rolling) / mass
                candidate = math.sqrt(max(0.0, speed * speed + 2.0 * deceleration * discrete.step_m))
                backward[index] = min(candidate, limits[index])
            backward[-1] = min(backward[-1], backward[0])
        start_speed = 0.0 if lap == 1 else previous_final_speed
        speed = min(start_speed, backward[0], limits[0])
        append_point(0, lap, speed, mass, fuel)
        lap_start_fuel = fuel
        lap_time = tractive_work = drag_work = rolling_work = brake_work = delta_ke = 0.0
        completed = True
        stop_index = len(discrete.distance_m) - 1
        for index in range(len(discrete.distance_m) - 1):
            downforce, drag_at_start, rolling_at_start, grip = _forces(inputs, mass, speed)
            tractive_limit = grip if speed == 0.0 else min(inputs.maximum_power_w / speed, grip)
            acceleration = (tractive_limit - drag_at_start - rolling_at_start) / mass
            forward_candidate = math.sqrt(max(0.0, speed * speed + 2.0 * acceleration * discrete.step_m))
            next_speed = min(forward_candidate, backward[index + 1], limits[index + 1])
            vm = 0.5 * (speed + next_speed)
            _, drag, rolling, _ = _forces(inputs, mass, vm)
            dt = 2.0 * discrete.step_m / (speed + next_speed)
            if not math.isfinite(dt) or speed + next_speed <= 0.0:
                raise AeroLapNumericalError("step speed sum must be positive and finite")
            f_req = mass * (next_speed * next_speed - speed * speed) / (2.0 * discrete.step_m) + drag + rolling
            step_tractive = max(f_req, 0.0) * discrete.step_m
            step_brake = max(-f_req, 0.0) * discrete.step_m
            step_drag = drag * discrete.step_m
            step_rolling = rolling * discrete.step_m
            step_fuel = step_tractive / inputs.engine_efficiency / inputs.fuel_energy_density_j_per_l
            if step_fuel > fuel:
                fuel = 0.0
                completed = False
                exhausted = True
                stop_index = index
                break
            fuel -= step_fuel
            elapsed += dt
            distance += discrete.step_m
            lap_time += dt
            tractive_work += step_tractive
            drag_work += step_drag
            rolling_work += step_rolling
            brake_work += step_brake
            delta_ke += 0.5 * mass * (next_speed * next_speed - speed * speed)
            speed = next_speed
            if index + 1 < len(discrete.distance_m) - 1:
                append_point(index + 1, lap, speed, mass, fuel)
        if completed:
            previous_final_speed = speed
        delta = delta_ke
        residual = tractive_work - drag_work - rolling_work - brake_work - delta
        if not all(math.isfinite(value) for value in (lap_time, fuel, residual)):
            raise AeroLapNumericalError("lap result became non-finite")
        max_residual = max(max_residual, abs(residual))
        records.append(AeroLapRecord(lap, completed, lap_time, mass, lap_start_fuel - fuel, tractive_work, drag_work, rolling_work, brake_work, delta, residual))
        if completed:
            if lap == inputs.race_laps:
                append_point(len(discrete.distance_m) - 1, lap, speed, mass, fuel)
        else:
            break
    completed_laps = sum(record.completed for record in records)
    finished = not exhausted and completed_laps == inputs.race_laps
    completed_times = [record.lap_time_s for record in records if record.completed]
    telemetry = {name: tuple(values) for name, values in channels.items()}
    return AeroLapRaceResult(
        "finished" if finished else "fuel_exhausted", tuple(records), completed_laps,
        elapsed if finished else None, records[0].lap_time_s if records and records[0].completed else None,
        min(completed_times) if completed_times else None, inputs.fuel_load_l - fuel, fuel,
        maximum_speed, min(corner_speeds) if corner_speeds else None, max_residual,
        discrete.lap_length_m,
        DEFAULT_CIRCUIT_NAME if using_default_circuit else "custom synthetic circuit (Level-0, not a real track)",
        telemetry,
    )
