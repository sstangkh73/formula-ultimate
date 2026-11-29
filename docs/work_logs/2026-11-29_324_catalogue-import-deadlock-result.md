# Work 324 result: catalogue lazy-import deadlock (bug 324)

Thai companion: `2026-11-29_324_catalogue-import-deadlock-result.th.md`

Plan: `2026-11-29_324_catalogue-import-deadlock-plan.md`. Status: Completed.
Bug report: `docs/problem_reports/2026-11-29_324_catalogue-lazy-import-deadlock.md` (Resolved).

## Files changed

- `src/formula_ultimate/workbench/catalogues.py`: the physics imports
  (`load_circuit_catalog`, `integrate_corridor`, `load_corridors`) moved from
  the function bodies to module level.
- `tests/test_workbench_catalogue_concurrency.py` (new): 3 fresh-interpreter
  trials; each calls `list_corridors` and `list_circuits` from 8 threads
  behind a barrier and asserts no exception and non-empty results. Standard
  library only, so it runs in CI without FastAPI.
- Problem report 324, this plan and result, progress files (English and Thai).

## Decisions

- Fixed only `catalogues.py`. `executors.py` and `studies.py` keep
  function-level imports; they run inside run-manager worker threads and
  could race the same way on a cold server when two different studies start
  at once. Not seen yet; recorded as follow-up.
- Module-level import is the root-cause fix: the import now happens once in
  the main thread when `app.py` imports `catalogues`, before any request
  thread exists. No lock or retry was added.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python artifacts/repro324.py` (old code, 3 runs) | 0 | 3 of 3 printed `_DeadlockError(... _ModuleLock('formula_ultimate.physics.corridor') ...)` and `KeyError('formula_ultimate.physics')` |
| `python -m unittest tests.test_workbench_catalogue_concurrency` with the HEAD `catalogues.py` swapped in | 1 | `FAIL` in trials 1, 2 and 3 with `_DeadlockError` |
| `python -m unittest tests.test_workbench_catalogue_concurrency tests.test_workbench_catalogues` (fix) | 0 | `Ran 6 tests`, `OK` |
| `python -m unittest tests.test_workbench_catalogue_concurrency`, 4 more runs | 0 | `OK` each (5 of 5 with the run above) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (first) | 1 | Gate 2: `Missing Thai companion for ui\test-results\...\error-context.md` (stale Playwright output, known) |
| same, after `mv ui/test-results artifacts/ui-test-results-324` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 1 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)`; Gate 3 `Ran 14 tests`, `OK`; Gate 4 `Tests 97 passed (97)`; Gate 5 `4 passed`, `1 failed`: test 5 timed out waiting for `optimizer-start` (plan row 317, not built yet). No `_DeadlockError` in the log. |

After the full verify, `ui/test-results` was moved to
`artifacts/ui-test-results-324b` so the next Gate 2 is not broken by it.

## Limitations

- The deadlock is timing-dependent; the test failed 3 of 3 trials on the old
  code on this machine, but a much faster or slower machine could hide it.
- Level-0 claims unchanged; no physics, API shape or UI change.

## Follow-up

- Consider the same module-level import change for `executors.py` and
  `studies.py` if a concurrent run start ever shows the same error.
- Next: plan row 317 (AI Tune workspace).
