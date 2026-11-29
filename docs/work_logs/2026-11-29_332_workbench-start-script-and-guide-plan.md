# Work 332 Plan: one-command start script and workbench user guide

Thai companion: `2026-11-29_332_workbench-start-script-and-guide-plan.th.md`

Status: Completed

## Objective

Deliver the first half of plan row 319 (hand-in): `scripts/run_workbench.ps1`,
which builds the UI with npm and starts `formula_ultimate.workbench` on
`127.0.0.1` in one command, and the bilingual user guide
`docs/workbench/USER_GUIDE.md` / `USER_GUIDE.th.md`.

## Why row 319 before row 318

Row 318 (Playwright e2e on Edge) needs Gate 5. `verify.ps1` stops at Gate 3
while the two hand-in acceptance tests fail, and in this session running a
separate Gate 5 script (`pwsh -File artifacts/e2e-run/gate5.ps1`) needs a
human approval that never comes in an unattended loop. Doing the hand-in
files first lets `verify.ps1` reach Gates 4 and 5, so row 318 can run in the
next iteration. This is the fallback recorded by Work 331.

## Scope

- `scripts/run_workbench.ps1` (Codex writes it): parameters `-Port`
  (default 8765), `-DataDir` (default `artifacts/workbench`), `-SkipInstall`,
  `-SkipBuild`; runs `npm --prefix ui ci` when `ui/node_modules` is missing,
  `npm --prefix ui run build`, then
  `python -m formula_ultimate.workbench --host 127.0.0.1 --port P --data-dir D --static-dir ui/dist`
  with `PYTHONPATH` including `src`; fail-fast on every non-zero exit; never
  binds to anything other than `127.0.0.1`; never reads or prints a key.
- New test `tests/test_workbench_start_script.py`: static checks (host,
  build command, fail-fast checks, no `0.0.0.0`, no key values) and a
  PowerShell parse check when `pwsh` exists.
- `docs/workbench/USER_GUIDE.md` and `USER_GUIDE.th.md` (Claude writes them):
  start script, each workspace (Setup, Circuit, Simulate, Results, AI Tune),
  bottom panel, shortcuts, Level-0 meaning, assistant providers and every
  environment variable, troubleshooting.

## Validation

1. `python -m unittest tests.test_workbench_start_script -v`
2. `python -m unittest auto-loop-workbench.acceptance.test_workbench_handin` via
   full `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (record gates).
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).

## Success criteria

Both hand-in acceptance tests pass, Gates 1 and 2 pass, and verify reaches
Gate 4 or later.

## Risks

- The guide could describe UI behaviour that does not exist: write it from
  the source (`ui/src/shell/workspaces.ts`, panels) only.
- The start script cannot be run end to end here without approval; it is
  checked statically and by the PowerShell parser.

## Non-goals

Demo setups and screenshots (rest of row 319, next item after row 318); no
UI, API or physics change.
