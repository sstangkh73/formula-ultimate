# Work 332 Result: one-command start script and workbench user guide

Thai companion: `2026-11-29_332_workbench-start-script-and-guide-result.th.md`

Plan: `2026-11-29_332_workbench-start-script-and-guide-plan.md`

Status: Completed

## Files changed

- `scripts/run_workbench.ps1` (new): installs UI packages when
  `ui/node_modules` is missing, builds the UI, checks FastAPI/uvicorn, adds
  `src` to `PYTHONPATH`, and starts
  `python -m formula_ultimate.workbench --host 127.0.0.1 --port P --data-dir D --static-dir ui/dist`.
  Parameters `-Port`, `-DataDir`, `-SkipInstall`, `-SkipBuild`; exit codes 2
  (bad port), 3 (missing tool), 4 (`-SkipBuild` without `ui/dist`), 5 (missing
  extra), else the failing command's code.
- `tests/test_workbench_start_script.py` (new, 9 tests, stdlib only).
- `docs/workbench/USER_GUIDE.md` and `USER_GUIDE.th.md` (new): start script,
  screen layout, shortcuts, the three studies, every workspace, bottom panel,
  Level-0 meaning, assistant providers and environment variables,
  troubleshooting.
- This plan/result pair, `auto-loop-workbench/progress.md` and
  `progress.th.md`.

## Decisions

- Row 319 was done before row 318 because `verify.ps1` stopped at Gate 3 on
  the missing hand-in files and a separate Gate 5 script needed approval that
  an unattended loop cannot get. Row 319 was split: start script and guide
  here; demo setups and screenshots are the next item.
- Review fix: Codex's script used `Write-Error` followed by `exit N` after
  `$ErrorActionPreference = 'Stop'`. `Write-Error` then throws, so the script
  would exit 1 instead of the documented codes. Replaced with a
  `Stop-Workbench` helper that writes to stderr and exits with the given
  code, and added `test_error_exits_keep_their_exit_codes`.
- The guide was written from the UI source (`ui/src/shell/workspaces.ts`,
  `useShortcuts.ts`, panels) and the study registry, not from the plan.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_start_script -v` | 0 | `Ran 9 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 0 | Gate 1 PASS; Gate 2 `Ran 1307 tests`, `OK (skipped=11)`; Gate 3 `Ran 23 tests`, `OK`; Gate 4 build OK, `116 passed`; Gate 5 `6 passed (34.7s)`; `ALL GATES PASSED` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (after docs) | 0 | `REGRESSION GATES PASSED (1-2)` |

Gate 5 ran all six e2e specs on installed Edge, including
`ai-chat.spec.ts` (AI chat runs a study through tools) and the closed-loop
track map. So plan row 318 needed no code fix; its evidence is this run.

## Limitations

- The start script was not run end to end (it starts a long-running server);
  it is checked by static tests, the PowerShell parser and the `-Port 0`
  early-exit test. Gate 5 starts the same server command itself.
- Demo setups and screenshots under `artifacts/` (rest of row 319) are not
  done.
- All results remain Level-0.

## Follow-up

Next item: rest of row 319: demo setups and screenshots under `artifacts/`,
and a final check that `verify.ps1` exits 0 on the clean committed tree.
