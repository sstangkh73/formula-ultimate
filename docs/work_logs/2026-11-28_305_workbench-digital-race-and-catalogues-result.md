# Work 305 Result: `digital_race` Executor, Circuit and Corridor Catalogues

Thai companion: `2026-11-28_305_workbench-digital-race-and-catalogues-result.th.md`

Plan: `2026-11-28_305_workbench-digital-race-and-catalogues-plan.md`

Status: Completed (partial plan row; `corridor_lap` blocked, see below)

## Files changed

- `src/formula_ultimate/workbench/executors.py`: `digital_race_inputs`,
  `run_digital_race_study`, `DIGITAL_RACE_SECTOR_FRACTIONS`,
  `DIGITAL_RACE_TRAFFIC_EVENT`; `EXECUTORS["digital_race"]` now runs the model.
- `src/formula_ultimate/workbench/catalogues.py` (new): `list_circuits`,
  `list_corridors`.
- `src/formula_ultimate/workbench/app.py`: `GET /api/circuits`,
  `GET /api/corridors`.
- `src/formula_ultimate/workbench/studies.py`: three new `digital_race`
  known limits (sector split, event schedule, hazard depends on pace only).
- `tests/test_workbench_digital_race.py` (new, 10 tests),
  `tests/test_workbench_catalogues.py` (new, 5 tests).
- `docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
  and `.th.md` (new, Status: Open).
- `auto-loop-workbench/progress.md` and `.th.md`.

## Decisions

- `digital_race` mapping: three sectors (0.3, 0.4, 0.3) with shared rates;
  one pace command for every published lap; the weather speed multiplier on
  every sector from lap `race_laps // 2`; one traffic event (lap index 1,
  sector 0). Initial degradation and damage are 0. Hazard coefficients for
  degradation and damage are 0 because the schema has no such parameter.
- Status mapping as for `full_race`: model outcomes `finished`, `failed`
  (reliability, damage, degradation), `depleted` and `timeout` give status
  `completed`; model `invalid` gives status `invalid`; `DigitalRaceInputError`
  gives `invalid` via `ModelInputError`. `failure_mode` is in `replay`.
- Telemetry: sample 0 is the start state; sample *i* is the end of event
  *i − 1* with that event's applied pace, speed and lap index. Distance is the
  running sum of `executed_distance_m`, which is how the model advances it.
- Corridors: polylines come from the model's own `integrate_corridor` with
  station spacing min(2 m, length / 49), so each corridor has at least 50
  points. Closed circles close to 6e-13 m.
- `corridor_lap` was not registered. A committed test asserts that it is
  unmapped (problem report above). The loop continues with later items
  instead of stopping, because they do not depend on it.
- Measured for the coming `corridor_lap` executor: the reference lap
  (throttle 0.3, time step 0.005 s) takes 43 s of wall time for 22.1 s
  simulated and finishes `lap_complete`. Time step 0.01 s ends DNF
  `shaft_connection_failure` after 2 to 4 steps. Throttle 0.5 or 0.8 at
  0.005 s ends DNF `differential_branch_overspeed`. The defaults stay at the
  reference values. Car position is not in the step trace, so the executor
  must rebuild it from the centreline projection (`x = px − e·sin h`,
  `y = py + e·cos h`). That is exact when the projection lands inside a
  station chord.

## Validation

1. `python -m unittest tests.test_workbench_digital_race tests.test_workbench_catalogues tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_health`
   → exit 0, `Ran 51 tests`, `OK`.
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 > artifacts/verify305.txt 2>&1`
   → exit 3 (Gate 3 not yet reached by the plan). This full run contains
   Gates 1 and 2, so a separate `-RegressionOnly` run was not repeated.
   - Gate 1: `material publication boundary: PASS`.
   - Gate 2: `Ran 1220 tests in 660.507s`, `OK (skipped=11)`.
   - Gate 3: `Ran 14 tests`, `FAILED (failures=9)`, down from 12. Now ok:
     `test_circuits`, `test_corridors`, the `digital_race` subtest of
     `test_every_study_runs_with_defaults`, plus the earlier passes
     (`test_health`, `test_study_schema`, `test_input_validation`,
     `test_run_list_and_persistence`, `test_determinism_and_sensitivity`).
     Still failing: `corridor_lap` subtests (blocked), `test_setups`,
     `test_compare`, `test_sweeps`, `test_optimizer`, `test_assistant`
     (later items).
   - Gates 4 and 5: not reached.
3. Smoke script `artifacts/wb305/smoke.py`: default race `finished` in
   3253.7 s simulated (4 ms wall); pace 1.5 with degradation 1e-5 /m →
   `failed` (degradation) after 13 laps; hazard 1e-3 /s → `failed`
   (reliability); energy closure within 8e-6 J in every case.

## Limitations

- Level-0 only. The digital race uses synthetic sector rates on the published
  Monaco race distance; it is not a lap-time prediction.
- One pace command for all laps; per-lap strategy is not exposed yet.
- `corridor_lap` still fails with "no model mapping" until the protected test
  is changed by a human.

## Follow-up

- Work 306 (after the human decision): register the `corridor_lap` executor.
- Next plan item otherwise: setups (save/list, persisted) and run comparison.
