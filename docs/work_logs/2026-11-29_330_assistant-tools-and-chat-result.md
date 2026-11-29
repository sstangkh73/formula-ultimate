# Work 330 Result: assistant tool registry and chat loop (plan row 317b)

Thai companion: `2026-11-29_330_assistant-tools-and-chat-result.th.md`

Plan: `2026-11-29_330_assistant-tools-and-chat-plan.md`

Status: Completed

## Files changed

- `src/formula_ultimate/workbench/tools.py` (new): 20 tools (`list_studies`,
  `get_study`, `list_circuits`, `list_corridors`, `start_run`, `get_run`,
  `wait_for_run`, `list_runs`, `get_telemetry`, `compare_runs`, `save_setup`,
  `list_setups`, `get_setup`, `start_sweep`, `get_sweep`, `list_sweeps`,
  `start_optimization`, `get_optimization`, `list_optimizations`,
  `explain_run`). Handlers call the app's own route endpoint functions, looked
  up in `app.routes` by `"METHOD /path"`; a missing route fails at app build.
  `execute_tool` never raises (`HTTPException` → `"HTTP 404: ..."`), enforces
  the per-request started-run budget (`start_run` 1, sweep = grid size,
  optimization = `budget`, which includes the baseline), and wraps every
  result as `{"claim_level": CLAIM_LEVEL, "data": ...}`. `get_telemetry`
  downsamples to `max_points` (2..500, default 200); `wait_for_run` timeout
  clamped to 300 s.
- `src/formula_ultimate/workbench/chat.py` (new): `run_chat` validates
  `messages`, `max_tool_calls` (0..12) and `max_runs` (0..50) before building
  the provider, then runs the bounded loop and returns `provider`, `model`,
  `reply`, `claim_level`, `tool_calls`, `runs_started`, `limits`.
- `src/formula_ultimate/workbench/providers.py`: `FakeProvider` is a scripted
  tool user (study id in the last user message → `start_run`, `wait_for_run`,
  reply with run id and `repr` of the primary metric; else `list_studies`; no
  tools → text only).
- `src/formula_ultimate/workbench/app.py`: `GET /api/assistant/tools`,
  `POST /api/assistant/chat` (422/503/502 mapping), new optional
  `create_app(..., assistant_client_factories=None, assistant_http_client=None)`.
- `tests/test_workbench_chat.py` (new, 15 tests, skipped without FastAPI).

## Decisions (review fixes by Claude)

- `runs_started` only collects run ids from `start_run`, `start_sweep` and
  `start_optimization`. Codex's version scanned every result, so a
  `list_runs` call would have reported every old run as started.
- Only executed tool calls enter the conversation history. OpenAI rejects an
  assistant message whose `tool_calls` lack a matching `tool` reply, which
  happened when a reply had more calls than the remaining limit.
- Once any tool has run, tool definitions stay in every request, including
  the final one after the limit; calls returned then are ignored. Anthropic
  rejects `tool_use` history without `tools`.
- The fake provider only looks at tool results after the last user message
  (multi-turn chats), matches study ids in catalogue order (deterministic),
  and handles a completed run with no metric value without a `TypeError`.

## Validation

- `python -m unittest tests.test_workbench_chat tests.test_workbench_providers tests.test_workbench_assistant`
  → `Ran 21 tests`, `OK` (before test expansion);
  `python -m unittest tests.test_workbench_chat` → `Ran 15 tests`, `OK`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` → exit 3:
  Gate 1 `material publication boundary: PASS`; Gate 2 `Ran 1298 tests`,
  `OK (skipped=11)`; Gate 3 `Ran 23 tests`, `FAILED (failures=2)`: all 7
  `test_workbench_ai_tools` tests pass, the 2 failures are
  `test_one_command_start_script` and `test_user_guide_in_both_languages`
  (plan row 319, not built yet). Gates 4 and 5 not reached (no UI change).
- The full run covers Gates 1 and 2, so a separate `-RegressionOnly` run was
  not repeated (same gates, same code).

## Limitations

- `runs_started` lists optimization runs only if the start response already
  contains run ids; optimization runs start in the background later.
- When the tool-call limit is reached mid-reply, the final provider request
  still offers tools; a real model may waste one reply on a call that is
  ignored.
- No real vendor API was called; vendor paths are covered by mocked clients.
- No UI yet (row 317c). All results remain Level-0.

## Follow-up

- Plan row 317c: AI chat panel in the UI (`acceptance/e2e/ai-chat.spec.ts`).
- Then rows 318 and 319 (hand-in).

## Done by

Codex wrote `tools.py`, `chat.py`, the fake provider, the routes and the
tests (`artifacts/codex330_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-160841.log`; tests expanded from
`artifacts/codex330b_task.md`, log `.loop/codex/20261129-161601.log`).
Claude wrote the spec, reviewed with `git diff`, fixed the four issues above,
and ran validation (Codex's sandbox could not start Python in the first task).
