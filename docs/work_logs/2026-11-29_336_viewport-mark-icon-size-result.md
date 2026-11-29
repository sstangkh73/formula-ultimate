# Work 336 Result: keep the viewport corner icon small

Plan: `2026-11-29_336_viewport-mark-icon-size-plan.md`

Problem report: `docs/problem_reports/2026-11-29_336_viewport-mark-icon-covers-view.md`

Status: Completed

Done in the owner session; Claude wrote the fix. The loop was not running.

## Files changed

- `ui/src/shell/shell.css`: `.fu-viewport > svg` became
  `.fu-viewport > svg:not(.fu-viewport-mark)`; `.fu-viewport-mark` gained
  `width: 22px; height: 22px; pointer-events: none`.
- `auto-loop-workbench/acceptance/e2e/viewport-layout.spec.ts` (new,
  protected acceptance spec): in Setup, Circuit, Simulate, Results and AI Tune
  the corner mark is at most 32 x 32 px and no lucide icon inside the viewport
  covers more than a quarter of it.
- Problem report 336 (EN/TH), now Resolved.
- This plan and result (EN/TH).

## Validation

- New spec against the old CSS (UI built with `npm --prefix ui run build`):
  failed as expected, `mark width` received `770`, limit 32.
- With the fix: `npx playwright test --config e2e-acceptance/<copy with port 8790>`
  -> `7 passed (54.8s)` (all Gate 5 specs: ai-chat, viewport-layout and the 5
  workbench specs). Port 8790 was used because the user's own workbench app
  was running on 8765; the copy only changed the port and was deleted after.
- `npm --prefix ui run test` -> exit 0.
- `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3)
  -> `Ran 23 tests`, `OK`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1-2) -> exit 0 (regression gates passed).

## Limitations

- The full `verify.ps1` was not run as one command, because its Gate 5 uses
  port 8765, which the user's running app holds. Gates 3, 4 (build + unit
  tests) and 5 were run separately as listed.
- The fix was not checked in the user's open window; reopening the app (or
  reloading the window) is needed to load the new build.

## Follow-up

None.
