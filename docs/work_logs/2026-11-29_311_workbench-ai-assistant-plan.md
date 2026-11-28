# Work 311 Plan: AI Assistant

Thai companion: `2026-11-29_311_workbench-ai-assistant-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "308" (AI
assistant). Work numbers shifted: 301 and 307 were used by loop fixes, so
this row takes 311. It is the last Phase 1 item.

## Objective

Let a client ask an assistant to explain a finished run and suggest
parameter changes. Suggestions are checked against the study schema and are
labelled untested until someone runs them. The provider that answered is
always named.

## Scope

- `src/formula_ultimate/workbench/assistant.py` (new):
  - `AssistantUnavailableError` (→ 503, message names `ANTHROPIC_API_KEY`),
    `AssistantProviderError` (→ 502, the provider call or its reply failed),
    `RunNotFinishedError` (→ 409, run still `queued`/`running`).
  - `select_provider(environ)`: reads `FU_ASSISTANT_PROVIDER` per request.
    `fake` → fake; `anthropic` → Anthropic, needs `ANTHROPIC_API_KEY`;
    unset/empty → Anthropic when `ANTHROPIC_API_KEY` is set, else
    unavailable; any other value → unavailable naming the valid values.
  - Fake provider: deterministic, offline. Its text restates the run status,
    outcome, error and metrics with units from the actual run record, and
    says it is a rule-based offline stand-in, not a language model. Its
    suggestions follow one fixed rule (move up to two parameters 10 % of their
    range toward the middle of the range, inside bounds).
  - Anthropic provider: official `anthropic` SDK, model from
    `FU_ASSISTANT_MODEL` (default `claude-sonnet-5-5`), key only from the
    environment. Prompt holds the study schema and the run record; the reply
    must be a JSON object `{"text", "suggestions"}`. A client factory can be
    injected so tests never call the network.
  - Suggestion check: a suggestion whose parameter is unknown, whose value is
    not a finite number or lies outside the study bounds is not clamped; it
    moves to `rejected_suggestions` with the reason.
  - Response: `provider`, `model`, `run_id`, `study_id`, `text`,
    `suggestions` (`parameter`, `value`, `unit`, `rationale`),
    `rejected_suggestions`, `evidence_note` (untested until run), `claim_level`.
- `src/formula_ultimate/workbench/app.py`: `POST /api/assistant/explain`
  (unknown run 404, bad body 422, 409, 502, 503 as above).
- `tests/test_workbench_assistant.py` (new); HTTP cases skip without FastAPI.

## Who

Codex writes the module, the route and the tests from Claude's spec
(`artifacts/codex311_task.md`). Claude reviews with `git diff`, fixes,
writes the docs and commits.

## Experiment definition

Not a physics experiment. Independent variable: provider selection
(environment). Dependent: HTTP status and response fields. Controls: same
run record. Success: the contract rows in `GOAL.md` hold. Failure: a
suggestion outside bounds returned as valid, a missing provider name, a
network call in tests, or an API key read from anywhere but the environment.

## Validation

1. `python -m unittest tests.test_workbench_assistant -v`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass in the agent shell.
- Gate 3 passes (the whole API suite is green).

## Falsification checks

- An injected Anthropic reply with an out-of-bounds or unknown suggestion
  ends in `rejected_suggestions`, never in `suggestions`.
- A malformed Anthropic reply gives 502, not 500 and not an empty 200.
- Without provider and key → 503 naming `ANTHROPIC_API_KEY`.

## Risks

- The real Anthropic call is not exercised in CI (no key, no network); only
  the injected-client path is tested.
- The model id default may need changing when the model line moves; it is
  configurable through `FU_ASSISTANT_MODEL`.

## Non-goals

- No UI, no chat history, no automatic running of suggestions, no physics
  change.
