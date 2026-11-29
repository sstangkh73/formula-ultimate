# Work 324 plan: catalogue lazy-import deadlock (bug 324)

Thai companion: `2026-11-29_324_catalogue-import-deadlock-plan.th.md`

Status: Completed

## Objective

Concurrent first calls of `list_circuits` and `list_corridors` must never
raise an import `_DeadlockError` or `KeyError`. Problem report:
`docs/problem_reports/2026-11-29_324_catalogue-lazy-import-deadlock.md`.

## Scope and planned files

- `src/formula_ultimate/workbench/catalogues.py`: move the three
  function-level physics imports to module level.
- New `tests/test_workbench_catalogue_concurrency.py`: subprocess regression
  test (standard library only, no FastAPI needed), fails on the old code.
- Problem report, this plan, result, progress files (English and Thai).

## Validation

- `python -m unittest tests.test_workbench_catalogue_concurrency tests.test_workbench_catalogues -v`
- Prove the new test fails with the old `catalogues.py` (stash-free: run it
  against `git show HEAD:...` copy in `artifacts/`).
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1 and 2), then the full verify since the API is touched.

## Success criteria

New test passes 5 of 5 runs with the fix and fails on the old code; Gates 1
and 2 pass.

## Risks

- Deadlock is timing-dependent; the test uses 8 threads and a barrier and
  repeats the trial several times in one subprocess run to keep it reliable.
- Other workbench modules (`executors.py`, `studies.py`) use the same lazy
  pattern; they run inside run-manager threads. Out of scope here, recorded
  as follow-up unless the test shows them failing.

## Non-goals

No physics change, no API shape change, no UI change.
