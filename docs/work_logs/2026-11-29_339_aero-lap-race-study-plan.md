# Work 339 Plan: study `aero_lap_race` (plan row 8b)

Thai companion: `2026-11-29_339_aero-lap-race-study-plan.th.md`

Status: Completed

## Objective

Register the study `aero_lap_race` in the workbench study registry and map it
to the Level-0 model `formula_ultimate.physics.aero_lap.simulate_aero_lap_race`
(Work 338), so `GET /api/studies/aero_lap_race` and `POST /api/runs` work for
it with the parameters, units, metrics and telemetry channels of
`auto-loop-workbench/GOAL.md`, section "Vehicle models".

## Scope

- `src/formula_ultimate/workbench/studies.py`: new `AERO_LAP_RACE` spec
  (13 parameters with the GOAL units, 9 metrics with the GOAL directions,
  primary `race_time_s`, claim level with `Level-0` and `synthetic`,
  description stating 1 L = 0.001 m^3) and `aero_lap_inputs`.
- `src/formula_ultimate/workbench/executors.py`: `run_aero_lap_study` and the
  `EXECUTORS["aero_lap_race"]` entry. Telemetry channels `distance_m`,
  `speed_mps`, `x_m`, `y_m`, `downforce_n`, `fuel_remaining_l`, `lap`,
  `mass_kg`; downsampling to at most 5000 points stays in `runs.py`.
- New `tests/test_workbench_aero_lap_study.py` (skips without FastAPI).

## Defaults (synthetic, generic)

750 kg, CdA 1.1 m^2, ClA 3.0 m^2, mu 1.6, 400 kW, Crr 0.012, efficiency 0.30,
60 L, 3.2e7 J/L, 0.75 kg/L, 10 laps, 1.2 kg/m^3, step 5 m. A probe
(`artifacts/probe339.py`) gave about 3.6 L per lap, `finished`, 0.09 s wall
time for 10 laps.

## Validation

- `python -m unittest tests.test_workbench_aero_lap_study tests.test_workbench_studies tests.test_workbench_runs`
- `python -m unittest auto-loop-workbench.acceptance...` is not importable by
  dotted name; run
  `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py`
  and record which tests pass (study and run tests without `vehicle_id`
  should pass; demo-vehicle tests wait for row 8c).
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1 and 2 must pass), then the full verify (Gate 3 still fails until
  8c).

## Success criteria

`test_study_schema` of the vehicle acceptance suite passes; new unit tests
pass; Gates 1 and 2 pass; no existing suite regresses.

## Risks

- The fake chat provider matches study ids in messages; a new id must not
  break existing chat tests.
- Non-integer `race_laps` is a number within bounds but the model rejects it;
  it must end `invalid` with the model message, never rounded.

## Non-goals

Vehicles API, demo car and `vehicle_id` on runs (row 8c); UI (rows 8d, 8e);
any change to `physics/aero_lap.py`.
