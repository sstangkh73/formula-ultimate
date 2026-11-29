# Work 328 plan: stale `r` shortcut handler (bug 328)

Thai companion: `2026-11-29_328_stale-run-shortcut-plan.th.md`

Status: Completed

## Objective

Keyboard shortcuts always call the latest `onRun`, `onStop` and `onFit`.
Problem report: `docs/problem_reports/2026-11-29_328_stale-run-shortcut-handler.md`.

## Scope and planned files

- `ui/src/shell/useShortcuts.ts`: callbacks in a ref updated in
  `useLayoutEffect`; listener registered once.
- New `ui/src/shell/useShortcuts.test.tsx`: deterministic regression test
  (fails on the old hook) plus form-target and modifier checks.
- Problem report, this plan, result, progress files (English and Thai).

## Validation

- `npm --prefix ui run test -- src/shell/useShortcuts.test.tsx src/run/useRunManager.test.tsx`
- Prove the new test fails against the old hook (copy from `git show HEAD:`).
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`,
  then the full verify (UI touched).

## Success criteria

New test passes with the fix and fails on the old hook; Gates 1, 2 and 4 pass.

## Risks

Gate 3 is expected to fail on the Work 327 tests (rows 317a, 317b, 319 not
built); Gate 5 on the AI chat spec (row 317c).

## Non-goals

No API, physics or layout change. Rows 317a onward stay for later items.
