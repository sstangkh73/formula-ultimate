# Loop Goal: Formula Ultimate Workbench v1

Thai companion: `GOAL.th.md`

Protected: the loop stops if this file changes. Set by Work 300.

## What the project owner wants

A vehicle experiment and tuning platform for the STEM2Connect AI Hackathon.
Every internal capability that the entry needs is reachable by clicking in a
CAD-style browser UI, not through the CLI. The detailed plan, its work items
and their order are in `docs/plans/workbench_ui_v1/PLAN.md`. Follow it.

Physics stays in the existing models. The workbench wraps them; it does not
re-implement or change them. Every result remains a Level-0 result and must
say so.

## Done means

`auto-loop-workbench/verify.ps1` exits 0 on a clean, committed tree:

| Gate | Command | Meaning |
|---|---|---|
| 1 | `python scripts/validation/check_material_publication_boundary.py` | repository rule |
| 2 | `python -m unittest discover -s tests` | nothing regresses |
| 3 | `python -m unittest discover -s auto-loop-workbench/acceptance` | HTTP API contract below |
| 4 | `npm --prefix ui run build` and `npm --prefix ui run test` | UI builds, UI unit tests pass |
| 5 | Playwright with `auto-loop-workbench/acceptance/e2e/` | UI contract below, on installed Edge |

## API contract (Gate 3)

Package `formula_ultimate.workbench`. `formula_ultimate.workbench.app.create_app(data_dir, static_dir=None)`
returns a FastAPI app. All state lives under `data_dir`. A new app on the
same `data_dir` sees earlier runs and setups. `python -m formula_ultimate.workbench --host 127.0.0.1 --port N --data-dir D --static-dir S`
serves the API and, when `S` is given, the built UI at `/`.

Terminal job statuses are `completed`, `failed` and `invalid`. Non-terminal
statuses are `queued` and `running`. A physics or numerical error inside a
run makes the run `invalid` or `failed` with an `error` message. It never
causes an HTTP 500 and is never hidden.

| Endpoint | Contract |
|---|---|
| `GET /api/health` | `{"status": "ok", ...}` |
| `GET /api/studies` | list. Each item: `study_id`, `title`, `claim_level` (contains `Level-0`), `primary_metric`, `metrics` (each `name`, `unit`, `direction` in `minimize`/`maximize`), `parameters` (each `name`, `label`, `unit`, `default`, `minimum`, `maximum`, `group`, `description`). Must contain `full_race`, `digital_race`, `corridor_lap`. Every default lies within its bounds. `full_race` has parameters `commanded_tractive_force_n` and `initial_onboard_energy_j`. |
| `GET /api/studies/{id}` | one study; unknown id → 404 |
| `GET /api/circuits` | the 10 catalogue circuits, each with `circuit_id`, `name`, `lap_length_m`, `race_laps` |
| `GET /api/corridors` | each with `corridor_id`, `closed_loop`, `points` (≥ 50 `[x_m, y_m]` pairs, first and last within 0.5 m when closed) |
| `POST /api/runs` | body `{"study_id", "parameters": {...}, "seed": int}`; missing parameters take defaults. Unknown study → 404. Unknown parameter, non-number or out-of-bounds value → 422 with the parameter name in `detail`. Success → 201/202 with `run_id`, `status`. |
| `GET /api/runs` | list of run summaries |
| `GET /api/runs/{id}` | `run_id`, `study_id`, `status`, `outcome`, `parameters` (resolved, with defaults), `seed`, `metrics` (name → number or null), `claim_level`, `replay` (contains `seed` and `model_version`), `result_sha256` (64 hex chars), `error`. Unknown → 404. |
| `GET /api/runs/{id}/telemetry` | `{"time_s": [...], "channels": {name: {"unit", "values"}}}`; `time_s` non-decreasing; every channel has the same length as `time_s`; at most 5000 points. `full_race` has `speed_mps` and `remaining_energy_j`; `corridor_lap` has `x_m` and `y_m`. |
| `GET /api/compare?run_ids=a,b` | `metrics`: name → `{"unit", "values": [a, b], "delta_from_first": [0, b-a]}` |
| `POST /api/setups`, `GET /api/setups` | `{"name", "study_id", "parameters"}` validated like runs → 201 with `setup_id`; persisted |
| `POST /api/sweeps`, `GET /api/sweeps/{id}` | body `{"study_id", "base_parameters", "axes": [{"name", "values"}], "seed"}`, 1 or 2 axes, at most 400 points, values validated (422). Result: `status`, `metric`, `points` (each `parameters`, `run_id`, `status`, `metric_value`); one point per grid cell. |
| `POST /api/optimizations`, `GET /api/optimizations/{id}` | body `{"study_id", "base_parameters", "variables": [{"name", "minimum", "maximum"}], "budget", "seed"}`; variable bounds inside the study bounds (422 otherwise). Result: `status`, `metric`, `direction`, `baseline` (`parameters`, `metric_value`), `best` (`parameters`, `metric_value`, `run_id`), `evaluations` (each `parameters`, `metric_value`, `run_id`). At most `budget` evaluations including the baseline; every evaluated variable within its bounds; `best` no worse than `baseline`; same request → same `best`. Numpy only. |
| `POST /api/assistant/explain` | body `{"run_id"}`. With `FU_ASSISTANT_PROVIDER=fake`: 200 with `provider` = `fake`, non-empty `text`, `suggestions` (each `parameter` from the study, `value` within bounds, `rationale`), and `evidence_note` stating suggestions are untested until run. Provider `anthropic` (default when `ANTHROPIC_API_KEY` is set) uses the official `anthropic` SDK, model from `FU_ASSISTANT_MODEL` (default `claude-sonnet-5-5`). No provider available → 503 whose `detail` names `ANTHROPIC_API_KEY`. Unknown run → 404. |

## Assistant providers and tools (Gate 3, added by Work 327)

Owner amendment, 2026-11-29: the assistant works with the API of any vendor,
and the AI can use every internal tool (plan Phase 5b). Tested by
`acceptance/test_workbench_ai_tools.py`. No test calls a real vendor API.

| Endpoint | Contract |
|---|---|
| `GET /api/assistant/providers` | list; each item `provider`, `configured` (bool), `default_model` (str), `key_env` (list of environment variable names). Contains `fake`, `anthropic`, `openai`, `gemini`, `openai_compatible`. `fake` is always configured. `anthropic` lists `ANTHROPIC_API_KEY`, `openai` lists `OPENAI_API_KEY`. A provider is configured when one of its keys is set (a local `openai_compatible` endpoint at `FU_ASSISTANT_BASE_URL` may need none). No response ever contains a key value. |
| `GET /api/assistant/tools` | list; each tool `name` (unique, `[a-zA-Z0-9_-]{1,64}`), `description`, `input_schema` (JSON schema with `"type": "object"`), `api` (non-empty list of `"METHOD /path"` strings using the app's route templates). Every `/api/` route except `/api/health` and `/api/assistant/...` appears in some tool's `api`. |
| `POST /api/assistant/chat` | body `{"messages": [{"role", "content"}], "provider"?, "model"?, "max_tool_calls"?}`. `max_tool_calls` is 0 to 12 (default 12); otherwise 422 naming `max_tool_calls`. Unknown provider → 422. A named provider that is not configured → 503 naming its key variable. No provider at all → 503 naming `ANTHROPIC_API_KEY`. Success → 200 with `provider`, `model`, `reply` (non-empty), `claim_level` (contains `Level-0`) and `tool_calls` (each `name`, `arguments` object, and `result` or `error`). Tools run through the same run manager as users; tool errors are returned to the model, never an HTTP 500. |

Provider selection: `provider` in the request, else `FU_ASSISTANT_PROVIDER`,
else the first configured vendor in the order `anthropic`, `openai`,
`gemini`, `openai_compatible`. Keys come only from the environment
(`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` or `GOOGLE_API_KEY`,
`FU_ASSISTANT_API_KEY`), with `FU_ASSISTANT_MODEL` and `FU_ASSISTANT_BASE_URL`.

The `fake` provider is deterministic and offline, and it uses real tools: when
the last user message names a study id, it calls the tool that starts a run of
that study with defaults, waits for the run, and replies with the run id and
the primary metric value from that run; otherwise it calls the tool that lists
studies and replies with their ids. With `max_tool_calls` 0 it calls no tool.

## Hand-in (Gate 3, added by Work 327)

Tested by `acceptance/test_workbench_handin.py`:
`scripts/run_workbench.ps1` builds the UI with npm and starts
`formula_ultimate.workbench` on `127.0.0.1` in one command, and parses
without errors. `docs/workbench/USER_GUIDE.md` and its Thai companion
`USER_GUIDE.th.md` are real guides (more than 60 lines each). The English
guide covers the start script, every workspace (Setup, Circuit, Simulate,
Results, AI Tune), the Level-0 meaning, and the assistant settings
(`FU_ASSISTANT_PROVIDER`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`,
`GEMINI_API_KEY`, `FU_ASSISTANT_BASE_URL`, `openai_compatible`).

## UI contract (Gates 4 and 5)

`ui/` is a Vite + React + TypeScript app with `build` and `test` scripts and
Playwright (`@playwright/test`) as a dev dependency. The look follows the
parametric CAD layout described in the plan (layout pattern only, no vendor
assets). The e2e spec in `acceptance/e2e/` addresses elements by these
`data-testid` values:

- Shell: `app-menu`, `quick-access`, `workspace-switcher` with buttons
  `workspace-setup`, `workspace-circuit`, `workspace-simulate`,
  `workspace-results`, `workspace-ai-tune`; `ribbon` (contains at least one
  `ribbon-group`, content changes with the workspace); `browser-tree`;
  `viewport` (contains a canvas or svg) with `view-cube` and `nav-bar`;
  `property-panel`; `bottom-panel` with tabs `tab-telemetry`,
  `tab-residuals`, `tab-console`, `tab-replay`; `timeline`; `status-bar`.
- Study and parameters: `study-select` (a `<select>` whose option values are
  study ids); for each parameter an input `param-<name>` and its unit label
  `unit-<name>`; an out-of-bounds value shows `param-error-<name>` and
  disables `run-button`.
- Running: `run-button`, `stop-button`, `run-status` in the status bar (shows
  the run status text), `claim-badge` (contains `Level-0`), `run-history`
  with one `run-item` per run, `telemetry-chart` (canvas or svg) after a run.
  Pressing `r` outside an input starts a run.
- Circuit: `track-map` (svg containing a `path`) for `corridor_lap`.
- Tuning: `sweep-start` and `sweep-result`; AI Tune workspace with
  `optimizer-start`, `optimizer-best` (shows a number when done),
  `assistant-explain` and `assistant-text`.
- AI chat (Work 327, `acceptance/e2e/ai-chat.spec.ts`): in the AI Tune
  workspace, `assistant-provider-select` (a `<select>` whose option values
  are provider ids, including `fake`), `assistant-chat-input`,
  `assistant-chat-send`, one `assistant-chat-reply` per answer, one
  `assistant-chat-provider` per answer showing which provider answered, and
  one `tool-call-card` per tool call. A run the AI starts appears in
  `run-history` as a `run-item`.
- Dark theme (body background luminance below 0.2), no horizontal page
  scroll at 1280×800, no uncaught page errors.

## Honesty rules

- Never game the gates: no hard-coded responses for test inputs, no
  special-casing of acceptance checks, no skipped or weakened tests.
- Metrics come from the actual model run. The UI and API never relabel a
  Level-0 result as validated.
- The fake assistant provider exists for tests and offline demos. The UI must
  show which provider answered.
