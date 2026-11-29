# Work 339 Result: study `aero_lap_race` (plan row 8b)

Thai companion: `2026-11-29_339_aero-lap-race-study-result.th.md`

Plan: `2026-11-29_339_aero-lap-race-study-plan.md`

Status: Completed

## Files changed

- `src/formula_ultimate/workbench/studies.py`: new `AERO_LAP_RACE` spec
  (13 parameters with the GOAL units, 9 metrics with the GOAL directions,
  primary `race_time_s`, claim level with `Level-0` and `synthetic`,
  description with "1 L = 0.001 m^3"), registered in `STUDIES`; new
  `aero_lap_inputs(parameters)` mapping to `AeroLapInputs`.
- `src/formula_ultimate/workbench/executors.py`: `run_aero_lap_study` and
  `EXECUTORS["aero_lap_race"]`. Channels `distance_m`, `speed_mps`, `x_m`,
  `y_m`, `downforce_n`, `fuel_remaining_l`, `lap`, `mass_kg`; replay has the
  circuit name, lap length, step, laps and seed; residuals have the maximum
  and per-lap energy residuals.
- New `tests/test_workbench_aero_lap_study.py` (11 tests: 7 executor tests,
  4 HTTP tests that skip without FastAPI).

## Decisions

- Defaults are the synthetic generic values from the Work 338 notes (750 kg,
  CdA 1.1, ClA 3.0, mu 1.6, 400 kW, Crr 0.012, efficiency 0.30, 60 L,
  3.2e7 J/L, 0.75 kg/L, 10 laps, 1.2 kg/m^3, 5 m). The default run finishes
  with about 3.6 L per lap.
- `fuel_load_l` bounds are [0, 200] L; 0 L is allowed and ends at once as
  `fuel_exhausted`, a valid result.
- `race_laps` is never rounded: a non-integer value goes to the model, which
  raises `AeroLapInputError`, and the run ends `invalid` with an error that
  names `race_laps`.
- The model is deterministic; the seed is only recorded in `replay`.
- `AeroLapNumericalError` is not caught, so the run manager records it as
  `failed`.
- The full `verify.ps1` was not run: Gate 3 is known to fail until row 8c,
  so the full run would repeat Gate 2 (11 min) and stop at Gate 3. Gate 3
  ran directly instead (below). Gates 4 and 5 were not run (no UI change).

## Validation

| Command | Exit | Output |
| --- | --- | --- |
| `python -m unittest tests.test_workbench_aero_lap_study tests.test_workbench_studies tests.test_workbench_runs tests.test_workbench_chat` | 0 | `Ran 57 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py` | 1 | `Ran 22 tests`, `FAILED (failures=14, errors=1)`; 7 pass, including `test_study_schema` and the 4 `AeroLapPhysics` tests |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1351 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 1 | `Ran 45 tests`, `FAILED (failures=14, errors=1)`; every failure is in `VehicleContract` (was 18 in the last runner verify) |

The 15 remaining vehicle failures are 404s from `/api/vehicles` and a
`KeyError: 'vehicle_id'` on run records: plan row 8c.

## Who

Codex wrote the spec implementation and the tests from
`artifacts/codex339_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-231806.log`). Its sandbox could not
run the HTTP tests (`WinError 5`). Claude wrote the spec, chose the defaults
from a model probe (`artifacts/probe339.py`), reviewed the diff, and ran all
tests. No changes after review.

## Limitations

- Level-0, synthetic circuit only; no vehicle store yet, so
  `vehicle_id` is ignored by `POST /api/runs`.
- The track map and 3D view do not yet show `aero_lap_race` runs in the
  Circuit workspace (plan rows 8d/8e).

## Follow-up

Work 340, plan row 8c: vehicles API, the demo car and its `.glb`,
`vehicle_id`/`vehicle_name` on runs, assistant tools for the new routes.
