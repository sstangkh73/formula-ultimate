# Work 327 Plan: Acceptance Contract for Phase 5b and Hand-in

Status: Completed

Thai companion: `2026-11-29_327_phase5b-and-handin-acceptance-plan.th.md`

## Objective

The loop reached "goal met" (all five gates passed, iteration 3, 13:23)
before plan Phase 5b (any-vendor assistant with every internal tool, Work
322) and row 319 (hand-in), because neither had acceptance tests. Add them
to the protected contract so the loop builds them and cannot stop early.

## Scope

- New `auto-loop-workbench/acceptance/test_workbench_ai_tools.py`:
  `GET /api/assistant/providers`, `GET /api/assistant/tools` with full route
  coverage, `POST /api/assistant/chat` with the `fake` provider running a real
  study through tools, limits, errors, and no key leak.
- New `auto-loop-workbench/acceptance/test_workbench_handin.py`:
  `scripts/run_workbench.ps1` and `docs/workbench/USER_GUIDE.md` (+ `.th.md`).
- New `auto-loop-workbench/acceptance/e2e/ai-chat.spec.ts`: AI chat in the AI
  Tune workspace with tool-call cards and the started run in run history.
- `auto-loop-workbench/acceptance/test_workbench_api.py`: the existing
  assistant test clears every vendor key before its 503 check, so a machine
  with `OPENAI_API_KEY` set cannot make it pass or fail by accident.
- `auto-loop-workbench/GOAL.md` (+ `.th.md`): contract text for the above.
- `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`): link the rows to the tests.
- `auto-loop-workbench/progress.md` (+ `.th.md`).

## Validation

1. `python -m unittest discover -s auto-loop-workbench/acceptance`: the 14
   existing tests pass; the 9 new tests fail only because the endpoints
   return 404 and the hand-in files are missing.
2. `npx playwright test --config e2e-acceptance/playwright.config.ts --list`
   lists 6 tests in 2 files.
3. Gates 1 and 2 pass.

## Risks

- A contract written before the code may be wrong. It tests only public
  behaviour (HTTP and test ids), and the `fake` provider behaviour is stated
  in GOAL so the loop does not guess.

## Non-goals

No implementation. The loop builds rows 317a, 317b, 317c and 319.
