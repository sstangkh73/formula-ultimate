# Work 305 Plan: `digital_race` Executor, Circuit and Corridor Catalogues

Thai companion: `2026-11-28_305_workbench-digital-race-and-catalogues-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "304"
(`digital_race` and `corridor_lap` studies, `/api/circuits`,
`/api/corridors`). This work item covers part of that row only. See "Split".

## Objective

Let a client run the `digital_race` study over HTTP and read its metrics,
replay metadata, hash and telemetry. Let it list the 10 catalogue circuits
and the synthetic corridors as polylines that the UI can draw.

## Split

The `corridor_lap` executor is left out of this item on purpose. The
committed test `tests/test_workbench_runs.py::ObservableFailureTests::test_unmapped_study_fails_with_message`
(Work 304) asserts that a `corridor_lap` run fails with "no model mapping".
Mapping the study would make Gate 2 fail. The loop may not edit a test file
that is already in git, so a human must decide. The question is recorded
in `auto-loop-workbench/progress.md` ("Needs a human decision") and in the
problem report `docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`.
The loop is not stopped, because the remaining plan items do not depend on
`corridor_lap`; stopping would leave the iteration budget idle. Corridor geometry
(`/api/corridors`) does not depend on that test, so it is in scope.

## Scope

- `src/formula_ultimate/workbench/executors.py`: `run_digital_race_study`
  builds a `DigitalRaceScenario` on the fixed circuit (`monaco_2026`):
  three sectors (lap fractions 0.3, 0.4, 0.3) that share the schema's base
  speed, energy, degradation and damage rates; one `LapStrategyCommand` per
  published lap with the schema's pace factor; a weather condition with
  `weather_speed_multiplier` on every sector from lap `race_laps // 2`
  onwards; one traffic event (lap index 1, sector 0) with `traffic_delay_s`.
  Hazard coefficients for degradation and damage are 0 (not in the schema)
  and initial degradation and damage are 0. `DigitalRaceInputError` →
  `ModelInputError` (`invalid`). Model outcome `invalid` → status `invalid`
  with the reason. Other outcomes (`finished`, `failed`, `depleted`,
  `timeout`) → status `completed`.
  Telemetry: one sample at t = 0 plus one per event end (zero-order hold of
  event quantities). Channels: `distance_m`, `speed_mps` (event effective
  travel speed), `remaining_energy_j`, `degradation`, `damage`, `pace_factor`,
  `lap_index`, `energy_accounting_residual_j`.
  Metrics: `race_time_s` only when finished, otherwise `null`.
- `src/formula_ultimate/workbench/catalogues.py` (new): `list_circuits()`
  from `config/circuits/real_circuits_v1.json` through
  `load_circuit_catalog`; `list_corridors()` from
  `config/circuits/closed_loop_controller_corridors_v1.json` through
  `load_corridors` and `integrate_corridor` (station spacing chosen so every
  corridor has at least 50 points). Each corridor: `corridor_id`,
  `circuit_id`, `closed_loop`, `length_m`, `points` (`[x_m, y_m]`),
  `closure_gap_m`, width envelope and the evidence note. No material data.
- `src/formula_ultimate/workbench/app.py`: `GET /api/circuits`,
  `GET /api/corridors`.
- `src/formula_ultimate/workbench/studies.py`: `digital_race` known limits
  name the fixed sector split and event schedule.
- `tests/test_workbench_digital_race.py` and
  `tests/test_workbench_catalogues.py` (new). HTTP tests skip without
  FastAPI.

## Validation

1. `python -m unittest tests.test_workbench_digital_race tests.test_workbench_catalogues -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_health -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass.
- Gate 3: `test_circuits`, `test_corridors` and the `digital_race` subtest
  of `test_every_study_runs_with_defaults` pass. The `corridor_lap` subtests
  still fail (blocked, see "Split").

## Falsification checks

- Same parameters and seed give the same hash; a different seed with a
  non-zero hazard gives a different reliability draw sequence result.
- A high pace with a high wear rate ends with outcome `failed` (degradation
  or damage), not `finished`, and `race_time_s` is `null`.
- Energy closes: consumed + remaining = initial within 1e-3 J.

## Risks

- The digital race strategy has 78 lap commands; one pace factor for every
  lap hides per-lap strategy. Recorded as a known limit.

## Non-goals

- No `corridor_lap` executor (blocked). No change to physics models. No
  real-circuit centreline geometry.
