# Work 308 Plan: Setups and Run Comparison

Thai companion: `2026-11-29_308_workbench-setups-and-compare-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "305" (setups
and run comparison). Work numbers shifted: 301 and 307 were used by loop
fixes, so this row takes 308.

## Objective

Let a client save named parameter setups that survive a server restart, and
compare the metrics and parameters of two or more runs with deltas from the
first run.

## Scope

- `src/formula_ultimate/workbench/setups.py` (new): `SetupStore(data_dir)`
  persists `<data_dir>/setups/<setup_id>.json` atomically, reloads on start,
  validates `name` (non-empty string, at most 200 characters), `study_id`
  (unknown → `KeyError`) and `parameters` (through `resolve_parameters`,
  never clamped). Stores resolved parameters with defaults.
- `src/formula_ultimate/workbench/compare.py` (new): `compare_runs(records)`
  builds `metrics` and `parameters` maps, each name →
  `{"unit", "values", "delta_from_first"}` (metrics also `direction`).
  A delta is `null` when either value is `null`. Runs must share one study.
- `src/formula_ultimate/workbench/app.py`: `POST /api/setups` (201),
  `GET /api/setups`, `GET /api/setups/{id}` (404 when unknown),
  `GET /api/compare?run_ids=a,b` (422 for fewer than 2 or more than 10 ids,
  or mixed studies; 404 for an unknown run).
- `tests/test_workbench_setups_compare.py` (new), skipped without FastAPI.

## Who

Codex writes the two modules, the routes and the tests from Claude's spec
(`artifacts/codex308_task.md`). Claude reviews with `git diff`, fixes,
writes the docs and commits.

## Also in this item

The runner's last verify (`last-verify.txt`, 01:49) failed Gate 2 in
`test_workbench_loop_failover.CodexBridgeTest.test_bridge_has_quota_exit_code`
again. Claude found the cause: without Git's `usr/bin` early on `PATH`,
`shutil.which("bash")` returns the WSL launcher
`%LOCALAPPDATA%\Microsoft\WindowsApps\bash.EXE`, which cannot open a Windows
path. The test file and the runner are protected, so this item opens a
problem report and records the owner decision needed; it does not fix it.

## Validation

1. `python -m unittest tests.test_workbench_setups_compare -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_studies -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass.
- Gate 3: `test_setups` and `test_compare` pass.

## Falsification checks

- An out-of-bounds setup parameter gives 422 naming the parameter and stores
  nothing.
- A fresh app on the same `data_dir` lists the saved setup.
- Compare deltas equal `b − a` from the stored run metrics, and a `null`
  metric gives a `null` delta rather than 0.

## Risks

- Comparing runs of different studies has no shared metric meaning; it is
  rejected with 422 instead of guessed.

## Non-goals

- No setup update or delete, no UI work, no physics change, no fix of the
  protected bridge test.
