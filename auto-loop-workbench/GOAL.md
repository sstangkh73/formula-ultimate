# Loop Goal: Formula Ultimate Workbench v1

Thai companion: `GOAL.th.md`

Protected: the loop stops if this file changes. Set by Work 300.

## What the project owner wants

A vehicle experiment and tuning platform for the STEM2Connect AI Hackathon.
Every internal capability that the entry needs is reachable by clicking in a
CAD-style browser UI, not through the CLI. The detailed plan, its work items
and their order are in `docs/plans/workbench_ui_v1/PLAN.md`. Follow it.

Physics stays in the existing models. The workbench wraps them; it does not
re-implement or change them. The one exception is the new `aero_lap` model
added by the owner in Work 337 (section "Vehicle models"). Every result
remains a Level-0 result and must say so.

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

## Vehicle models (Gates 3 and 5, added by Work 337)

Owner amendment, 2026-11-29: the workbench is a platform. A user loads a
ready-made car (a vehicle file plus an optional 3D model) and experiments
with it, for example less downforce or more fuel. A demo car ships with the
app. Plan Phase 8. Tested by `acceptance/test_workbench_vehicles.py` and
`acceptance/e2e/vehicle.spec.ts`.

This amendment allows one **new** physics model file,
`src/formula_ultimate/physics/aero_lap.py`. The existing models stay
unchanged. Every physical law in it gets unit tests in `tests/`.

### Physics: `formula_ultimate.physics.aero_lap` (Level-0)

A quasi-steady point-mass lap model on a synthetic closed circuit made of
straight and constant-radius segments. SI units, `g = 9.80665 m/s^2`.
Downforce `F_z = 0.5 rho ClA v^2`, drag `F_d = 0.5 rho CdA v^2`, rolling
resistance `F_r = Crr (m g + F_z)`, tyre grip `mu (m g + F_z)` (one friction
coefficient for cornering, driving and braking; no combined slip).

Public functions (keyword-only arguments, floats):

- `corner_speed_limit_mps(*, mass_kg, friction_coefficient, downforce_area_m2, air_density_kg_per_m3, radius_m, gravity_mps2=9.80665)`:
  the speed where `m v^2 / r = mu (m g + 0.5 rho ClA v^2)`, that is
  `v^2 = mu m g r / (m - 0.5 mu rho ClA r)`. Returns `math.inf` when the
  denominator is zero or negative. `ClA = 0` gives `sqrt(mu g r)`.
- `power_limited_top_speed_mps(*, mass_kg, power_w, drag_area_m2, downforce_area_m2, rolling_resistance_coefficient, air_density_kg_per_m3, gravity_mps2=9.80665)`:
  the positive root of `P = (F_d + F_r) v`.

Lap solution: discretise the circuit with step `distance_step_m`; the speed
at each point is the minimum of the corner limit, the power and traction
limited forward pass, `m a = min(P / v, mu (m g + F_z)) - F_d - F_r`, and
the braking backward pass, `m a = -(mu (m g + F_z) + F_d + F_r)`. Fuel:
the positive tractive work divided by `engine_efficiency` is fuel energy;
litres used = energy / `fuel_energy_density_j_per_l`; vehicle mass =
`dry_mass_kg + fuel litres x fuel_density_kg_per_l` and is updated at least
once per lap. When the fuel reaches zero before the last lap ends, the race
stops there with outcome `fuel_exhausted` (a valid result, never hidden);
otherwise the outcome is `finished`. Each lap reports the energy residual
`W_tractive - W_drag - W_rolling - W_brake - delta KE`, which must stay
within rounding.

### Study `aero_lap_race`

Added to `GET /api/studies` with a `claim_level` containing `Level-0` and
the word `synthetic`. Parameters (name, unit): `dry_mass_kg` (kg),
`drag_area_m2` (m^2), `downforce_area_m2` (m^2), `tyre_friction_coefficient`
(1), `maximum_power_w` (W), `rolling_resistance_coefficient` (1),
`engine_efficiency` (1), `fuel_load_l` (L), `fuel_energy_density_j_per_l`
(J/L), `fuel_density_kg_per_l` (kg/L), `race_laps` (1),
`air_density_kg_per_m3` (kg/m^3), `distance_step_m` (m). `fuel_load_l`
bounds include 1 to 200 L; `downforce_area_m2` bounds include 0.
Litres are the one non-SI input; the description states 1 L = 0.001 m^3.

Metrics: `race_time_s` (primary, minimize; null when the fuel ran out),
`laps_completed` (maximize), `first_lap_time_s` (minimize),
`best_lap_time_s` (minimize), `fuel_used_l` (minimize), `fuel_remaining_l`
(maximize), `maximum_speed_mps` (maximize), `minimum_corner_speed_mps`
(maximize), `maximum_abs_energy_residual_j` (minimize). Run `outcome` is
`finished` or `fuel_exhausted`.

Telemetry channels: `distance_m`, `speed_mps`, `x_m`, `y_m`, `downforce_n`,
`fuel_remaining_l`, `lap`. `x_m`/`y_m` trace the circuit, so the track map
works for this study.

### Vehicle file and demo vehicle

A vehicle file is JSON:

```json
{"format": "formula-ultimate-vehicle", "format_version": 1,
 "name": "...", "description": "...", "study_id": "aero_lap_race",
 "parameters": {"dry_mass_kg": 750.0, "...": 0.0}}
```

Missing parameters take the study defaults; parameters are validated like
runs. The built-in demo vehicle has `vehicle_id` `demo_vehicle`, a name
containing `Demo`, synthetic generic values (no real car, no real brand) and
a 3D model. With its own parameters it finishes its race with fuel left;
its fuel use per lap is between 1 and 30 L. Its 3D model is original
geometry made by a project script (no downloaded model), valid binary glTF
2.0, at most 2 MB.

### Vehicles API

| Endpoint | Contract |
|---|---|
| `GET /api/vehicles` | list of vehicle records; contains `demo_vehicle`. Record: `vehicle_id`, `name`, `description`, `study_id`, `parameters` (resolved, every study parameter), `builtin` (bool), `has_model` (bool), `claim_level` (contains `Level-0`), `vehicle_sha256` (64 hex). |
| `GET /api/vehicles/{id}` | one record; unknown → 404 |
| `POST /api/vehicles` | body = a vehicle file → 201 with the record (`builtin` false). 422 with the field name in `detail` for a wrong `format`, `format_version` other than 1, empty or longer than 200 characters `name`, `study_id` other than `aero_lap_race`, unknown parameter, non-number or out-of-bounds value. Persisted: a new app on the same `data_dir` lists it. |
| `GET /api/vehicles/{id}/export` | the vehicle file (format, format_version, name, description, study_id, parameters); posting it back creates a vehicle with equal parameters |
| `PUT /api/vehicles/{id}/model` | raw `.glb` body. Valid when it starts with `glTF`, version 2, the header length equals the body length and the first chunk is JSON; at most 25 MiB. Valid → 200 with `has_model` true. Invalid → 422 whose `detail` contains `glb`. Built-in vehicle → 409. Unknown → 404. Persisted. |
| `GET /api/vehicles/{id}/model` | the stored `.glb` with media type `model/gltf-binary`; none → 404 |
| `DELETE /api/vehicles/{id}` | 204; built-in → 409; unknown → 404 |
| `POST /api/runs` with `vehicle_id` | the vehicle's parameters are the base, `parameters` overrides them. `study_id` must equal the vehicle's study (422 naming `vehicle_id` otherwise); unknown vehicle → 404. The run record has `vehicle_id` and `vehicle_name`; runs without a vehicle have both null. |

The assistant tool registry covers the new routes like every other route.

### Vehicle UI (Gate 5, `acceptance/e2e/vehicle.spec.ts`)

In the Setup workspace: `vehicle-select` (a `<select>` whose option values
are vehicle ids, including `demo_vehicle`), `vehicle-name` (name of the
selected vehicle), `vehicle-3d` (a canvas in the viewport that renders the
selected vehicle's 3D model, or a simple placeholder when it has none),
`vehicle-import-file` (file input for a vehicle `.json`; the imported
vehicle becomes selected), `vehicle-model-file` (file input for a `.glb`
for the selected vehicle), `vehicle-export` (downloads the selected vehicle
as a `.json` file). Selecting a vehicle selects study `aero_lap_race`; the
parameter form then shows the vehicle's values and a run sends its
`vehicle_id`. `track-map` is shown for `aero_lap_race` runs too.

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
