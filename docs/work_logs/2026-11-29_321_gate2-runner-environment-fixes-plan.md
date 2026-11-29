# Work 321 Plan: Make Gate 2 Pass in the Runner's Own Verify

Status: Completed

Thai companion: `2026-11-29_321_gate2-runner-environment-fixes-plan.th.md`

Bug reports:
- `docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md`
- `docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md`

## Objective

Gate 2 fails in every verify that the runner runs (`verify=2` in
`history.txt` for iterations 2 to 13), so the loop can never reach "done".
The owner asked to fix both causes now. Both tests are protected from loop
edits, so this is an owner-session work item.

## Scope

- `tests/test_workbench_loop_failover.py` (bug from Work 307, `dbb2904`): find
  Git Bash from the `git` install on Windows instead of the first `bash` on
  `PATH` (the WSL launcher in the runner's environment), and run `bash -n` on
  the repository-relative path with `cwd=ROOT`. Add a regression test that
  puts the WindowsApps directory first on `PATH`.
- `tests/test_repository_contract.py`: add `node_modules` to the excluded
  directories of the bilingual Markdown test. Third-party package Markdown
  is not maintained project documentation.
- Both problem reports: `Status: Resolved (Work 321)`.
- `auto-loop-workbench/progress.md` (+ `.th.md`): Bugs entries, Work 321 log,
  remove the interim "move `ui/node_modules` aside" procedure.

## Validation

1. `python -m unittest tests.test_workbench_loop_failover` passes, including
   the new test, with Git Bash and WindowsApps both installed.
2. With `ui/node_modules` present:
   `python -m unittest tests.test_repository_contract` passes (it failed 177
   subtests before).
3. With `ui/node_modules` present:
   `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   exits 0.

## Non-goals

- No change to the runner, verify gates or any other test.
- No change to the bilingual rule for project documents.
