# Work 322 Result: Plan Amendment for Any AI Provider and Full Tool Access

Status: Completed

Thai companion: `2026-11-29_322_any-provider-tool-using-ai-plan-amendment-result.th.md`

Plan: `2026-11-29_322_any-provider-tool-using-ai-plan-amendment-plan.md`

## Files changed

- `docs/plans/workbench_ui_v1/PLAN.md`, `PLAN.th.md`: Phase 5b, rows 317a,
  317b, 317c.
- `auto-loop-workbench/progress.md`, `progress.th.md`: Work 322 log.
- this plan and result pair, in English and Thai.

## Decisions

- **Providers:** `fake`, `anthropic`, `openai`, `gemini` and
  `openai_compatible`. The compatible provider covers OpenRouter, Groq,
  Mistral, DeepSeek, xAI, Together and local servers (Ollama, LM Studio,
  vLLM) through `FU_ASSISTANT_BASE_URL`. Gemini uses REST through the
  installed `httpx`, so no new package is needed. The `openai` SDK (2.32.0)
  is already installed. Codex has no network, which this design respects.
- **Keys:** from the environment only. They are never stored, logged or
  returned. `GET /api/assistant/providers` shows only whether a provider is
  configured.
- **All tools:** every `/api/` capability becomes a tool generated from the
  same functions as the HTTP API. A route-coverage test keeps the tool list
  complete as the API grows.
- **Limits:** at most 12 tool calls and 50 started runs per chat request, and
  the UI asks the user before a request that starts more than 20 runs.
  Results keep the Level-0 claim label.
- **Order:** after row 317 (AI Tune workspace) and before row 318 (e2e), so
  the end-to-end phase covers the final AI panel.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -c "import openai, anthropic, httpx; ..."` | 0 | `2.32.0 1.8.0 0.28.1` |
| `python -m unittest tests.test_repository_contract` | 0 | `Ran 6 tests`, `OK` |

## Limitations

- This is a plan only. No provider or tool code exists yet.
- Real vendor calls are never tested automatically. Each provider is tested
  with mocked replies only, so the first real call with a key is a manual
  check.

## Follow-up

The loop does row 317, then 317a, 317b and 317c, from Work 323 onward.
