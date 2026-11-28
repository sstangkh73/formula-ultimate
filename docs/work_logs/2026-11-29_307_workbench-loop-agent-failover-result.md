# Work 307 Result: Agent Failover and Wait-and-Resume for the Workbench Loop

Status: Completed

Thai companion: `2026-11-29_307_workbench-loop-agent-failover-result.th.md`

Plan: `2026-11-29_307_workbench-loop-agent-failover-plan.md`

## Files changed

- `auto-loop-workbench/tools/agent-health.ps1`: `Get-AgentFailureKind`,
  `Get-AgentRetryAt`, `Get-OutputTail`, Codex limit and login patterns;
  `Get-AgentFailureReason` keeps its Work 301 contract.
- `auto-loop-workbench/tools/codex-lead.ps1` (new): `Get-CodexLeadAddendum`,
  `Test-CodexCommitRequest`.
- `auto-loop-workbench/run-loop.ps1`: Claude and Codex preflight probes,
  agent scheduler, Codex lead iterations, runner commit on Codex's behalf,
  wait-and-resume with STOP checks and budget extension, `-MaxWaitHours`,
  `Test-CommitMessageText`, invariant-culture timestamps (the machine uses
  the Thai Buddhist calendar), new helper in the protected files.
- `auto-loop-workbench/tools/codex.sh`: exit 75 and `.loop/codex-limit.txt`
  on a Codex usage or rate limit.
- `auto-loop-workbench/PROMPT.md`, `PROMPT.th.md`: what Claude does on exit
  75 and when it may be cut off.
- `auto-loop-workbench/README.md`, `README.th.md`, `progress.md`,
  `progress.th.md`.
- `tests/test_workbench_loop_failover.py` (new, 13 tests).
- this plan and result pair, in English and Thai.

## Decisions

- **Claude stays the lead** whenever it has quota, because it reviews Codex's
  diffs and installs packages. Codex leads only while Claude is out.
- **The runner commits for Codex.** A sandbox test showed Codex cannot write
  `.git` (`fatal: Unable to create '.../.git/index.lock': Permission
  denied`). The runner commits only the requested files, only if none is
  protected or ignored, the message passes the same lint as Claude's
  commits, nothing else is staged, `git diff --cached --check` is clean, and
  `verify.ps1 -RegressionOnly` passes. Otherwise nothing is committed and the
  reason goes to the next Codex iteration.
- **Failures are read from the output tail** (last 15 lines), and a
  productive iteration that exited 0 is never treated as failed.
- **Waiting extends the time budget**, so `-MaxHours` counts working time.
- A crash with no change still stops the loop (exit 5), as in Work 301.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `codex exec --sandbox workspace-write` asked to `git add` and `git commit` in a scratch repo | 0 | both git commands failed: `index.lock: Permission denied`; no commit |
| `echo "Reply with the single word OK." \| codex exec --sandbox read-only -` | 0 | `OK` |
| `python -m unittest tests.test_workbench_loop_failover tests.test_workbench_loop_agent_health` | 0 | `Ran 19 tests`, `OK` |
| PowerShell `Parser::ParseFile` on `run-loop.ps1`, `agent-health.ps1`, `codex-lead.ps1` | 0 | 0 errors each |
| `bash -n auto-loop-workbench/tools/codex.sh` | 0 | OK |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1233 tests in 534.540s`, `OK (skipped=11)` |

The first test run failed 7 tests because of the test harness, not the
helpers. `ConvertFrom-Json` turned the ISO date into a `DateTime`, PowerShell
unrolled empty and single-item arrays, and the Thai Buddhist calendar shifted
parsed years to 1483. The harness now passes the date with a space, returns
arrays with `,@(...)`, and parses and prints with `InvariantCulture`.

## Limitations

- The whole runner was not run in a simulated quota failure. The helpers are
  unit-tested, and the runner is checked by the parser and by its wiring.
- Reset messages in unknown formats fall back to a 30-minute wait, which
  repeats until the agent answers.
- A Codex-led item that needs a new package cannot finish; Codex records the
  need and takes another item.
- Codex output may have noise lines (for example an `rmcp` MCP transport
  error). Only the specific limit and login patterns count.

## Follow-up

Restart the loop. Work 306 (`corridor_lap` executor) comes next.
