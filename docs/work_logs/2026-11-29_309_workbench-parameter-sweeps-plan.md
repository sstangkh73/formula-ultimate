# Work 309 Plan: Parameter Sweeps

Thai companion: `2026-11-29_309_workbench-parameter-sweeps-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "306" (parameter
sweeps, 1D and 2D, grid limit). Work numbers shifted: 301 and 307 were used
by loop fixes, so this row takes 309.

## Objective

Let a client run a 1D or 2D grid of one study over one or two parameters and
read the study's primary metric at every grid cell, each cell being a real
model run with its own `run_id`.

## Scope

- `src/formula_ultimate/workbench/sweeps.py` (new): `SweepManager(data_dir,
  runs)`, `SweepValidationError`, `MAX_SWEEP_POINTS = 400`.
  - Validation before any run is queued: study (unknown → `KeyError`),
    `base_parameters` through `resolve_parameters`, `axes` a list of 1 or 2
    objects with distinct parameter `name`s of the study and a non-empty
    `values` list without duplicates; every value checked with
    `resolve_parameters` (so the 422 names the parameter, never clamped);
    grid size (product of axis lengths) at most 400; seed an integer.
  - Grid points: Cartesian product, first axis outer; each submitted through
    `RunManager.submit` with the same seed.
  - Persisted definition `<data_dir>/sweeps/<sweep_id>.json` (atomic).
    Status and point values are derived live from the run records:
    `queued` when every point is queued, `running` while any point is not
    terminal, `completed` once every point is terminal. A point whose run
    failed or is invalid keeps that status and a `null` `metric_value`; the
    sweep does not hide it.
- `src/formula_ultimate/workbench/app.py`: `POST /api/sweeps` (202),
  `GET /api/sweeps`, `GET /api/sweeps/{id}` (404 when unknown).
- `tests/test_workbench_sweeps.py` (new), skipped without FastAPI.

## Who

Codex writes the module, the routes and the tests from Claude's spec
(`artifacts/codex309_task.md`). Claude reviews with `git diff`, fixes,
writes the docs and commits.

## Experiment definition

- Independent variables: axis parameters and their values.
- Dependent variable: the study's `primary_metric` per grid cell.
- Controls: same `base_parameters`, same seed, same model version for every
  point.
- Success: one terminal point per grid cell, values equal those of separate
  runs with the same inputs. Failure: missing, duplicated or clamped points.

## Validation

1. `python -m unittest tests.test_workbench_sweeps -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_setups_compare -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass.
- Gate 3: `test_sweeps` passes; only optimizer and assistant remain.

## Falsification checks

- An out-of-bounds axis value or a 401-point grid gives 422 and queues no
  run (run count unchanged).
- A sweep point's `metric_value` equals the metric of a separate run with the
  same resolved parameters and seed (same `result_sha256`).
- A fresh app on the same `data_dir` still returns the sweep.

## Risks

- A 400-point `corridor_lap` sweep takes hours (about 43 s per lap). The
  limit is the contract's; no cancel exists yet. Recorded as a limitation.

## Non-goals

- No cancel, no heatmap or UI, no optimizer, no physics change.
