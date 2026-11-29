# Work 329 plan: assistant provider layer (plan row 317a)

Thai companion: `2026-11-29_329_assistant-provider-layer-plan.th.md`

Status: Completed

## Objective

One `AssistantProvider` interface with five providers (`fake`, `anthropic`,
`openai`, `gemini`, `openai_compatible`), environment-only configuration,
provider selection as in `auto-loop-workbench/GOAL.md` ("Assistant providers
and tools"), and `GET /api/assistant/providers`.

## Scope and planned files

- New `src/formula_ultimate/workbench/providers.py`: provider table
  (`key_env`, default model), `list_providers`, `resolve_provider_name`
  (request, then `FU_ASSISTANT_PROVIDER`, then first configured of
  `anthropic`, `openai`, `gemini`, `openai_compatible`), `build_provider`,
  neutral message and tool-call types, and native tool-call translation for
  Anthropic tool use, OpenAI function calling (also used for compatible
  endpoints through `FU_ASSISTANT_BASE_URL`) and Gemini function declarations
  over `httpx` REST. Vendor errors become `AssistantProviderError` with key
  values scrubbed.
- `src/formula_ultimate/workbench/assistant.py`: `select_provider` and
  `explain_run` use the new resolution, so explain works with every vendor;
  every "unavailable" message names all key variables.
- `src/formula_ultimate/workbench/app.py`: `GET /api/assistant/providers`.
- `pyproject.toml`: `openai>=2.32` in the `workbench` extra.
- New `tests/test_workbench_providers.py` (mocked clients and
  `httpx.MockTransport`, no network, no real keys; skips without FastAPI).

## Validation

- `python -m unittest tests.test_workbench_providers tests.test_workbench_assistant -v`
- `python -m unittest auto-loop-workbench.acceptance...` is run by Gate 3:
  `test_providers_are_listed_without_keys` must pass.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`,
  then the full verify (API touched).

## Success criteria

New tests pass; existing assistant tests unchanged and passing; Gates 1 and 2
pass; the acceptance providers test passes.

## Risks

Gate 3 still fails the chat, tools and hand-in tests (rows 317b, 319). Vendor
SDK request shapes are checked against mocks only, not real APIs.

## Non-goals

No chat endpoint, tool registry or agent loop (row 317b), no UI (row 317c), no
real vendor call.
