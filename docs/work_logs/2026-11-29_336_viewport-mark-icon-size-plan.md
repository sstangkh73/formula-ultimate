# Work 336 Plan: keep the viewport corner icon small

Status: Completed

Problem report: `docs/problem_reports/2026-11-29_336_viewport-mark-icon-covers-view.md`

## Objective

Fix the bug where the 22 px corner `Box` icon is stretched over the whole
viewport, and add a test that would have caught it.

## Scope

- `ui/src/shell/shell.css`: limit the full-size rule to the main drawing
  (`.fu-viewport > svg:not(.fu-viewport-mark)`) and give `.fu-viewport-mark`
  an explicit 22 px size and `pointer-events: none`.
- New protected acceptance spec
  `auto-loop-workbench/acceptance/e2e/viewport-layout.spec.ts` (edited in the
  owner session while the loop is stopped): in every workspace, the corner
  mark is at most 32 px, and the main viewport drawing fills most of the
  viewport.
- Problem report 336 (EN/TH) set to Resolved; this plan and its result
  (EN/TH).

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test`.
- Gate 5 Playwright run, first against the old CSS to see the new test fail,
  then with the fix to see all specs pass.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (all gates).
- `git diff --cached --check`.

## Success criteria

The new spec fails before the fix and passes after it; all gates pass.

## Risks

Other workspaces may pass their own viewport `content`; the test covers each
workspace so a second overlap would also show.

## Non-goals

No other visual redesign, no change to the server, physics or simulation
models.
