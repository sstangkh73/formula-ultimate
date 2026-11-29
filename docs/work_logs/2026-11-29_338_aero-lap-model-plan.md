# Work 338 Plan: Level-0 downforce lap model `aero_lap` (plan row 8a)

Status: Completed

## Objective

Add the one new physics model allowed by the Work 337 owner amendment,
`src/formula_ultimate/physics/aero_lap.py`: a quasi-steady point-mass lap
model on a synthetic closed circuit of straights and constant-radius corners,
with downforce, drag, rolling resistance, one tyre friction coefficient, fuel
in litres with mass that falls as fuel burns, a `fuel_exhausted` outcome and
a per-lap energy residual. Unit tests for every law in `tests/`.

## Scope

- New `src/formula_ultimate/physics/aero_lap.py` (standard library only):
  - `corner_speed_limit_mps(...)` and `power_limited_top_speed_mps(...)` with
    the exact GOAL signatures and closed forms.
  - `CircuitSegment`, `default_circuit()` (four 90 degree corners of radii
    25, 90, 200 and 60 m inside a 1500 m x 700 m box, straights derived so
    the path closes; about 4.24 km), `discretise_circuit(...)` returning
    distance, x, y and corner radius per point.
  - `AeroLapInputs` (all study parameters, SI except litres, 1 L = 0.001 m^3),
    `simulate_aero_lap_race(inputs, circuit=None)` returning a result with
    per-lap records, per-point telemetry and outcome `finished` or
    `fuel_exhausted`.
  - Speed profile: minimum of corner limit, forward pass
    `m a = min(P / v, mu (m g + F_z)) - F_d - F_r`, backward braking pass
    `m a = -(mu (m g + F_z) + F_d + F_r)`, periodic at the lap seam.
  - Energy accounting per step: required force from the speed change plus
    drag and rolling resistance at the mean step speed; positive part is
    tractive, negative part is brake. Residual
    `W_tractive - W_drag - W_rolling - W_brake - delta KE` per lap.
  - Fuel: tractive work / `engine_efficiency` / `fuel_energy_density_j_per_l`;
    mass `dry_mass_kg + fuel_l * fuel_density_kg_per_l`, updated at each lap
    start.
  - Invalid inputs raise `AeroLapInputError`; numerical failures raise
    `AeroLapNumericalError`.
- New `tests/test_aero_lap.py`: closed forms, force balance, infinite corner
  limit, top-speed power balance, circuit closure, energy residual, fuel
  burn and mass, fuel exhaustion, downforce and fuel trends, determinism,
  input validation.

## Who

Codex writes the model and tests from the spec in
`artifacts/codex338_task.md`; Claude reviews with `git diff`, fixes, and
writes logs and the commit.

## Validation

- `python -m unittest tests.test_aero_lap -v`
- `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py -k AeroLapPhysics`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1 and 2 must pass).

## Success criteria

New tests pass; the four `AeroLapPhysics` acceptance tests pass; Gates 1 and
2 pass; no existing physics or simulation file changes.

## Risks

- Euler steps make lap times depend on `distance_step_m`; recorded as a
  Level-0 limitation.
- The energy residual is an accounting identity over the speed profile, so it
  checks bookkeeping, not the force limits; recorded as a limitation.

## Non-goals

No study registry entry (row 8b), no API or vehicle store (8c), no UI (8d),
no guide (8e). No change to existing models. No real circuit or real car data.
