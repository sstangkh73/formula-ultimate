# Work 326 Result: Bilingual Test Skips Playwright Output

Status: Completed

Thai companion: `2026-11-29_326_bilingual-test-skips-playwright-output-result.th.md`

Plan: `2026-11-29_326_bilingual-test-skips-playwright-output-plan.md`

## Files changed

- `tests/test_repository_contract.py`: `playwright-report` and `test-results`
  in `excluded_parts`.
- `auto-loop-workbench/progress.md`, `progress.th.md`.
- this plan and result pair, in English and Thai.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_repository_contract` with `ui/test-results/probe-326/error-context.md` present | 0 | `OK` |
| `git check-ignore -q ui/test-results` | 0 | ignored |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests in 719.872s`, `OK (skipped=11)` |

## Limitations

None known. The loop no longer needs to move `ui/test-results` aside.
