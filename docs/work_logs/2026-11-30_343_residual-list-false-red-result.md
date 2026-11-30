# Work 343 result: list residuals are shown as non-finite

Status: Completed

Thai companion: `2026-11-30_343_residual-list-false-red-result.th.md`

Files: `ui/src/results/residuals.ts`, `ResidualsPanel.tsx`,
`residuals.test.ts`, `ui/src/api/types.ts` (list type; not named in the plan),
and problem report 343.

Decision: a list row is judged by its worst element, and a non-finite element
is never hidden.

## Validation

- `npx vitest run src/results/residuals.test.ts` before the fix: 1 failed, 2 passed
  (`value: NaN`, `state: non_finite`).
- `npx vitest run src/results` after the fix: 18 passed.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`: exit 0, 1369 repository
  tests OK (11 skipped), 45 API tests OK, 131 UI tests and 9 e2e tests passed.
- `git diff --cached --check`: exit 0.

Limitations: no end-to-end test reads this row. Follow-up: none required.
