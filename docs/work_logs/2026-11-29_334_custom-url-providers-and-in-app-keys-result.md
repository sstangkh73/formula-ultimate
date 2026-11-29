# Work 334 Result: custom URL providers and in-app API keys

Thai companion: `2026-11-29_334_custom-url-providers-and-in-app-keys-result.th.md`

Plan: `2026-11-29_334_custom-url-providers-and-in-app-keys-plan.md`

Status: Completed

## Files changed

- New `src/formula_ultimate/workbench/settings.py`: `.env` parser/atomic
  writer, `AssistantSettings`, `save_provider`, `delete_provider`, base URL
  and field validation.
- `src/formula_ultimate/workbench/providers.py`: `CustomProvider`,
  `custom_providers`, `FU_CUSTOM_*` variables, custom rows in
  `list_providers` (with `key_source`, `key_saved`, `editable`), resolution and
  auto order including custom ids, `_build_custom` for `openai` and
  `anthropic` formats; `AnthropicProvider` takes a `name`.
- `src/formula_ultimate/workbench/assistant.py`: the default Anthropic client
  gets the key from the effective environment (app-saved keys work for
  explain).
- `src/formula_ultimate/workbench/app.py`: `env_file` option (default
  `<data_dir>/.env`), `PUT`/`DELETE /api/assistant/providers/{name}`, chat and
  explain use the effective environment; unused `os` import removed.
- UI: `ui/src/api/types.ts`, `ui/src/api/client.ts`, `ui/src/App.tsx`,
  `ui/src/shell/Shell.tsx`, `ui/src/shell/shell.css`, `ui/src/tune/useChat.ts`,
  `ui/src/tune/ChatPanel.tsx`, new `ui/src/tune/ProviderSettings.tsx`.
- Tests: new `tests/test_workbench_custom_providers.py` (15 tests), new
  `ui/src/tune/ProviderSettings.test.tsx` (5 tests).
- Docs: new `docs/workbench/ASSISTANT_PROVIDERS.md` / `.th.md`.

## Decisions

- User chose several named providers and in-app key entry saved to a `.env`
  file by the program.
- App-saved values override process environment values of the same name.
- Changing a custom base URL requires sending `api_key` again (the UI sends an
  empty key and tells the user), so a saved key never goes to a new host.
- `http://` only for local hosts; userinfo in URLs rejected; `PUT` requires
  `application/json` (415 otherwise).
- Presets ship base URLs only, not model names.
- `USER_GUIDE.*` was not edited because Work 333 has uncommitted edits there.

## Validation (all exit 0)

1. `PYTHONPATH=src python -m unittest tests.test_workbench_custom_providers` → `Ran 15 tests ... OK`
2. `PYTHONPATH=src python -m unittest discover -s tests -p "test_workbench*.py"` → `Ran 167 tests in 87.444s OK`
3. `npm --prefix ui test` → `Test Files 34 passed (34)`, `Tests 121 passed (121)`
4. `npm --prefix ui run build` → `tsc --noEmit` and `vite build` succeeded
   (first attempt failed on two untyped `vi.fn` mocks in the new test; fixed
   and re-run). Existing chunk-size warning only.
5. Live check: server on `127.0.0.1:8799` with a scratch data dir; in the
   browser the Ollama preset plus model `llama3.2` was added, appeared as
   `Ollama (this computer) (custom)` and was selected; the `.env` file contained
   the `FU_CUSTOM_OLLAMA_*` lines. No real provider call was made.
6. `git diff --cached --check` → no output.

## Limitations

- Keys are plain text in `<DataDir>/.env`; no OS keychain.
- No authentication on the local server; DNS rebinding could change settings
  (but not redirect a saved key).
- No real third-party provider was called; the SDK clients were checked for
  base URL and key wiring only.

## Follow-up

- Link `ASSISTANT_PROVIDERS.md` from `USER_GUIDE.md` section 6 and update its
  "Keys are never written to files" sentence after Work 333 is committed.
