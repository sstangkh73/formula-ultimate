# Work 301 Plan: Stop the Workbench Loop When the Agent Cannot Run

Status: Completed

Thai companion: `2026-11-28_301_workbench-loop-agent-health-plan.th.md`

Bug report: `docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md`

## Objective

Fix the bug from Work 300 (`a468cfd`): the runner kept iterating, and ran the
10-minute verify each time, while `claude -p` failed to log in.

## Scope

- New `auto-loop-workbench/tools/agent-health.ps1` (`Get-AgentFailureReason`).
- `auto-loop-workbench/run-loop.ps1`: agent probe in preflight (before the
  initial verify), failure check after each iteration with no commit and no
  change (before verify), exit code 5, `STOPPED:` line in `history.txt`,
  helper added to the protected files.
- `auto-loop-workbench/README.md` (+ `.th.md`): exit code 5 and what to do.
- New regression test `tests/test_workbench_loop_agent_health.py`.
- `auto-loop-workbench/progress.md` (+ `.th.md`): Bugs entry, Work 301 log,
  next free number 302.

## Validation

1. `python -m unittest tests.test_workbench_loop_agent_health` passes (and
   fails before the helper exists).
2. PowerShell parser: 0 errors in `run-loop.ps1` and `agent-health.ps1`.
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   exits 0 (Gates 1 and 2).
4. After the commit: `run-loop.ps1 -PreflightOnly` exits 0.

## Success criteria

A login failure stops the loop within seconds, with exit code 5 and a clear
message, instead of starting another iteration.

## Risks

- A text pattern could match normal agent output. Mitigation: the check runs
  only when the iteration made no commit and no change.
- The probe costs one short model call per loop start.

## Non-goals

- No change to verify gates, acceptance tests, PROMPT or GOAL.
- No workbench code (Work 302 onward).
