"""Study registry and parameter schema for the workbench.

A study names one existing Level-0 model, the parameters a user may tune
(SI units, defaults and bounds) and the metrics a run reports. The registry
is plain data: it imports neither FastAPI nor the physics models, so it can
be served, validated and tested on its own. Model mappings import the
physics lazily and call only its public API.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from pathlib import Path
from typing import Any, Mapping

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
CIRCUIT_CATALOG_PATH = REPOSITORY_ROOT / "config" / "circuits" / "real_circuits_v1.json"
FULL_RACE_CIRCUIT_ID = "monaco_2026"


class ParameterValidationError(ValueError):
    """A requested parameter is unknown, not a number or out of bounds."""

    def __init__(self, parameter: str, message: str) -> None:
        super().__init__(f"{parameter}: {message}")
        self.parameter = parameter
        self.message = message


@dataclass(frozen=True, slots=True)
class ParameterSpec:
    name: str
    label: str
    unit: str
    default: float
    minimum: float
    maximum: float
    group: str
    description: str

    def __post_init__(self) -> None:
        for key in ("minimum", "default", "maximum"):
            if not math.isfinite(getattr(self, key)):
                raise ValueError(f"{self.name}.{key} must be finite")
        if not self.minimum <= self.default <= self.maximum:
            raise ValueError(f"{self.name} default lies outside its bounds")


@dataclass(frozen=True, slots=True)
class MetricSpec:
    name: str
    label: str
    unit: str
    direction: str

    def __post_init__(self) -> None:
        if self.direction not in ("minimize", "maximize"):
            raise ValueError(f"{self.name}.direction must be minimize or maximize")


@dataclass(frozen=True, slots=True)
class StudySpec:
    study_id: str
    title: str
    model: str
    model_version: str
    claim_level: str
    description: str
    known_limits: tuple[str, ...]
    primary_metric: str
    metrics: tuple[MetricSpec, ...]
    parameters: tuple[ParameterSpec, ...]

    def __post_init__(self) -> None:
        if "Level-0" not in self.claim_level:
            raise ValueError(f"{self.study_id} claim_level must state Level-0")
        names = [p.name for p in self.parameters]
        if len(set(names)) != len(names):
            raise ValueError(f"{self.study_id} has duplicate parameter names")
        if self.primary_metric not in {m.name for m in self.metrics}:
            raise ValueError(f"{self.study_id} primary_metric is not a metric")

    def parameter(self, name: str) -> ParameterSpec:
        for spec in self.parameters:
            if spec.name == name:
                return spec
        raise KeyError(name)

    def metric(self, name: str) -> MetricSpec:
        for spec in self.metrics:
            if spec.name == name:
                return spec
        raise KeyError(name)

    def defaults(self) -> dict[str, float]:
        return {p.name: p.default for p in self.parameters}

    def to_dict(self) -> dict[str, Any]:
        body = asdict(self)
        body["known_limits"] = list(self.known_limits)
        body["metrics"] = [asdict(m) for m in self.metrics]
        body["parameters"] = [asdict(p) for p in self.parameters]
        return body


def _p(name, label, unit, default, minimum, maximum, group, description) -> ParameterSpec:
    return ParameterSpec(
        name, label, unit, float(default), float(minimum), float(maximum), group, description
    )


def _m(name, label, unit, direction) -> MetricSpec:
    return MetricSpec(name, label, unit, direction)


FULL_RACE = StudySpec(
    study_id="full_race",
    title="Full race: energy and thermal completion",
    model="formula_ultimate.physics.race.run_full_race",
    model_version="race-level0-v1",
    claim_level=(
        "Level-0 reduced-order full-race completion on published race distance; "
        "not a lap-time prediction or physical validation"
    ),
    description=(
        "Constant commanded tractive force with aerodynamic drag and rolling "
        "resistance, a finite onboard energy store and a lumped thermal node "
        "with derating and failure temperatures. Runs until the race distance "
        "is reached, energy is depleted, the thermal node fails or time runs out."
    ),
    known_limits=(
        "The circuit is reduced to race distance and reference air density; "
        "there are no corners, braking or centreline geometry.",
        f"The circuit is fixed to {FULL_RACE_CIRCUIT_ID} in this version.",
        "Default values describe a generic Level-0 vehicle, not measured data.",
    ),
    primary_metric="race_time_s",
    metrics=(
        _m("race_time_s", "Race time", "s", "minimize"),
        _m("distance_m", "Distance covered", "m", "maximize"),
        _m("consumed_energy_j", "Energy used", "J", "minimize"),
        _m("remaining_energy_j", "Energy remaining", "J", "maximize"),
        _m("final_speed_mps", "Final speed", "m/s", "maximize"),
        _m("maximum_temperature_k", "Peak temperature", "K", "minimize"),
        _m("minimum_derating_factor", "Lowest derating factor", "1", "maximize"),
        _m("maximum_abs_energy_residual_j", "Largest energy residual", "J", "minimize"),
    ),
    parameters=(
        _p("mass_kg", "Vehicle mass", "kg", 800.0, 300.0, 2000.0, "Vehicle",
           "Total vehicle mass including driver and energy store."),
        _p("drag_area_m2", "Drag area (CdA)", "m^2", 1.2, 0.3, 3.0, "Aerodynamics",
           "Drag coefficient times frontal area."),
        _p("rolling_resistance_coefficient", "Rolling resistance coefficient", "1",
           0.012, 0.0, 0.05, "Vehicle", "Rolling force divided by vehicle weight."),
        _p("commanded_tractive_force_n", "Commanded tractive force", "N", 4500.0, 0.0,
           12000.0, "Powertrain",
           "Constant force requested at the wheels, before thermal derating."),
        _p("initial_onboard_energy_j", "Onboard energy", "J", 2.0e9, 1.0e8, 5.0e9,
           "Energy store", "Usable energy in the onboard store at the start."),
        _p("waste_heat_power_w", "Waste heat power", "W", 20000.0, 0.0, 200000.0,
           "Thermal", "Heat released into the thermal node while driving."),
        _p("auxiliary_power_w", "Auxiliary power", "W", 500.0, 0.0, 10000.0,
           "Energy store", "Constant electrical load for systems other than traction."),
        _p("heat_capacity_j_per_k", "Thermal heat capacity", "J/K", 2.0e5, 1.0e4, 1.0e7,
           "Thermal", "Heat capacity of the lumped thermal node."),
        _p("passive_conductance_w_per_k", "Passive cooling conductance", "W/K", 100.0,
           0.0, 2000.0, "Thermal", "Heat loss to ambient per kelvin without cooling."),
        _p("active_conductance_w_per_k", "Active cooling conductance", "W/K", 500.0, 0.0,
           5000.0, "Thermal", "Extra heat loss per kelvin at full cooling command."),
        _p("active_cooling_command", "Cooling command", "1", 0.5, 0.0, 1.0, "Thermal",
           "Fraction of the active cooling conductance in use."),
        _p("derating_start_temperature_k", "Derating start temperature", "K", 360.0,
           320.0, 380.0, "Thermal", "Temperature at which tractive force starts to derate."),
        _p("failure_temperature_k", "Failure temperature", "K", 400.0, 385.0, 450.0,
           "Thermal", "Temperature at which the thermal node fails the race."),
        _p("ambient_temperature_k", "Ambient temperature", "K", 300.0, 250.0, 330.0,
           "Environment", "Ambient air temperature; also the initial node temperature."),
        _p("time_step_s", "Time step", "s", 1.0, 0.1, 10.0, "Numerics",
           "Fixed integration step; terminal events are located by bisection."),
        _p("timeout_s", "Timeout", "s", 10000.0, 100.0, 20000.0, "Numerics",
           "Simulated time after which an unfinished race ends as timeout."),
    ),
)


DIGITAL_RACE = StudySpec(
    study_id="digital_race",
    title="Digital race: strategy, wear and reliability",
    model="formula_ultimate.physics.digital_race.run_digital_race",
    model_version="digital-race-level0-v1",
    claim_level=(
        "Level-0 synthetic multi-lap strategy race with seeded reliability draws; "
        "not a lap-time prediction or physical validation"
    ),
    description=(
        "Three synthetic sectors per lap with a pace command, energy use, "
        "degradation, damage and a seeded reliability hazard, plus one weather "
        "change and one traffic delay."
    ),
    known_limits=(
        "Sector speeds and energy rates are synthetic inputs, not measured data.",
        f"The circuit is fixed to {FULL_RACE_CIRCUIT_ID} in this version.",
        "Each lap has three sectors (lap fractions 0.3, 0.4, 0.3) that share "
        "the same rates; every lap uses the same pace command.",
        "The weather multiplier applies to every sector from the middle lap "
        "onwards; the traffic delay applies once, in the first sector of lap 2.",
        "The failure hazard grows with pace only; degradation and damage do "
        "not raise it in this version.",
    ),
    primary_metric="race_time_s",
    metrics=(
        _m("race_time_s", "Race time", "s", "minimize"),
        _m("distance_m", "Distance covered", "m", "maximize"),
        _m("consumed_energy_j", "Energy used", "J", "minimize"),
        _m("final_degradation", "Final degradation", "1", "minimize"),
        _m("final_damage", "Final damage", "1", "minimize"),
        _m("completed_laps", "Completed laps", "1", "maximize"),
    ),
    parameters=(
        _p("pace_factor", "Pace command", "1", 1.0, 0.5, 1.5, "Strategy",
           "Multiplier on sector speed for every lap; higher wears faster."),
        _p("base_speed_mps", "Sector base speed", "m/s", 80.0, 20.0, 120.0, "Vehicle",
           "Average speed in each sector at pace 1 with no wear."),
        _p("base_energy_j_per_m", "Energy per metre", "J/m", 1000.0, 100.0, 5000.0,
           "Energy store", "Drive energy used per metre at pace 1."),
        _p("initial_onboard_energy_j", "Onboard energy", "J", 1.0e10, 1.0e8, 2.0e10,
           "Energy store", "Usable energy in the onboard store at the start."),
        _p("auxiliary_power_w", "Auxiliary power", "W", 500.0, 0.0, 10000.0,
           "Energy store", "Constant electrical load for systems other than driving."),
        _p("degradation_per_m", "Degradation rate", "1/m", 1.0e-9, 0.0, 1.0e-5,
           "Wear", "Degradation added per metre at pace 1."),
        _p("damage_per_m", "Damage rate", "1/m", 5.0e-10, 0.0, 1.0e-5, "Wear",
           "Damage added per metre at pace 1."),
        _p("degradation_limit", "Degradation limit", "1", 1.0, 0.1, 1.0, "Wear",
           "Degradation at which the race ends."),
        _p("damage_limit", "Damage limit", "1", 1.0, 0.1, 1.0, "Wear",
           "Damage at which the race ends."),
        _p("degradation_speed_loss_per_unit", "Speed loss per degradation", "1", 0.2,
           0.0, 0.9, "Wear", "Fractional speed loss per unit of degradation."),
        _p("base_reliability_hazard_per_s", "Base failure hazard", "1/s", 0.0, 0.0,
           1.0e-3, "Reliability", "Random failure rate at pace 1 with no wear."),
        _p("hazard_pace_exponent", "Hazard pace exponent", "1", 3.0, 0.0, 6.0,
           "Reliability", "How strongly the failure hazard grows with pace."),
        _p("weather_speed_multiplier", "Weather speed multiplier", "1", 1.0, 0.5, 1.2,
           "Events", "Speed multiplier applied from the middle lap onwards."),
        _p("traffic_delay_s", "Traffic delay", "s", 0.0, 0.0, 60.0, "Events",
           "Time lost to traffic in the first sector of lap 2."),
        _p("timeout_s", "Timeout", "s", 20000.0, 100.0, 50000.0, "Numerics",
           "Simulated time after which an unfinished race ends as timeout."),
    ),
)


CORRIDOR_LAP = StudySpec(
    study_id="corridor_lap",
    title="Corridor lap: closed-loop steering on a synthetic track",
    model="formula_ultimate.simulation.integrated_lap_gate.run_integrated_lap_gate",
    model_version="integrated_level0_lap_gate_v1",
    claim_level=(
        "Level-0 synthetic closed-loop lap on a synthetic corridor; "
        "not a real-circuit lap or physical validation"
    ),
    description=(
        "One lap of a synthetic corridor with a centreline-feedback steering "
        "controller, a powertrain at constant throttle and a sprung-body "
        "vertical model. Reports lap time, path, cross-track error, "
        "suspension travel and the energy residual."
    ),
    known_limits=(
        "The real-circuit catalogue has no centreline geometry, so laps run "
        "only on synthetic corridors.",
    ),
    primary_metric="lap_time_s",
    metrics=(
        _m("lap_time_s", "Lap time", "s", "minimize"),
        _m("maximum_abs_cross_track_error_m", "Largest cross-track error", "m", "minimize"),
        _m("maximum_abs_heading_error_rad", "Largest heading error", "rad", "minimize"),
        _m("steering_saturation_count", "Steering saturation steps", "1", "minimize"),
        _m("maximum_abs_suspension_travel_m", "Largest suspension travel", "m", "minimize"),
        _m("maximum_relative_energy_residual", "Largest relative energy residual", "1",
           "minimize"),
    ),
    parameters=(
        _p("throttle", "Throttle", "1", 0.3, 0.05, 1.0, "Powertrain",
           "Constant throttle command for the whole lap."),
        _p("heading_gain", "Heading gain", "1", 0.6, 0.0, 3.0, "Controller",
           "Steering angle per radian of heading error."),
        _p("cross_track_gain_rad_per_m", "Cross-track gain", "rad/m", 0.15, 0.0, 1.0,
           "Controller", "Steering angle per metre of lateral offset."),
        _p("maximum_steer_angle_rad", "Steering limit", "rad", 0.03, 0.005, 0.1,
           "Controller", "Largest steering angle the controller may command."),
        _p("initial_lateral_error_m", "Initial lateral offset", "m", 0.0, -0.5, 0.5,
           "Start", "Lateral offset from the centreline at the start."),
        _p("initial_heading_error_rad", "Initial heading error", "rad", 0.06, -0.2, 0.2,
           "Start", "Heading error relative to the centreline at the start."),
        _p("time_step_s", "Time step", "s", 0.005, 0.001, 0.01, "Numerics",
           "Fixed integration step."),
        _p("timeout_s", "Timeout", "s", 40.0, 5.0, 120.0, "Numerics",
           "Simulated time after which an unfinished lap ends as timeout."),
    ),
)


AERO_LAP_RACE = StudySpec(
    study_id="aero_lap_race",
    title="Aero lap race: downforce, drag and fuel",
    model="formula_ultimate.physics.aero_lap.simulate_aero_lap_race",
    model_version="aero-lap-level0-v1",
    claim_level=(
        "Level-0 quasi-steady point-mass race on a synthetic four-corner "
        "circuit; not a real-track lap-time prediction or physical validation"
    ),
    description=(
        "A quasi-steady point-mass race with downforce 0.5 rho ClA v^2, drag, "
        "rolling resistance and one tyre friction coefficient for cornering, "
        "driving and braking. Fuel is burned from positive tractive work "
        "divided by engine efficiency, and mass is updated at the start of "
        "each lap; the race stops with outcome fuel_exhausted when the fuel "
        "runs out. Fuel is entered in litres, the one non-SI input (1 L = "
        "0.001 m^3)."
    ),
    known_limits=(
        "Synthetic circuit only (about 7039 m, not a real track).",
        "No combined slip, tyre wear, gears or weather.",
        "Mass is updated once per lap.",
        "Values are generic, not measured data.",
    ),
    primary_metric="race_time_s",
    metrics=(
        _m("race_time_s", "Race time", "s", "minimize"),
        _m("laps_completed", "Laps completed", "1", "maximize"),
        _m("first_lap_time_s", "First lap time", "s", "minimize"),
        _m("best_lap_time_s", "Best lap time", "s", "minimize"),
        _m("fuel_used_l", "Fuel used", "L", "minimize"),
        _m("fuel_remaining_l", "Fuel remaining", "L", "maximize"),
        _m("maximum_speed_mps", "Top speed", "m/s", "maximize"),
        _m("minimum_corner_speed_mps", "Slowest corner speed", "m/s", "maximize"),
        _m("maximum_abs_energy_residual_j", "Largest lap energy residual", "J", "minimize"),
    ),
    parameters=(
        _p("dry_mass_kg", "Dry mass", "kg", 750, 300, 2000, "Vehicle",
           "Vehicle mass without fuel, including the driver."),
        _p("drag_area_m2", "Drag area (CdA)", "m^2", 1.1, 0.3, 3.0, "Aerodynamics",
           "Drag coefficient times frontal area."),
        _p("downforce_area_m2", "Downforce area (ClA)", "m^2", 3.0, 0.0, 10.0,
           "Aerodynamics", "Lift coefficient times reference area; 0 means no downforce."),
        _p("tyre_friction_coefficient", "Tyre friction coefficient", "1", 1.6, 0.5, 2.5,
           "Tyres", "One friction coefficient for cornering, driving and braking."),
        _p("maximum_power_w", "Maximum power", "W", 400000, 50000, 1500000,
           "Powertrain", "Largest power at the wheels."),
        _p("rolling_resistance_coefficient", "Rolling resistance coefficient", "1", 0.012,
           0.0, 0.05, "Vehicle", "Rolling force divided by the normal load (weight plus downforce)."),
        _p("engine_efficiency", "Engine efficiency", "1", 0.30, 0.10, 0.60,
           "Powertrain", "Tractive work divided by fuel energy."),
        _p("fuel_load_l", "Fuel load", "L", 60, 0, 200, "Fuel",
           "Fuel at the start in litres (1 L = 0.001 m^3)."),
        _p("fuel_energy_density_j_per_l", "Fuel energy density", "J/L", 3.2e7, 1.0e7,
           5.0e7, "Fuel", "Fuel energy per litre."),
        _p("fuel_density_kg_per_l", "Fuel density", "kg/L", 0.75, 0.5, 1.0, "Fuel",
           "Fuel mass per litre."),
        _p("race_laps", "Race laps", "1", 10, 1, 100, "Race",
           "Number of laps; must be a whole number."),
        _p("air_density_kg_per_m3", "Air density", "kg/m^3", 1.2, 0.9, 1.4,
           "Environment", "Air density for drag and downforce."),
        _p("distance_step_m", "Distance step", "m", 5.0, 0.5, 20.0, "Numerics",
           "Spacing of the speed-profile points along the circuit."),
    ),
)


STUDIES: dict[str, StudySpec] = {
    spec.study_id: spec for spec in (FULL_RACE, DIGITAL_RACE, CORRIDOR_LAP, AERO_LAP_RACE)
}


def list_studies() -> list[StudySpec]:
    return list(STUDIES.values())


def get_study(study_id: str) -> StudySpec:
    """Return a study or raise ``KeyError`` for an unknown id."""
    return STUDIES[study_id]


def resolve_parameters(study: StudySpec, requested: Mapping[str, Any] | None) -> dict[str, float]:
    """Fill defaults and validate requested values against the schema.

    Raises ``ParameterValidationError`` naming the first offending parameter.
    Values are never clamped: an out-of-bounds request is rejected.
    """
    requested = {} if requested is None else requested
    if not isinstance(requested, Mapping):
        raise ParameterValidationError("parameters", "must be an object")
    known = {p.name for p in study.parameters}
    for name in requested:
        if name not in known:
            raise ParameterValidationError(
                str(name), f"is not a parameter of study {study.study_id}"
            )
    resolved: dict[str, float] = {}
    for spec in study.parameters:
        if spec.name not in requested:
            resolved[spec.name] = spec.default
            continue
        value = requested[spec.name]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ParameterValidationError(spec.name, "must be a number")
        value = float(value)
        if not math.isfinite(value):
            raise ParameterValidationError(spec.name, "must be finite")
        if not spec.minimum <= value <= spec.maximum:
            raise ParameterValidationError(
                spec.name,
                f"{value!r} {spec.unit} is outside [{spec.minimum!r}, {spec.maximum!r}]",
            )
        resolved[spec.name] = value
    return resolved


def full_race_inputs(parameters: Mapping[str, float], seed: int):
    """Map resolved ``full_race`` parameters to ``run_full_race`` keyword inputs.

    Model input errors (for example ``RaceInputError``) propagate unchanged so
    the caller can record the run as invalid.
    """
    from formula_ultimate.physics.circuit import load_circuit_catalog
    from formula_ultimate.physics.longitudinal import VehicleParameters
    from formula_ultimate.physics.race import RaceControl, RaceVehicle
    from formula_ultimate.physics.thermal import ThermalParameters

    p = parameters
    circuit = next(
        c for c in load_circuit_catalog(CIRCUIT_CATALOG_PATH)
        if c.circuit_id == FULL_RACE_CIRCUIT_ID
    )
    vehicle = RaceVehicle(
        vehicle_id="workbench-full-race",
        longitudinal=VehicleParameters(
            p["mass_kg"], p["drag_area_m2"], p["rolling_resistance_coefficient"]
        ),
        commanded_tractive_force_n=p["commanded_tractive_force_n"],
        initial_onboard_energy_j=p["initial_onboard_energy_j"],
        waste_heat_power_w=p["waste_heat_power_w"],
        auxiliary_power_w=p["auxiliary_power_w"],
        thermal_parameters=ThermalParameters(
            p["heat_capacity_j_per_k"],
            p["passive_conductance_w_per_k"],
            p["active_conductance_w_per_k"],
            p["derating_start_temperature_k"],
            p["failure_temperature_k"],
        ),
        initial_temperature_k=p["ambient_temperature_k"],
    )
    control = RaceControl(
        time_step_s=p["time_step_s"],
        timeout_s=p["timeout_s"],
        ambient_temperature_k=p["ambient_temperature_k"],
        active_cooling_command=p["active_cooling_command"],
        random_seed=int(seed),
    )
    return {"circuit": circuit, "vehicle": vehicle, "control": control}


def aero_lap_inputs(parameters: Mapping[str, float]):
    """Map resolved ``aero_lap_race`` parameters to ``AeroLapInputs``.

    ``race_laps`` is passed unchanged (never rounded); the model rejects a
    non-integer value with ``AeroLapInputError``.
    """
    from formula_ultimate.physics.aero_lap import AeroLapInputs

    p = parameters
    race_laps = p["race_laps"]
    if float(race_laps).is_integer():
        race_laps = int(race_laps)
    return AeroLapInputs(
        dry_mass_kg=p["dry_mass_kg"],
        drag_area_m2=p["drag_area_m2"],
        downforce_area_m2=p["downforce_area_m2"],
        tyre_friction_coefficient=p["tyre_friction_coefficient"],
        maximum_power_w=p["maximum_power_w"],
        rolling_resistance_coefficient=p["rolling_resistance_coefficient"],
        engine_efficiency=p["engine_efficiency"],
        fuel_load_l=p["fuel_load_l"],
        fuel_energy_density_j_per_l=p["fuel_energy_density_j_per_l"],
        fuel_density_kg_per_l=p["fuel_density_kg_per_l"],
        race_laps=race_laps,
        air_density_kg_per_m3=p["air_density_kg_per_m3"],
        distance_step_m=p["distance_step_m"],
    )
