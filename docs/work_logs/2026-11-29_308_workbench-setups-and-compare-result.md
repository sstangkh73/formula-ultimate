# Work 308 Result: Setups and Run Comparison

Thai companion: `2026-11-29_308_workbench-setups-and-compare-result.th.md`

Plan: `2026-11-29_308_workbench-setups-and-compare-plan.md`

Status: Completed

## Files changed

- `src/formula_ultimate/workbench/setups.py` (new): `SetupStore`,
  `SetupValidationError`. Setups live in `<data_dir>/setups/<setup_id>.json`,
  written atomically after all validation, reloaded on start (bad files
  skipped). Parameters are resolved with defaults and never clamped.
- `src/formula_ultimate/workbench/compare.py` (new): `compare_runs`,
  `CompareError`, `MAX_COMPARE_RUNS = 10`. Metrics (with `unit`,
  `direction`) and parameters (with `unit`), each with `values` and
  `delta_from_first`. Non-number, non-finite or boolean values become
  `null`; a delta with a `null` side is `null`, never 0.
- `src/formula_ultimate/workbench/app.py`: `POST /api/setups` (201),
  `GET /api/setups`, `GET /api/setups/{id}`, `GET /api/compare?run_ids=...`.
- `tests/test_workbench_setups_compare.py` (new, 6 tests; HTTP tests skip
  without FastAPI).
- `docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md`
  and `.th.md` (new, Status: Open).
- This result, the plan (status), `auto-loop-workbench/progress.md` and
  `progress.th.md`.

## Decisions

- Compare needs 2 to 10 runs of one study; mixed studies → 422, because
  metrics of different studies are not comparable. Unknown run → 404.
- The compare output also carries `study_id`, `claim_level`,
  `primary_metric`, `run_ids`, `statuses` and `outcomes` so the UI can label
  a comparison as Level-0 and show unfinished runs.
- Setup names are stripped and limited to 200 characters.
- The bridge-test failure in the runner's verify is a defect in a protected
  test (`dbb2904`, Work 307). It was diagnosed and reported, not fixed.

## Who

Codex wrote `setups.py`, `compare.py`, the routes and the tests from
`artifacts/codex308_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-015129.log`; 4 of 6 tests were
"not run" in its sandbox because of `PermissionError` on temp dirs). Claude
reviewed with `git diff`, added assertions (later-`null` delta, a nonzero
count of compared metrics, parameter value, mixed-study 422 over HTTP),
added the module docstring, removed an unused import, and wrote the docs.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_setups_compare -v` | 0 | `Ran 6 tests`, `OK` |
| `python -m unittest tests.test_workbench_setups_compare tests.test_workbench_runs tests.test_workbench_studies` | 0 | `Ran 37 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (output `artifacts/verify308.txt`) | 3 | Gate 1 PASS; Gate 2 `Ran 1246 tests`, `OK (skipped=11)`; Gate 3 `Ran 14 tests`, `FAILED (failures=5)` |

The full verify includes Gates 1 and 2, so it stands in for the
`-RegressionOnly` run. Gate 3: `test_setups` and `test_compare` now pass
(failures down from 7 to 5). The remaining failures are `test_sweeps` (3,
subtests included), `test_optimizer` and `test_assistant`, all planned later
items. Gates 4 and 5 were not reached.

## Limitations

- No setup update, rename or delete yet (the UI duplicate/rename in the plan
  may need them in Work 315).
- Compare uses stored run metrics; it does not rerun anything. All values
  stay Level-0.
- The open bridge-test report means Gate 2 still fails when the runner runs
  verify with the WSL `bash` first on `PATH`.

## Follow-up

- Next plan item: parameter sweeps, 1D and 2D, grid limit (Work 309).
- Owner: fix `tests/test_workbench_loop_failover.py::CodexBridgeTest` or the
  runner `PATH` (see the problem report).
