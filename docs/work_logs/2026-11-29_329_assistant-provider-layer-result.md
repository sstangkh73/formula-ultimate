# Work 329 result: assistant provider layer (plan row 317a)

Thai companion: `2026-11-29_329_assistant-provider-layer-result.th.md`

Plan: `2026-11-29_329_assistant-provider-layer-plan.md`. Status: Completed.

## Files changed

- New `src/formula_ultimate/workbench/providers.py`: `ProviderInfo` table
  (`fake`, `anthropic`, `openai`, `gemini`, `openai_compatible`; `key_env`,
  default model), `is_configured`, `list_providers`, `resolve_provider_name`
  (request, `FU_ASSISTANT_PROVIDER`, then the auto order), `ToolSpec`,
  `ToolCall`, `ProviderReply`, the `AssistantProvider` ABC, `FakeProvider`,
  `AnthropicProvider` (tool use), `OpenAIProvider` (function calling; also
  `openai_compatible` through `FU_ASSISTANT_BASE_URL`), `GeminiProvider`
  (REST through `httpx`, key in the `x-goog-api-key` header, schema
  sanitised), `build_provider`. Vendor errors become `AssistantProviderError`
  with key values replaced by `***`. The error classes moved here and are
  re-exported from `assistant.py`.
- `src/formula_ultimate/workbench/assistant.py`: `explain_run` works with
  every provider (`provider`, `model`, `client_factories`, `http_client`
  arguments); shared `_explain_prompt` and `_parse_explain_reply`.
- `src/formula_ultimate/workbench/app.py`: `GET /api/assistant/providers`.
- `pyproject.toml`: `openai>=2.32` in the `workbench` extra.
- New `tests/test_workbench_providers.py` (9 tests, mocked clients and
  `httpx.MockTransport`, no network, no real keys).

## Decisions

- **Explain keeps its documented default.** The explain contract in
  `GOAL.md` says `anthropic` is the default when `ANTHROPIC_API_KEY` is set
  and no provider → 503. This machine has `OPENAI_API_KEY` set; with the full
  auto order the existing `tests/test_workbench_assistant.py` HTTP test sent
  a real request to OpenAI and got 502. So `explain_run` and
  `select_provider` resolve with `EXPLAIN_AUTO_ORDER = ("anthropic",)`; other
  vendors serve explain only when named (`FU_ASSISTANT_PROVIDER` or the
  argument). `resolve_provider_name` gained an `auto_order` argument; the
  chat endpoint (row 317b) will use the full order
  `anthropic, openai, gemini, openai_compatible`. Regression test
  `test_explain_auto_selects_only_anthropic`.
- Default models: `claude-sonnet-5-5`, `gpt-5`, `gemini-2.5-flash`;
  `openai_compatible` has none and needs `FU_ASSISTANT_MODEL`. Not checked
  against live vendor catalogues (no network).
- `FakeProvider.complete` returns fixed text with no tool calls; scripted
  tool use comes with the tool registry (row 317b).

## Validation

- `python -m unittest tests.test_workbench_providers tests.test_workbench_assistant`
  → exit 0, `Ran 17 tests`, `OK`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` →
  exit 0: Gate 1 PASS, Gate 2 `Ran 1283 tests`, `OK (skipped=11)`,
  `REGRESSION GATES PASSED (1-2)`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` → Gate 1 PASS,
  Gate 2 PASS, Gate 3 FAIL `Ran 23 tests`, `FAILED (failures=8)` (was 9):
  `test_providers_are_listed_without_keys` now passes; the 6 chat/tools
  tests wait for row 317b and the 2 hand-in tests for row 319. Gates 4 and 5
  not run (verify stops at Gate 3; no UI change). Output in
  `artifacts/verify329.txt`.

## Done by

Codex wrote `providers.py`, the `assistant.py`/`app.py`/`pyproject.toml`
changes and the tests (`artifacts/codex329_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-151421.log`; test expansion
`artifacts/codex329b_task.md`, log `.loop/codex/20261129-152022.log`).
Claude wrote the spec, reviewed with `git diff`, restored the error
wrapping for default anthropic client creation in `explain_run`, factored
`_explain_prompt`, added `EXPLAIN_AUTO_ORDER` with its regression test, and
deleted stray Work 330 work logs Codex created. Codex's sandbox could not
run Python with temp directories (`WinError 5`, `CreateProcessAsUserW
failed: 5`); Claude ran all tests outside it.

## Limitations

- Request and response shapes are checked against mocks only, not real
  vendor APIs; no live call was made.
- No chat endpoint, tool registry or UI picker yet.

## Follow-up

- Work 330: plan row 317b (tool registry, `GET /api/assistant/tools`,
  `POST /api/assistant/chat`, scripted fake tool use).
