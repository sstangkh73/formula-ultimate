# Problem Report: A Run-Manager Test Locks `corridor_lap` as Unmapped

Thai companion: `2026-11-28_306_runs-test-locks-corridor-lap-unmapped.th.md`

Status: Resolved (Work 306; test changed by the owner session in `3327812`)

## Problem

`tests/test_workbench_runs.py::ObservableFailureTests::test_unmapped_study_fails_with_message`
runs the real `corridor_lap` study through the default executors and asserts:

```python
run = manager.wait(manager.submit("corridor_lap", {}, 0)["run_id"])
self.assertEqual(run["status"], "failed")
self.assertIn("no model mapping", run["error"])
```

That fixes a temporary Work 304 state as permanent behaviour. The plan
(`docs/plans/workbench_ui_v1/PLAN.md`, Phase 1) and the Gate 3 contract
(`auto-loop-workbench/GOAL.md`) require `corridor_lap` to run and complete.
When the study is mapped to `run_integrated_lap_gate`, this test fails: the
reference lap takes about 43 s of wall time on this machine and ends
`completed`, not `failed` (on a slower machine it may also exceed the 60 s
`wait` default). Gate 2 then fails.

## How it was found

Work 305 prepared the `corridor_lap` executor. A search of `tests/` for
`no model mapping` before registering it showed the conflict.

## Introduced in

`3c471a7` (Work 304, run manager for `full_race`).

## Impact

- The loop may not edit a test file that is already in git (rule in
  `auto-loop-workbench/PROMPT.md`). It cannot map `corridor_lap` without
  breaking Gate 2, so Gate 3 (`test_every_study_runs_with_defaults` and
  `test_telemetry` for `corridor_lap`) cannot pass and the goal cannot be met
  by the loop alone.
- No runtime defect: the API behaves as documented for Work 304.

## Root cause

The test checked the "unmapped study fails observably" path with a real study
id instead of an injected executor. It should have used
`RunManager(..., executors={**EXECUTORS, "corridor_lap": unmapped})` or a
test-only study, the way `test_invalid_model_outcome_and_exceptions_are_observable`
injects its executors.

## Fix

Needs a human, because the file is protected. Options:

1. (Recommended) The project owner changes the test so it injects an
   unmapped executor, keeping the observable-failure check without fixing
   `corridor_lap` as unmapped. For example:
   `manager = self.manager(executors={**EXECUTORS, "corridor_lap": _not_mapped})`
   with `_not_mapped` imported from `formula_ultimate.workbench.executors`.
2. The project owner allows the loop, once, to make that edit as Work 306.
3. Keep `corridor_lap` unmapped and accept that Gate 3 cannot pass.

## Regression test

After the change, `python -m unittest tests.test_workbench_runs` must still
check that an unmapped study ends `failed` with "no model mapping", and the
Gate 3 `corridor_lap` subtests must pass once the executor is registered.

## Resolution (Work 306)

Option 1 was taken. The owner session changed the test in `3327812` so that it
injects its own `not_mapped` placeholder executor; it no longer names the real
study's mapping. Work 306 then registered `run_corridor_lap_study` as
`EXECUTORS["corridor_lap"]` without touching that test. Evidence:
`python -m unittest tests.test_workbench_runs` still checks the "no model
mapping" path and passes, and `tests/test_workbench_corridor_lap.py` (new)
covers the mapped study. See
`docs/work_logs/2026-11-29_306_workbench-corridor-lap-executor-result.md`.
