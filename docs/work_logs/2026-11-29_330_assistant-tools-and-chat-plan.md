# Work 330 Plan: assistant tool registry and chat loop (plan row 317b)

Thai companion: `2026-11-29_330_assistant-tools-and-chat-plan.th.md`

Status: Completed

## Objective

Give the workbench assistant every internal capability as a tool and a
bounded tool-use chat endpoint, so any provider (fake, anthropic, openai,
gemini, openai_compatible) can run real Level-0 studies through the same run
manager a user uses.

## Scope

- New `src/formula_ultimate/workbench/tools.py`: tool registry built from the
  app's own route endpoint functions (each tool names the `"METHOD /path"`
  routes it uses), JSON input schemas, a dispatcher that turns
  `HTTPException` and other errors into tool errors, a per-request started-run
  budget, Level-0 claim label on every result.
- New `src/formula_ultimate/workbench/chat.py`: `run_chat` bounded loop
  (`max_tool_calls` 0..12, default 12; `max_runs` 0..50, default 50) over the
  neutral `AssistantProvider.complete` interface.
- `providers.py`: the `fake` provider becomes a scripted tool user (study id in
  the last user message: start run, wait, reply with run id and primary
  metric; otherwise list studies and reply with the ids; no tools: text only).
- `app.py`: `GET /api/assistant/tools`, `POST /api/assistant/chat`.
- New test `tests/test_workbench_chat.py` (skips without FastAPI): route
  coverage, tool errors as results, limits, mocked OpenAI/Anthropic/Gemini
  tool-call replies, no key in responses.

## Validation

- `python -m unittest tests.test_workbench_chat tests.test_workbench_providers tests.test_workbench_assistant -v`
- `python -m unittest auto-loop-workbench.acceptance...` via Gate 3 in
  `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (full, API touched).
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1, 2 must pass).

## Success criteria

- The 6 chat/tools acceptance tests in `test_workbench_ai_tools.py` pass;
  only the 2 hand-in tests (row 319) still fail in Gate 3.
- Gates 1 and 2 pass.

## Risks

- A model can request many runs: bounded by `max_runs` and `max_tool_calls`.
- Long `wait_for_run` blocks the request: wait timeout capped (≤ 300 s).
- The machine has `OPENAI_API_KEY` set: chat tests set the environment
  explicitly and never reach a real vendor.

## Non-goals

- No UI chat panel (row 317c), no streaming, no persistence of chats, no
  change to physics models or to `/api/assistant/explain` behaviour.
