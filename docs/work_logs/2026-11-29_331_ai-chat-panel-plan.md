# Work 331 Plan: AI chat panel in the AI Tune workspace (plan row 317c)

Thai companion: `2026-11-29_331_ai-chat-panel-plan.th.md`

Status: Completed

Note: this plan was first written through a Bash heredoc before any code
change, but that write did not persist. It was re-created with the same
content after implementation; see the result file.

## Objective

Let users chat with any configured AI provider from the AI Tune workspace and
see every tool call the AI makes, with runs started by the AI linked into the
run history, so the Work 327 e2e contract (`acceptance/e2e/ai-chat.spec.ts`)
can pass.

## Scope

- `ui/src/api/types.ts`, `ui/src/api/client.ts`: `ProviderInfo`,
  `ChatMessage`, `ChatToolCall`, `ChatResponse`; `listProviders()` and
  `chat(body, signal)`.
- New `ui/src/tune/ChatPanel.tsx`: provider picker
  (`assistant-provider-select`, unconfigured providers disabled with the key
  variable to set), model field, input (`assistant-chat-input`), send
  (`assistant-chat-send`), Stop (`assistant-chat-stop`, aborts the fetch),
  one `assistant-chat-reply` and one `assistant-chat-provider` per answer,
  one collapsible `tool-call-card` per tool call with arguments and result
  or error, Level-0 claim on every answer, run-budget field (`max_runs`)
  with a confirm prompt when it exceeds 20.
- `ui/src/run/useRunManager.ts`: `addExternalRun(record)` so runs from the
  AI appear as `run-item` entries in `run-history`.
- `ui/src/shell/Shell.tsx`, `ui/src/App.tsx`: wire the panel into AI Tune.
- New Vitest file `ui/src/tune/ChatPanel.test.tsx`.

## Validation

- `npm --prefix ui run build`, `npm --prefix ui run test`
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1, 2 must pass)
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (full; record gates)

## Success criteria

- Build and all Vitest tests pass; Gates 1 and 2 pass.
- Gate 3 still fails only on the 2 hand-in tests (row 319).

## Risks

- The e2e test counts `run-item`s: an AI-started run must be added exactly
  once (deduplicate by `run_id`).
- Chat requests can take long (fake waits for a full run): no client timeout
  except the user's Stop.

## Non-goals

- No backend change, no streaming, no chat persistence, no Playwright
  install or e2e fixes (row 318), no hand-in docs (row 319).
