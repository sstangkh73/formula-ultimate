# Work 300 Result: Workbench UI Plan and Its Auto-Loop

Status: Completed

Thai companion: `2026-11-28_300_workbench-loop-setup-result.th.md`

Plan: `2026-11-28_300_workbench-loop-setup-plan.md`

## Files changed

- `docs/plans/workbench_ui_v1/PLAN.md`, `PLAN.th.md` (new)
- `auto-loop-workbench/GOAL.md`, `GOAL.th.md`, `PROMPT.md`, `PROMPT.th.md`,
  `README.md`, `README.th.md`, `progress.md`, `progress.th.md`,
  `run-loop.ps1`, `verify.ps1`, `tools/codex.sh`, `.gitignore` (new)
- `auto-loop-workbench/acceptance/test_workbench_api.py` (new, 14 tests)
- `auto-loop-workbench/acceptance/e2e/playwright.config.ts`,
  `workbench.spec.ts` (new, 5 tests)
- `.gitignore`: `node_modules/`, `ui/e2e-acceptance/`, `ui/test-results/`,
  `ui/playwright-report/`
- this plan and result pair, in English and Thai

## Decisions

- **Separate loop, separate branch.** `auto-loop-workbench/` and
  `loop/workbench-ui`. The research loop in `auto-loop/` is untouched and is
  added to the workbench loop's protected files.
- **Visual reference.** The parametric CAD layout pattern of Autodesk Fusion
  (shared with SolidWorks and Inventor). We copy the layout only, with no
  vendor assets. Public usage statistics are not reliable enough to rank the
  programs; Fusion was chosen for its familiarity among students and its
  Design/Simulation workspace model.
- **Defaults for open questions** (no answer from the owner): local web app
  rather than a desktop app, both AI features (optimizer and Claude
  assistant), first demo studies `full_race` and `corridor_lap`.
- **Contract tests public behaviour only** (HTTP API, `data-testid`), so the
  loop is free to choose its internal design.
- **Commit messages** are checked by the runner (`Test-CommitMessage`). A
  subject that names the loop or a counter, a subject of fewer than six words,
  or a body without `Summary:`, `Changes:` and `Validation:` stops the loop.
- **Bugs in committed work** come first. Each one gets a bilingual problem
  report, a separate fix work item with a regression test, a `Bug report:`
  line in the commit body, and an entry in the Bugs section of `progress.md`.
- **No network for Codex.** Claude installs packages with exact versions.
- **Work numbers from 300** to avoid collisions with the research loop.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -m py_compile auto-loop-workbench/acceptance/test_workbench_api.py` | 0 | OK |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 1 | expected: `ModuleNotFoundError: No module named 'formula_ultimate.workbench'` |
| PowerShell `Parser::ParseFile` on `run-loop.ps1`, `verify.ps1` | 0 | 0 parse errors each |
| `bash -n auto-loop-workbench/tools/codex.sh` | 0 | OK |
| `Test-CommitMessage` on `e06ece2`, `9517089` and a sample `Auto 1 (Work 301)` | n/a | all rejected; this item's commit message accepted |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1163 tests in 623.227s`, `OK (skipped=11)` |

`run-loop.ps1 -PreflightOnly` requires a clean tree, so it is run right after
this commit. Its result is reported in the handoff, and a failure gets a new
work item.

## Limitations

- No workbench code exists. Gates 3, 4 and 5 fail by design.
- The e2e spec has not run against a real UI yet. A contract mistake found
  later is a bug in Work 300 and follows the bug-report rule.
- The real-circuit catalogue has no centreline geometry; closed-loop laps run
  on synthetic corridors only.
- Every workbench result is Level-0.

## Follow-up

Work 301 onward, executed by the loop:
`pwsh -File auto-loop-workbench/run-loop.ps1 -MaxIterations 20 -MaxHours 8`.
