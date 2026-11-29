# Work 322 Plan: Plan Amendment for Any AI Provider and Full Tool Access

Status: Completed

Thai companion: `2026-11-29_322_any-provider-tool-using-ai-plan-amendment-plan.th.md`

## Objective

Owner request (2026-11-29): the assistant must work with the API of any
vendor, and the AI must be able to use every internal tool. Add this to the
workbench plan so the loop builds it, before the end-to-end phase.

## Scope

- `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`): new Phase 5b with rows
  317a (provider layer), 317b (tool registry and bounded agent loop) and 317c
  (AI chat panel), plus the rules for keys and tests.
- `auto-loop-workbench/progress.md` (+ `.th.md`): Work 322 log and the order
  of the next rows.

## Validation

- Bilingual check: both plan files contain Phase 5b with the same rows,
  environment variables, limits and rules
  (`python -m unittest tests.test_repository_contract`).
- No code changes, so no other gate is affected.

## Non-goals

- No code. The loop implements rows 317a to 317c.
- No change to the protected acceptance contract. The existing assistant
  tests (`fake` provider, 503 naming `ANTHROPIC_API_KEY`) must keep passing.
