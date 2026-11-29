# Assistant providers and API keys

Thai companion: `ASSISTANT_PROVIDERS.th.md`

The workbench assistant can use Anthropic, OpenAI, Google Gemini, the offline
`fake` provider, and any number of other providers that are reached through a
base URL (Work 334). You can set everything inside the app; no file editing is
needed.

## Set a key in the app

1. Open the **AI Tune** workspace and find **AI chat**.
2. Open **Providers & API keys**.
3. For Anthropic, OpenAI or Gemini: paste the key and press **Save key**.
4. For another provider: pick one under **Start from** (DeepSeek, Groq,
   OpenRouter, Mistral, xAI, Together AI, Ollama, LM Studio) or type your own,
   then fill **Base URL**, **API key** (empty for a local server that needs
   none), **Model** and **API format**, and press **Add provider**.
5. The provider appears in the **Provider** picker and is selected.

The model name comes from your provider's documentation; the app does not ship
model lists.

**API format:**

- `OpenAI chat completions`: the provider offers an OpenAI-compatible
  `/chat/completions` endpoint (most providers, Ollama, LM Studio, vLLM).
- `Anthropic Messages`: the provider offers an Anthropic-compatible
  `/v1/messages` endpoint.

## Where the settings are saved

Settings typed in the app are written to `<DataDir>/.env`
(`artifacts/workbench/.env` with the start script defaults). The server reads
the file again at the next start, so you enter a key only once.

- The file holds keys in **plain text**. `artifacts/` is gitignored; do not copy
  or share the file.
- A saved key is never returned by the API or shown in the app; the app only
  shows `key saved in the app`, `key from the environment` or `no key`.
- Values saved in the app take precedence over environment variables with the
  same name. **Remove key** deletes the app-saved key, after which an
  environment variable (if any) is used again.
- `create_app(data_dir, env_file=...)` can place the file elsewhere.

## Rules the server enforces

- Provider name: 1-32 characters, lowercase letter first, then lowercase
  letters, digits or `_`; not a built-in name.
- Base URL: `https://`, or `http://` only for `localhost`, `127.0.0.1`, `::1`
  or `*.localhost`; no user name or password in the URL.
- Changing a provider's base URL clears its saved key unless you enter the key
  again, so a saved key is never sent to a new host by mistake.
- Settings requests must be `application/json` (HTTP 415 otherwise); invalid
  values give HTTP 422 with the reason.

## Environment variables (optional)

The same providers can be defined without the app:

| Variable | Meaning |
|---|---|
| `FU_CUSTOM_PROVIDERS` | comma-separated provider ids, for example `deepseek,ollama` |
| `FU_CUSTOM_<ID>_BASE_URL` | base URL (required) |
| `FU_CUSTOM_<ID>_MODEL` | model name (required) |
| `FU_CUSTOM_<ID>_API_KEY` | key (optional) |
| `FU_CUSTOM_<ID>_FORMAT` | `openai` (default) or `anthropic` |
| `FU_CUSTOM_<ID>_LABEL` | display name (default: the id) |

`<ID>` is the id in upper case. The single `openai_compatible` slot
(`FU_ASSISTANT_BASE_URL`, `FU_ASSISTANT_API_KEY`) still works.

Without an explicit provider, chat uses the first configured one in the order
`anthropic`, `openai`, `gemini`, `openai_compatible`, then custom providers in
list order. **Explain run** still picks only `anthropic` automatically; other
providers must be selected explicitly. For a custom provider the model is the
request model, else its own `MODEL`, else `FU_ASSISTANT_MODEL`.

## HTTP API

| Method and path | Body | Result |
|---|---|---|
| `GET /api/assistant/providers` | - | provider rows (no key values) |
| `PUT /api/assistant/providers/{anthropic,openai,gemini}` | `{"api_key": "..."}` | saves the key; returns rows |
| `PUT /api/assistant/providers/{id}` | `{"base_url", "model", "api_key"?, "format"?, "label"?}` | creates or updates a custom provider |
| `DELETE /api/assistant/providers/{id}` | - | removes the custom provider or the app-saved built-in key; 404 if none |

## Limitations

- The server has no login. It binds to `127.0.0.1`; a page on another site
  cannot send these JSON `PUT`/`DELETE` requests without a CORS preflight, which
  the app does not allow. A DNS-rebinding page could still change settings, but
  cannot move a saved key to a new host.
- No operating-system keychain is used.
- Assistant answers stay Level-0 reduced-order guidance, whichever provider
  answers; they are not physical validation.
