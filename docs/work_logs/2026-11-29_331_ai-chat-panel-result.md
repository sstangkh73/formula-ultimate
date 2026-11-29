# Work 331 Result: AI chat panel in the AI Tune workspace (plan row 317c)

Thai companion: `2026-11-29_331_ai-chat-panel-result.th.md`

Plan: `2026-11-29_331_ai-chat-panel-plan.md`

Status: Completed

## Files changed

- `ui/src/api/types.ts`: `ProviderInfo`, `ChatMessage`, `ChatToolCall`,
  `ChatRequest`, `ChatResponse`.
- `ui/src/api/client.ts`: `listProviders()` (`GET /api/assistant/providers`)
  and `chat(body, signal)` (`POST /api/assistant/chat`, abortable).
- `ui/src/App.tsx`: passes `listProviders` and `chat` through the client type.
- `ui/src/run/useRunManager.ts`: `addExternalRun(record)` appends a run
  started elsewhere (the AI) to the run history, deduplicated by `run_id`,
  without touching the user's active run state.
- New `ui/src/tune/useChat.ts`: chat lifecycle hook owned by `Shell`, so the
  transcript and a pending request survive workspace switches. Provider load
  (default: first configured non-`fake` provider), model, max runs (0..50,
  default 5, confirm above 20), send with full user/assistant history, Stop
  (aborts the fetch, adds a note that server runs keep running), errors,
  `runs_started` fetched with `getRun` and handed to the run history.
- New `ui/src/tune/ChatPanel.tsx`: presentational panel with
  `assistant-provider-select` (unconfigured providers disabled, label names
  the key variable), `assistant-model-input`, `assistant-max-runs`,
  `assistant-chat-input`, `assistant-chat-send`, `assistant-chat-stop`, one
  `assistant-chat-reply`, `assistant-chat-provider` and
  `assistant-chat-claim` per answer, one collapsible `tool-call-card` per
  tool call with arguments and result (truncated at 4000 characters) or
  `tool-call-error`.
- `ui/src/shell/Shell.tsx`: wires `useChat` and `ChatPanel` into AI Tune.
- `ui/src/shell/shell.css`: chat panel styles (scrolling transcript, wrapping
  `pre`, no horizontal overflow).
- New `ui/src/tune/ChatPanel.test.tsx`: 5 Vitest tests covering provider
  load and disabled options, request body and rendering of replies and tool
  cards (including an error card), run-history linking with dedup, Stop and
  confirm refusal, chat and provider-load errors, history in the second
  request.

## Decisions

- Chat state lives in a hook called from `Shell`, not in the panel, because
  the e2e spec switches to Simulate after the reply and the AI's run must
  still be in `run-history`; a request pending during a switch still delivers
  its runs.
- AI runs are added with `watched: false` and the record fetched once after
  the reply. The fake provider waits for its run, so the record is terminal;
  a vendor model that does not wait leaves a non-terminal entry (limitation).
- Review fix (Claude): Codex rendered `providerError ?? error`, so a provider
  load failure hid every later chat error (its own test failed). Both are now
  shown. Also guarded `formatResult` against `JSON.stringify(undefined)`.
  This was found before commit, so it is not a committed-work bug report.

- Process note: the plan was written with a Bash heredoc before coding, but
  that file write never persisted (found only when setting its status). The
  plan files were re-created afterwards with the Write tool and the same
  content, and say so.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built in 507ms` (chunk-size warning only) |
| `npm --prefix ui run test` | 0 | `Test Files 33 passed (33)`, `Tests 116 passed (116)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 `Ran 1298 tests`, `OK (skipped=11)`; Gate 3 `Ran 23 tests`, `FAILED (failures=2)`, both hand-in tests (row 319) |

The first `npm --prefix ui run test` after Codex's pass failed 1 of 116
(`expected 'provider down' to contain 'bad chat'`); it passed after the
review fix.

## Limitations

- Gate 5 (`acceptance/e2e/ai-chat.spec.ts`) was not run: `verify.ps1` stops at
  Gate 3 until the hand-in exists, and a separate Playwright command needed
  approval this iteration. The test ids match the spec by inspection only.
- No streaming; the panel shows the answer when the whole tool loop ends.
- Stop does not cancel runs that the server has already started (no cancel
  endpoint).
- Non-terminal AI-started runs are not polled afterwards.
- Every result stays Level-0; the panel shows the response `claim_level`.

## Follow-up

- Work 332, plan row 318: run Playwright on Edge, fix what it finds,
  including the AI chat spec.
- Row 319: `scripts/run_workbench.ps1` and the user guide (fixes Gate 3).

## Done by

Codex wrote the implementation and tests (`artifacts/codex331_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-165636.log`). Claude wrote the spec,
reviewed the diff, fixed the hidden-error defect and the undefined-result
guard, and ran all validation (Codex's sandbox cannot start Vitest workers:
`spawn EPERM`).
