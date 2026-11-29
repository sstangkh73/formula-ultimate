# Work 326 Plan: Bilingual Test Skips Playwright Output

Status: Completed

Thai companion: `2026-11-29_326_bilingual-test-skips-playwright-output-plan.th.md`

## Objective

The loop found (Work 323) that a failed Gate 5 leaves
`ui/test-results/<test>/error-context.md`, and the protected bilingual
Markdown test then fails Gate 2 with "Missing Thai companion". The owner
asked to fix it now.

## Scope

- `tests/test_repository_contract.py`: add `test-results` and
  `playwright-report` to `excluded_parts` (gitignored generated output).
- `auto-loop-workbench/progress.md` (+ `.th.md`): decision resolved, Work 326 log.

## Validation

1. `python -m unittest tests.test_repository_contract` passes with a probe
   `ui/test-results/probe-326/error-context.md` present.
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` exits 0.

## Non-goals

No change to Playwright settings or to the bilingual rule for project documents.
