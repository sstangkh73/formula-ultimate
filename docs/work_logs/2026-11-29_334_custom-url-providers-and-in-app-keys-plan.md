# Work 334 Plan: custom URL providers and in-app API keys

Thai companion: `2026-11-29_334_custom-url-providers-and-in-app-keys-plan.th.md`

Status: Completed

## Objective

Let the workbench assistant use providers other than Anthropic, OpenAI and
Gemini that need a base URL (for example DeepSeek, Groq, OpenRouter, Mistral,
xAI, Together, Kimi, or a local Ollama / LM Studio / vLLM server), and let the
user type keys and provider settings in the app instead of editing files or
environment variables. Settings typed in the app are saved to a `.env` file so
they are still there the next time the program starts.

User decisions (2026-11-29): several named providers at once; the user types
keys in the app and the program writes the `.env` file itself.

## Scope

- New `src/formula_ultimate/workbench/settings.py`: a small `.env` reader and
  atomic writer (no new dependency) and `AssistantSettings`, which holds the
  saved values and gives the effective environment: process environment with
  app-saved values on top.
- `providers.py`: named custom providers read from the environment:
  `FU_CUSTOM_PROVIDERS=id1,id2` and per id `FU_CUSTOM_<ID>_LABEL`,
  `_BASE_URL`, `_API_KEY`, `_MODEL`, `_FORMAT` (`openai` chat-completions or
  `anthropic` Messages API). They appear in `list_providers`, can be selected
  by name, join auto-selection after the built-ins, and build an
  `OpenAIProvider` or `AnthropicProvider` with that base URL. The legacy
  `openai_compatible` slot keeps working unchanged.
- `app.py`: the `.env` file is `<data_dir>/.env` by default
  (`create_app(env_file=...)` overrides); providers, chat and explain use the
  effective environment; new routes
  `PUT /api/assistant/providers/{name}` (save a built-in key, or create/update
  a custom provider) and `DELETE /api/assistant/providers/{name}` (remove a
  custom provider or the app-saved built-in key). Responses never contain a
  key; they show `key_saved` and `key_source`.
- Validation: id `^[a-z][a-z0-9_]{0,31}$` and not a built-in name; base URL
  must be `https://`, or `http://` only for `localhost`, `127.0.0.1`, `::1`;
  no control characters; length limits. Changing a custom provider's base URL
  without sending a new key clears the saved key, so a saved key is never
  sent to a new host by mistake.
- UI (`ui/src/tune`): a "Providers & API keys" section in the AI chat panel:
  paste a key for Anthropic / OpenAI / Gemini, add / edit / remove a custom
  provider (name, base URL, key, model, format); key inputs are password
  fields and keys are never shown back. The provider list reloads after a
  save.
- Tests: `tests/test_workbench_custom_providers.py` (env file round trip,
  quoting, custom provider listing/resolution/build with fake clients, base URL
  rules, key never in responses, URL change clears key, persistence across a
  new `create_app`), UI test `ui/src/tune/ProviderSettings.test.tsx`.
- Docs: new bilingual `docs/workbench/ASSISTANT_PROVIDERS.md` /
  `.th.md`. `USER_GUIDE.md` is not edited here because Work 333 has
  uncommitted edits in it; linking it is a follow-up.

## Validation

1. `python -m unittest tests.test_workbench_custom_providers tests.test_workbench_providers tests.test_workbench_chat -v`
2. `python -m unittest discover -s tests -p "test_workbench*.py"`
3. `npm --prefix ui test`
4. `npm --prefix ui run build` (includes `tsc --noEmit`)
5. `git diff --cached --check`

## Success criteria

All commands above exit 0; a custom provider saved through the API is listed
and usable after a new app is created on the same data dir; no response or
log contains a key value.

## Risks

- The `.env` file holds keys as plain text on disk. It lives under the data
  dir (`artifacts/workbench/` by default, gitignored). Documented.
- The server has no authentication; it binds to 127.0.0.1. Cross-site pages
  cannot send `PUT`/`DELETE` with JSON without a CORS preflight, which the app
  does not allow. A DNS-rebinding page could still change settings; the
  URL-change rule keeps it from redirecting a saved key. Documented as a
  limitation.
- App-saved values override the process environment; documented.

## Non-goals

No change to physics, runs, tools or chat limits; no OS keychain; no change
to `scripts/run_workbench.ps1` or `USER_GUIDE.*` (Work 333 owns those edits).
