# Problem Report: The Workbench Loop Ignores a Failed Agent Login

Status: Resolved (Work 301)

Thai companion: `2026-11-28_301_workbench-loop-ignores-agent-login-failure.th.md`

## Problem

`auto-loop-workbench/run-loop.ps1` kept iterating when the headless agent
could not start. Every iteration printed only

```
Failed to authenticate: OAuth session expired and could not be refreshed
```

and the runner then ran the full `verify.ps1` (about 10 minutes) and started
the next iteration. Iterations 1 to 9 (2026-11-28 20:10 to 21:33) made no
commit and no change: `history.txt` shows `commits=0 dirty=False verify=3`
for each of them.

## How it was found

The project owner asked for a status update. The loop's terminal and
`auto-loop-workbench/.loop/iter-001.log` to `iter-009.log` contained only the
login error.

## Introduced in

`a468cfd` (Work 300). The runner pipes the prompt to `claude -p` and never
checks its exit status or output. The preflight checks that the `claude`
command exists, not that it can log in.

## Impact

- About 90 minutes of wall-clock time and nine full verify runs were wasted.
- No workbench work was done. No wrong code was committed.
- Left alone, the loop would have spent its whole 8-hour budget the same way.

## Root cause

No health check of the agent, neither before the first iteration nor after
each `claude -p` call.

## Fix

Work 301:

- New `auto-loop-workbench/tools/agent-health.ps1` with
  `Get-AgentFailureReason -Output <text> -ExitCode <int>`. It returns a reason
  for a login or authentication error, a usage or rate limit message, or a
  non-zero exit, and an empty string otherwise.
- Preflight sends a one-turn probe to `claude -p` before the slow initial
  verify and stops with exit code 5 if the probe fails.
- After every iteration that made no commit and no change, the runner checks
  the agent's output and exit code before running verify. A failure is
  written to `history.txt` as `STOPPED:` and the runner exits with code 5.
- The new helper is added to the protected files.

## Regression test

`tests/test_workbench_loop_agent_health.py` feeds the exact error line above
(and other cases) to `Get-AgentFailureReason` through `pwsh`. It fails before
the fix because the helper does not exist. It is skipped when `pwsh` is not
installed.
