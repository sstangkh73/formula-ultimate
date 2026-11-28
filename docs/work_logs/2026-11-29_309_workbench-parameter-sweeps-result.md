# Work 309 Result: Parameter Sweeps

Thai companion: `2026-11-29_309_workbench-parameter-sweeps-result.th.md`

Plan: `2026-11-29_309_workbench-parameter-sweeps-plan.md`

Status: Completed

## Files changed

- `src/formula_ultimate/workbench/sweeps.py` (new): `SweepManager`,
  `SweepValidationError`, `MAX_SWEEP_POINTS = 400`.
- `src/formula_ultimate/workbench/app.py`: `POST /api/sweeps` (202),
  `GET /api/sweeps`, `GET /api/sweeps/{id}` (404 when unknown).
- `tests/test_workbench_sweeps.py` (new, 6 tests; the HTTP test skips
  without FastAPI and httpx).

## Decisions

- Every grid point is a real run submitted through `RunManager.submit`, so
  it has its own `run_id`, `result_sha256` and telemetry. No metric is
  computed by the sweep itself.
- Everything is validated before the first run is queued. The grid-size
  limit is checked before per-value validation, so a 21×20 grid is rejected
  cheaply. Duplicate values on one axis and a repeated axis name are 422,
  because they would give duplicate grid cells.
- Only the definition is stored (`<data_dir>/sweeps/<sweep_id>.json`).
  Status, points, `counts` and `best` are derived live from the run records,
  so a reload shows interrupted runs as `failed` (from `RunManager`) and a
  missing run record as a `failed` point with `error "run record not found"`.
- Sweep `status` is `completed` once every point is terminal, even when some
  points `failed` or are `invalid`; those points keep their status and a
  `null` `metric_value`. `best` uses only `completed` points with a finite
  metric, by the metric's `direction`; ties go to the lowest index.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_sweeps -v` | 0 | `Ran 6 tests`, `OK` |
| `python -m unittest tests.test_workbench_runs tests.test_workbench_setups_compare` | 0 | `Ran 22 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 PASS (`Ran 1252 tests`, `OK (skipped=11)`); Gate 3 FAIL as expected (`Ran 14 tests`, `failures=2`: `test_optimizer`, `test_assistant`; `test_sweeps` passes); Gates 4 and 5 not reached |

The full verify covers the regression-only gates (1 and 2), so
`-RegressionOnly` was not run separately.

## Falsification checks

- Out-of-bounds, non-number, unknown-name, empty, duplicate, 3-axis,
  401-plus-point and bool-seed requests raise and leave both the run list
  and `sweeps/` empty (`test_validation_queues_nothing`).
- Over HTTP with the real `full_race` model, a sweep point's `metric_value`
  equals the run's metric, and a separate `POST /api/runs` with the point's
  parameters and seed gives the same `result_sha256`.
- Exactly 400 points is accepted and gives 400 distinct pairs.

## Who

Codex wrote `sweeps.py`, the routes and the tests from
`artifacts/codex309_task.md` (log `.loop/codex/20261129-021913.log`). Claude
reviewed the diff and found that the first tests missed several spec cases
and had one case that tested the wrong error (unknown name instead of empty
values). Codex fixed the tests from `artifacts/codex309_fix.md` (log
`.loop/codex/20261129-022334.log`). Codex's sandbox cannot create temp
directories, so Claude ran every test.

## Limitations

- No cancel: a 400-point `corridor_lap` sweep (about 43 s per lap, two
  workers) takes hours. All Level-0.
- Runs of a sweep share the global two-worker pool with single runs.
- The open bridge-test report (Work 308) still affects the runner's own
  verify; Gate 2 passed in this shell.

## Follow-up

- Work 310: seeded optimizer (`POST/GET /api/optimizations`).
