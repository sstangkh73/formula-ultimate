# Work 343 plan: list residuals are shown as non-finite

Status: Completed

Thai companion: `2026-11-30_343_residual-list-false-red-plan.th.md`

## Objective

Stop the Residuals tab from marking valid per-lap residual lists red.

## Scope and planned files

- `ui/src/results/residuals.ts`, `ui/src/results/ResidualsPanel.tsx`
- `ui/src/results/residuals.test.ts` (failing test first)
- Bilingual problem report 343 and work logs.

A list shows its element of largest absolute value and the list length. Any
non-finite element keeps the row `non_finite`; an empty list is
`not_applicable`. The tolerance is unchanged.

## Validation and success criteria

The new test fails before and passes after the fix;
`pwsh -NoProfile -File auto-loop-workbench/verify.ps1` exits 0;
`git diff --cached --check` exits 0.

## Risks and non-goals

The fix must not hide a bad element. No physics, API or tolerance change.
