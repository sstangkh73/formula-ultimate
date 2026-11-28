# Work 310 Plan: Seeded Optimizer

Thai companion: `2026-11-29_310_workbench-seeded-optimizer-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "307" (seeded
optimizer). Work numbers shifted: 301 and 307 were used by loop fixes, so
this row takes 310.

## Objective

Let a client ask the workbench to search a bounded box of one to eight study
parameters for a better primary metric, within a fixed evaluation budget, with
a seed that makes the search repeatable. Every evaluation is a real model run
with its own `run_id`.

## Scope

- `src/formula_ultimate/workbench/optimizer.py` (new):
  `OptimizationManager(data_dir, runs)`, `OptimizationValidationError`,
  `MAX_OPTIMIZATION_BUDGET = 200`, `MAX_OPTIMIZATION_VARIABLES = 8`.
  - Validation before any run is queued: study (unknown → `KeyError`), seed
    an integer, `base_parameters` through `resolve_parameters`, `variables` a
    non-empty list of distinct study parameters with finite numeric
    `minimum < maximum` inside the study bounds (otherwise
    `ParameterValidationError` naming the parameter → 422), `budget` an
    integer from 2 to 200.
  - Algorithm (numpy only, `numpy.random.default_rng(seed)`): evaluation 0 is
    the baseline (base parameters; a variable whose base value lies outside
    its box is moved to the nearest box bound and listed in
    `projected_variables`). Then a uniform exploration phase of
    `(budget - 1) // 2` points, then a (1+1) evolution strategy around the
    incumbent in normalised coordinates (initial step 0.2, ×1.5 on success,
    ×0.6 on failure, minimum 1e-3), candidates clipped to the box. Runs are
    submitted one at a time through `RunManager` and awaited, because each
    step depends on the last.
  - A run that ends `failed`/`invalid`, or with a `null`/non-finite metric,
    counts as worse than any finite value and is kept visible in
    `evaluations`. `best` is the best finite evaluation (ties → earliest);
    when none is finite, `best` is the baseline with its `null` metric.
  - Persisted record `<data_dir>/optimizations/<id>.json` (atomic), updated
    after every evaluation. A record still `queued`/`running` at reload
    becomes `failed` with an "interrupted" error. Background work runs in a
    single-worker thread pool, shut down with the app.
- `src/formula_ultimate/workbench/app.py`: `POST /api/optimizations` (202),
  `GET /api/optimizations`, `GET /api/optimizations/{id}` (404 when unknown),
  shutdown in the lifespan.
- `tests/test_workbench_optimizer.py` (new), skipped without FastAPI only
  for the HTTP cases.

## Who

Codex writes the module, the routes and the tests from Claude's spec
(`artifacts/codex310_task.md`). Claude reviews with `git diff`, fixes,
writes the docs and commits.

## Experiment definition

- Independent variables: the optimisation variables and their boxes, budget,
  seed.
- Dependent variable: the study's primary metric of each evaluation.
- Controls: same base parameters, same run seed, same model version.
- Success: at most `budget` evaluations, all inside their boxes, `best` no
  worse than `baseline`, same request → same evaluations and `best`.
- Failure: an evaluation outside its box, a `best` worse than the baseline,
  a metric not from a run, or a hidden failed evaluation.

## Validation

1. `python -m unittest tests.test_workbench_optimizer -v`
2. `python -m unittest tests.test_workbench_sweeps tests.test_workbench_runs -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass in the agent shell.
- Gate 3: `test_optimizer` passes; only `test_assistant` remains.

## Falsification checks

- On a fake executor with a known minimum, the optimizer gets closer to it
  than the baseline (it actually searches, not only returns the baseline).
- Two requests with the same seed give identical evaluation parameters; a
  different seed gives different ones.
- Bounds outside the study bounds, `minimum >= maximum`, budget 1 or 201, or
  an unknown variable → 422 and no run queued.
- A failing executor leaves evaluations with status `failed` and `null`
  metric; the optimization still completes and `best` is the baseline.

## Risks

- `corridor_lap` evaluations take about 43 s each, so a budget of 200 takes
  hours. No cancel exists yet; recorded as a limitation.
- The (1+1) ES is a local method; it finds a better point, not a proven
  optimum. The result must not be described as optimal.

## Non-goals

- No cancel, no UI, no multi-objective search, no physics change.
