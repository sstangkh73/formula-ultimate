# Work 301 Result: Stop the Workbench Loop When the Agent Cannot Run

Status: Completed

Thai companion: `2026-11-28_301_workbench-loop-agent-health-result.th.md`

Plan: `2026-11-28_301_workbench-loop-agent-health-plan.md`

Bug report: `docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md` (Resolved)

## Files changed

- `auto-loop-workbench/tools/agent-health.ps1` (new): `Get-AgentFailureReason`
- `auto-loop-workbench/run-loop.ps1`: dot-sources the helper, protects it,
  probes `claude -p` in preflight before the initial verify, checks every
  iteration with no commit and no change before verify, exit code 5 and a
  `STOPPED:` line in `history.txt`
- `auto-loop-workbench/README.md`, `README.th.md`: exit code 5
- `auto-loop-workbench/progress.md`, `progress.th.md`: Bugs entry, Work 301 log
- `tests/test_workbench_loop_agent_health.py` (new, 6 tests)
- the bug report pair and this plan and result pair, in English and Thai

## Decisions

- Text patterns cover login errors, usage or rate limits, and a non-zero
  exit. The check runs only when the iteration changed nothing, so a word in
  normal output cannot stop a productive iteration.
- The probe runs before the 10-minute initial verify, so a login failure is
  found in seconds.
- Work number 301 is used by this fix. The plan item labelled 301 (package
  skeleton) takes 302, and later plan items use the next free number.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_loop_agent_health` before the helper | 1 | `FAILED (failures=6, errors=1)` |
| same, after the fix | 0 | `Ran 6 tests`, `OK` |
| PowerShell `Parser::ParseFile` on `run-loop.ps1`, `agent-health.ps1` | 0 | 0 errors each |
| one-turn `claude -p` probe after the owner logged in again | 0 | `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1169 tests in 656.536s`, `OK (skipped=11)` |

## Limitations

- The runner paths (preflight probe, per-iteration stop) were checked by the
  parser and by the helper's unit test, not by a simulated failing `claude`
  run of the whole runner.
- Unknown failure text with exit code 0 and no change is still not detected;
  it costs one verify run per iteration as before.

## Follow-up

Restart the loop; it continues with Work 302.
