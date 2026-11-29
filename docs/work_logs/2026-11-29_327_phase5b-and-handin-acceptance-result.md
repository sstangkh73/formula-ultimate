# Work 327 Result: Acceptance Contract for Phase 5b and Hand-in

Status: Completed

Thai companion: `2026-11-29_327_phase5b-and-handin-acceptance-result.th.md`

Plan: `2026-11-29_327_phase5b-and-handin-acceptance-plan.md`

## Files changed

- `auto-loop-workbench/acceptance/test_workbench_ai_tools.py` (new, 7 tests)
- `auto-loop-workbench/acceptance/test_workbench_handin.py` (new, 2 tests)
- `auto-loop-workbench/acceptance/e2e/ai-chat.spec.ts` (new, 1 test)
- `auto-loop-workbench/acceptance/test_workbench_api.py`: `test_assistant`
  clears all vendor keys.
- `auto-loop-workbench/GOAL.md`, `GOAL.th.md`
- `docs/plans/workbench_ui_v1/PLAN.md`, `PLAN.th.md`
- `auto-loop-workbench/progress.md`, `progress.th.md`
- this plan and result pair, in English and Thai

## Decisions

- **Why now:** the runner treats verify exit 0 as done. With all five gates
  green at 13:23, the loop stopped although Phase 5b and the hand-in were
  not built. A plan row without an acceptance test is not enforced.
- **Route coverage** is checked against the live app's routes, so a new API
  route without a tool fails Gate 3.
- **The `fake` provider must use real tools.** The test checks that exactly
  one new run exists, that its id appears in the reply, and that the reply
  contains its primary metric value. A hard-coded answer cannot pass.
- **Key safety:** a sentinel key is set for `openai` and `gemini`, and no
  response may contain it.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 1 | `Ran 23 tests`, `FAILED (failures=9)`: 7 new AI tests get `404 Not Found`, 2 hand-in tests report the missing `scripts/run_workbench.ps1` and `docs/workbench/USER_GUIDE.md`; the 14 existing tests pass |
| `npx playwright test --config e2e-acceptance/playwright.config.ts --list` (in `ui/`, copied as verify does) | 0 | `Total: 6 tests in 2 files` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests in 719.872s`, `OK (skipped=11)` |

## Limitations

- The e2e chat test has not run against a real UI yet; if its contract is
  wrong, it is a bug in this work item.
- Gate 3 and Gate 5 fail until the loop builds rows 317a to 317c and 319.
  That is intended.

## Follow-up

Restart the loop. It builds rows 317a, 317b, 317c and 319 from Work 328 onward.
