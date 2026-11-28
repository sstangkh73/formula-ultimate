# Work 310 Result: Seeded Optimizer

Thai companion: `2026-11-29_310_workbench-seeded-optimizer-result.th.md`

Plan: `2026-11-29_310_workbench-seeded-optimizer-plan.md`. Status: Completed.

## Files changed

- `src/formula_ultimate/workbench/optimizer.py` (new): `OptimizationManager`,
  `OptimizationValidationError`, `MAX_OPTIMIZATION_BUDGET = 200`,
  `MAX_OPTIMIZATION_VARIABLES = 8`, `INTERRUPTED_OPTIMIZATION_ERROR`,
  `_score`.
- `src/formula_ultimate/workbench/app.py`: `POST /api/optimizations` (202),
  `GET /api/optimizations`, `GET /api/optimizations/{id}`; the optimizer pool
  shuts down before the run pool in the lifespan.
- `tests/test_workbench_optimizer.py` (new, 10 tests; the HTTP test skips
  without FastAPI).

## Who

Codex wrote the module, routes and tests from `artifacts/codex310_task.md`
(log `auto-loop-workbench/.loop/codex/20261129-025140.log`). Codex could not
run Python in its sandbox (`EPERM`). Claude reviewed the diff and fixed:

- **Projected baseline was not used.** `create` computed the baseline moved
  into the variable box but never stored it; `_optimize` evaluated the raw
  base parameters, so a box that excluded the base value would have put the
  baseline evaluation outside its bounds. The record now stores
  `baseline_parameters` and the search starts from it.
- Moved `import time` to module level, removed an unused variable.
- Tests: error messages must name the parameter, duplicate variable case,
  no optimization recorded after rejected requests, the baseline run itself
  has the projected value, reload lists both records, HTTP checks for
  `metric`, `direction`, `claim_level`, out-of-bounds 422 naming the
  parameter, and budget 1 → 422.

## Decisions

- Algorithm: baseline, then `(budget - 1) // 2` seeded uniform samples, then
  a (1+1) evolution strategy around the incumbent in normalised coordinates
  (step 0.2, ×1.5 on success, ×0.6 on failure, floor 1e-3, cap 0.5). Numpy
  `default_rng(seed)` only. The search is local; results are "better than
  the baseline", not proven optima.
- A base value outside a variable's box is moved to the nearest box bound
  for the baseline evaluation and listed in `projected_variables`; the
  request's own `base_parameters` are kept unchanged in the record. User
  bounds are never clamped: bounds outside the study bounds give 422.
- Failed, invalid or non-finite evaluations score `+inf`, stay visible with
  their status and error, and the optimization still ends `completed`. With
  no finite value, `best` is the baseline.
- An optimization that is `queued`/`running` at reload becomes `failed` with
  `INTERRUPTED_OPTIMIZATION_ERROR`; it is not resumed.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_optimizer -v` | 0 | `Ran 10 tests`, `OK` |
| `python -m unittest auto-loop-workbench/acceptance/test_workbench_api.py -k test_optimizer -k test_sweeps` | 0 | `Ran 2 tests`, `OK` |
| `python -m unittest tests.test_workbench_sweeps tests.test_workbench_runs` | 0 | `Ran 22 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 PASS (`Ran 1262 tests`, `OK (skipped=11)`); Gate 3 FAIL (`Ran 14 tests`, `failures=1`, only `test_assistant`); Gates 4 and 5 not reached |

The full verify includes the `-RegressionOnly` gates (1 and 2), so they were
not run a second time.

## Limitations

- No cancel. A `corridor_lap` optimization takes about 43 s per evaluation,
  and app shutdown waits for a running optimization to finish its budget.
- Single objective (the study's primary metric). Level-0 results only.
- The 308 bridge-test report stays open; the runner's verify may still fail
  Gate 2 on it while the agent shell passes.

## Follow-up

- Work 311: AI assistant (`POST /api/assistant/explain`, `fake` and
  `anthropic` providers, 503 naming `ANTHROPIC_API_KEY`).
