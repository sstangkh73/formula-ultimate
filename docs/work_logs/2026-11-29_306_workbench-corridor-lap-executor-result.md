# Work 306 Result: `corridor_lap` Executor

Thai companion: `2026-11-29_306_workbench-corridor-lap-executor-result.th.md`

Plan: `2026-11-29_306_workbench-corridor-lap-executor-plan.md`

Status: Completed

## Files changed

- `src/formula_ultimate/workbench/executors.py`: `CORRIDOR_LAP_*` constants,
  `_corridor_lap_static_chain()` (cached load of the model chain, as
  `scripts/experiments/run_integrated_lap_gate.py` does), `corridor_lap_inputs`,
  `run_corridor_lap_study`; `EXECUTORS["corridor_lap"]` now maps to it
  (`_not_mapped` is kept for the placeholder path).
- `tests/test_workbench_corridor_lap.py` (new, 7 tests; the HTTP test skips
  without FastAPI).
- `docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`
  and `.th.md`: `Status: Resolved`, resolution section appended.
- This plan and result (English and Thai), `auto-loop-workbench/progress.md`
  and `progress.th.md`.

## Decisions

- Corridor fixed to `synthetic_circle_left_r50` (the config's reference
  corridor). The eight schema parameters override the `lap` section of a deep
  copy of `config/vehicle/integrated_level0_lap_gate_v1.json`; the model's own
  loader validates them (`IntegratedLapGateError` → `invalid`).
- `sample_stride=1`, so telemetry has one sample per step plus a t = 0 start
  sample. The run manager downsamples to ≤ 5000 points (default lap ≈ 4420 steps).
- Car position = centreline foot point + cross-track error × left normal of
  the desired heading. Speed = step spatial distance / time step.
- Model `status == "failed"` (energy residual above tolerance) or outcome
  `invalid` → workbench `invalid` with the terminal reason and the residual
  numbers. `DNF` → `completed` with outcome `DNF`. `lap_time_s` only when
  finished.
- The seed is recorded but the model is deterministic
  (`replay.deterministic_model = true`).
- Review change: the spec (mine) expected zero gains to give
  `corridor_departure`; the model reports DNF `differential_branch_overspeed`
  instead. The test now asserts a non-finishing DNF and records the observed
  reason, rather than pinning a reason the model does not produce.
- Review change: the HTTP test accepts 201 or 202, as the contract allows.
- Codex also wrote a `Stopped` result and set the plan to `Stopped`, because
  its sandbox could not write the run directory. Those files were deleted and
  the plan restored to `In progress`. Everything passed outside the sandbox
  (below).

## Commands and results

1. `python -m unittest tests.test_workbench_corridor_lap -v` → exit 0,
   `Ran 7 tests in 50.213s`, `OK`.
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (before the change, to check the earlier failing verify) → exit 0,
   `Ran 1233 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)`.
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (with the change) →
   exit 3. Gate 1 PASS. Gate 2 PASS (`Ran 1240 tests in 576.505s`,
   `OK (skipped=11)`). Gate 3 FAIL as expected (`Ran 14 tests`,
   `failures=7`, down from 9): the remaining failures are all 404s from
   endpoints of later items (`test_setups`, `test_compare`, `test_sweeps` ×3,
   `test_optimizer`, `test_assistant`). The `corridor_lap` subtests of
   `test_every_study_runs_with_defaults` and `test_telemetry` pass. Gates 4
   and 5 not reached.

Default lap evidence: completed / finished / `lap_complete`, lap time between
20 and 25 s (reference ≈ 22.1 s), largest relative energy residual ≤ 1e-3,
path closes within 0.5 m.

## Earlier verify failure

`.loop/last-verify.txt` (01:16) showed `test_bridge_has_quota_exit_code`
failing with `/bin/bash: C:\...\codex.sh: No such file or directory`. The file
exists, and the test passes in both verify runs above. The message suggests
`bash` resolved to a launcher that cannot read Windows paths (such as the WSL
`bash.exe`) in that runner environment. Not reproduced, so no bug report was
opened. The note is in progress.md.

## Limitations

- Level-0 synthetic lap only; no real-circuit centreline. One corridor.
- A default run takes about 40 s wall time, so sweeps and optimizer runs on
  `corridor_lap` will be slow.
- The seed has no effect on the model output.

## Follow-up

- Next plan item: setups (save/list, persisted) and run comparison
  (`POST/GET /api/setups`, `GET /api/compare`) as Work 308.
