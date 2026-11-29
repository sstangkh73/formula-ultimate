# Work 321 Result: Make Gate 2 Pass in the Runner's Own Verify

Status: Completed

Thai companion: `2026-11-29_321_gate2-runner-environment-fixes-result.th.md`

Plan: `2026-11-29_321_gate2-runner-environment-fixes-plan.md`

Bug reports (both Resolved):
- `docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md` (introduced in `dbb2904`/Work 307)
- `docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md` (conflict between `6b2d4cd` and `a468cfd`/Work 300)

## Files changed

- `tests/test_workbench_loop_failover.py`: `find_bash()` resolves Git Bash
  from the `git` install on Windows and never returns the WindowsApps
  launcher; `bash -n` runs on `auto-loop-workbench/tools/codex.sh` with
  `cwd=ROOT`; new test `test_windowsapps_launcher_first_on_path_is_not_used`.
- `tests/test_repository_contract.py`: `node_modules` in `excluded_parts`.
- both problem reports and their Thai companions: `Status: Resolved`.
- `auto-loop-workbench/progress.md`, `progress.th.md`: Bugs entries, end of
  the "park `ui/node_modules`" procedure, Work 321 log.
- this plan and result pair, in English and Thai.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_loop_failover` with the WindowsApps directory first on `PATH` (`Get-Command bash` = `...\WindowsApps\bash.exe`) | 0 | `Ran 14 tests`, `OK` |
| `python -m unittest tests.test_repository_contract` with `ui/node_modules` present | 0 | `Ran 6 tests`, `OK` (177 subtest failures before) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` with `ui/node_modules` present | 0 | Gate 1 PASS; Gate 2 `Ran 1273 tests in 577.984s`, `OK (skipped=11)` |

## Limitations

- On Windows without Git for Windows, the bridge test is skipped instead of
  failing, because no usable bash exists.

## Follow-up

The loop no longer needs to move `ui/node_modules` aside, and the runner's
own verify can pass Gate 2.
