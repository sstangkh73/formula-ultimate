# Work 307 Plan: Agent Failover and Wait-and-Resume for the Workbench Loop

Status: Completed

Thai companion: `2026-11-29_307_workbench-loop-agent-failover-plan.th.md`

## Objective

Owner request (2026-11-29): when one agent (Claude or Codex) runs out of
quota, the other takes over the remaining work; when both are out, the loop
waits until a quota resets and continues by itself.

## Design

- **Claude lead, Codex out:** `tools/codex.sh` recognises a Codex usage or
  rate limit, prints `CODEX_UNAVAILABLE: <reason>` and exits 75. The runner
  also tells Claude in the loop context when Codex is known to be out. PROMPT
  step 6: on exit 75, Claude writes the code itself at once and records it.
- **Claude out, Codex lead:** the runner runs `codex exec --sandbox
  workspace-write` with PROMPT plus a lead addendum. Codex cannot write `.git`
  (checked: `index.lock: Permission denied`), so it writes a commit request
  (`.loop/codex-commit/files.txt` and `message.txt`). The runner checks the
  request (files changed, none protected, none ignored, message passes the
  commit lint), runs `verify.ps1 -RegressionOnly`, stages exactly those files
  and commits. A failing request is reported back to the next iteration and
  nothing is committed.
- **Both out:** the runner sleeps until the earliest reset time it can parse
  from the agents' messages (`resets 12:40am`, `try again in 2 hours 15
  minutes`, `try again at 3:05 PM`; default 30 minutes; plus a 2-minute
  margin), checks for STOP every minute, extends the time budget by the time
  slept, and continues. `-MaxWaitHours` (default 168) caps a single wait.
- **Login failures** are not waited for. An agent with a login failure is
  out for the rest of the run; if no agent is left, the runner exits 5.
- A limit or login message in the last lines of the agent output is checked
  even when the iteration left changes, so a cut-off iteration hands its
  leftovers to the other agent.

## Scope

- `auto-loop-workbench/tools/agent-health.ps1`: `Get-AgentFailureKind`
  (`login`, `limit`, `crash`, empty), `Get-AgentRetryAt`, limit patterns for
  both agents. `Get-AgentFailureReason` keeps its contract.
- `auto-loop-workbench/tools/codex-lead.ps1` (new): lead addendum text and
  `Test-CodexCommitRequest`.
- `auto-loop-workbench/run-loop.ps1`: agent scheduler, Codex lead iteration,
  runner commit on Codex's behalf, wait-and-resume, both preflight probes,
  `-MaxWaitHours`, commit lint on message text.
- `auto-loop-workbench/tools/codex.sh`: exit 75 on Codex limit.
- `auto-loop-workbench/PROMPT.md` (+ `.th.md`), `README.md` (+ `.th.md`).
- New test `tests/test_workbench_loop_failover.py`.
- `auto-loop-workbench/progress.md` (+ `.th.md`).

## Validation

1. `python -m unittest tests.test_workbench_loop_failover tests.test_workbench_loop_agent_health`.
2. PowerShell parser: 0 errors in all changed `.ps1` files; `bash -n` on `codex.sh`.
3. `codex exec -` reads its prompt from stdin (smoke task).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` exits 0.

## Risks

- The runner now commits in Codex lead mode, which Work 300 ruled out. The
  commit only happens after the same checks a Claude commit must pass.
- Reset messages may use formats the parser does not know; the 30-minute
  default then applies and the wait repeats.
- Codex has no network, so a Codex-led item that needs a new package cannot
  finish; the addendum tells it to pick another item and record the need.

## Non-goals

- No change to verify gates, acceptance tests or GOAL.
- No workbench feature code.
