# Formula Ultimate Workbench v1: Detailed Plan

Thai companion: `PLAN.th.md`

Status: Active (set by Work 300). Executed by the auto-loop in
`auto-loop-workbench/`, one work item per iteration, in the order below.

## 1. Purpose

Entry for the STEM2Connect AI Hackathon. The entry is a **vehicle experiment
and tuning platform**, not the project's research goal (free-topology vehicle
discovery). Users set up a car, choose a circuit, run a simulation, read the
telemetry, tune the setup and ask AI for help, all by clicking in a UI. The
CLI is no longer needed.

The physics stays in the existing, tested Python models. The workbench adds
an HTTP API around them and a browser UI on top. Every result keeps its
claim level (Level-0, synthetic or reduced-order), its conservation
residuals, and its deterministic replay metadata.

## 2. Users and look

- Users: STEM students and engineering students. Most have used a parametric
  3D CAD program.
- Visual reference: the parametric 3D CAD layout used by Autodesk Fusion
  (the same pattern is used by SolidWorks and Inventor): application menu
  and quick-access bar, a workspace switcher, a ribbon of grouped commands,
  a browser tree on the left, a central viewport with a view cube and a
  navigation bar, command and property panels on the right, a timeline at
  the bottom, and a status bar.
- We copy the **layout pattern only**. No logos, icons, names, colours or
  other brand assets of any CAD vendor. Icons come from an open-source set
  (Lucide).
- Dark theme, monospace numbers, an SI unit next to every value.

```
┌ [≡ File] [save][undo][redo]        Formula Ultimate Workbench            [?] ┐
├ Workspace ▾ │ SETUP │ CIRCUIT │ SIMULATE │ RESULTS │ AI TUNE │                 │
├ Ribbon: [New Study ▾] [Vehicle: Mass Energy Thermal] [Run ▶ Stop ■ Sweep ▾]   │
├ BROWSER ─────────┬──────────────────────────────────┬ PARAMETERS ─────────────┤
│ ▾ Setup A        │  Viewport: track map / 3D        │ Tractive force [4500] N │
│   ▸ Powertrain   │  car position, speed colouring   │ Onboard energy [ … ] J  │
│   ▸ Energy store │                       [view cube] │ ⚠ Level-0 synthetic     │
│ ▸ Circuit        │ [pan][zoom][fit][display]        │        [OK] [Cancel]    │
│ ▸ Studies / Runs ├──────────────────────────────────┴─────────────────────────┤
│                  │ Telemetry | Residuals | Console | Replay                     │
├ TIMELINE ◀ ▶ ⏯ ──●──────── t = 42.3 s │ Run 1 · Run 2 · Run 3                  │
└ Status: completed · seed 0 · race-level0-v1 · sha256 9f3a…                     ┘
```

| CAD element | Workbench meaning |
|---|---|
| Workspace switcher | Setup / Circuit / Simulate / Results / AI Tune. Each one changes the ribbon. |
| Browser tree | Vehicle parameter groups, circuit, studies, runs. Right-click: duplicate, rename, compare. |
| Command / property panel | Schema-driven parameter form: unit, bounds, tooltip, validation error, OK/Cancel. |
| View cube + navigation bar | Orient, pan, zoom and fit the track map or 3D view. |
| Timeline | Replay a run in time, and the history of runs. |
| Shortcuts | `R` run, `Esc` stop, `F` fit view. |

## 3. Architecture

```
ui/ (React + TypeScript + Vite)  ⇄ HTTP/JSON ⇄  formula_ultimate.workbench (FastAPI)
  CAD-style shell, charts, maps,                  study registry, run manager,
  3D view, tuning and AI panels                   sweeps, optimizer, assistant
                                                      │
                                                      ▼
                         formula_ultimate.physics / simulation (unchanged)
```

- `src/formula_ultimate/workbench/`: Python API, run manager, persistence
  in a data directory (default `artifacts/workbench/`, gitignored).
- `ui/`: the frontend. `npm run build` writes `ui/dist/`, which the API
  serves, so one command starts the whole app on `127.0.0.1`.
- The API binds to localhost by default.
- The HTTP contract is fixed by `auto-loop-workbench/GOAL.md` and checked by
  `auto-loop-workbench/acceptance/`.

## 4. Studies (what a user can run)

| `study_id` | Model | What the user tunes | What the user reads |
|---|---|---|---|
| `full_race` | `physics/race.py` `run_full_race` on a catalogue circuit | tractive force, onboard energy, waste heat, auxiliary power, cooling command, time step | race time, energy used, temperature, derating, energy residuals |
| `digital_race` | `physics/digital_race.py` `run_digital_race` | lap pace commands, weather/traffic events, degradation and damage limits, seed | race time, degradation, damage, reliability events |
| `corridor_lap` | `simulation/integrated_lap_gate.py` on a synthetic corridor | throttle, heading gain, cross-track gain, steer limit | lap time, path on the map, cross-track error, suspension travel, energy residual |

Known limit: the real-circuit catalogue has no centreline geometry, so the
closed-loop lap runs only on synthetic corridors. Every study shows this in
its claim level.

## 5. Work items (executed in this order)

Each item is one loop iteration: bilingual plan, implementation (Codex for
bounded code, Claude for design and review), tests, bilingual result, one
descriptive commit.

### Phase 1: backend API

| Work | Item | Done when |
|---|---|---|
| 301 | Package skeleton: `create_app`, `/api/health`, `python -m formula_ultimate.workbench`, optional dependency group `workbench` in `pyproject.toml`, tests skipped when FastAPI is absent (CI installs only numpy) | health test passes, CLI starts |
| 302 | Study registry and parameter schema (name, label, unit, default, bounds, group, description), metrics with direction, `full_race` mapping | `/api/studies` acceptance tests pass |
| 303 | Run manager: thread pool, run states, persistence, `result_sha256`, telemetry with downsampling, observable failures | run and telemetry acceptance tests pass for `full_race` |
| 304 | `digital_race` and `corridor_lap` studies, `/api/circuits`, `/api/corridors` with polylines | all three studies run |
| 305 | Setups (save/list, persisted) and run comparison | setup and compare tests pass |
| 306 | Parameter sweeps, 1D and 2D, grid limit | sweep tests pass |
| 307 | Seeded optimizer (numpy only, bounded variables, budget, baseline included) | optimizer tests pass |
| 308 | AI assistant: `fake` provider for tests, Anthropic provider through the official SDK when `ANTHROPIC_API_KEY` is set, `503` otherwise. Suggestions are validated against the schema and are untested until run | assistant tests pass; the whole API suite is green |

### Phase 2: UI shell

| Work | Item |
|---|---|
| 309 | Scaffold `ui/` (Vite, React, TypeScript, Vitest), design tokens, dark theme, API client; FastAPI serves `ui/dist` |
| 310 | CAD layout: app menu, quick access, workspace switcher, ribbon per workspace, browser tree, property panel, bottom panel tabs, timeline, status bar, resizable splitters, shortcuts |
| 311 | Schema-driven property panel (units, bounds, inline errors, OK/Cancel), study selection, run/stop, run history |

### Phase 3: scientific visualisation

| Work | Item |
|---|---|
| 312 | Telemetry charts with one shared cursor, event markers, Residuals tab (out-of-tolerance highlighted), Console tab, Replay tab with metadata and hash |
| 313 | Circuit workspace: catalogue cards and a 2D track map from corridor polylines with the car's path coloured by speed |
| 314 | 3D viewport (three.js) with view cube and navigation bar; timeline replay moves the car |

### Phase 4: tuning

| Work | Item |
|---|---|
| 315 | Setups save/load and diff, run comparison overlay with deltas |
| 316 | Sweep panel and heatmap of the primary metric |

### Phase 5: AI

| Work | Item |
|---|---|
| 317 | AI Tune workspace: optimizer panel with live progress and best setup, assistant panel that explains a run and turns a suggestion into a new run |

### Phase 5b: any AI provider, with access to every internal tool (owner amendment, Work 322, 2026-11-29)

Owner request: the assistant must work with the API of any vendor, and the AI
must be able to use every internal tool. Do these rows after row 317 and
before row 318. Rows are labels; use the next free work number for each.

| Work | Item | Done when |
|---|---|---|
| 317a | **Provider layer.** One `AssistantProvider` interface with these providers: `fake` (offline, deterministic, used by every test), `anthropic` (official SDK), `openai` (official SDK, already installed: openai 2.32.0), `gemini` (Google Generative Language REST through `httpx`, no new package), and `openai_compatible` (any OpenAI-format endpoint through `FU_ASSISTANT_BASE_URL`: OpenRouter, Groq, Mistral, DeepSeek, xAI, Together, Ollama, LM Studio, vLLM). Configuration from the environment only: `FU_ASSISTANT_PROVIDER`, `FU_ASSISTANT_MODEL`, `FU_ASSISTANT_BASE_URL`, and the vendor's usual key variable (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` or `GOOGLE_API_KEY`, `FU_ASSISTANT_API_KEY` for compatible endpoints; a local endpoint may need no key). With no provider set, pick the first one that has a key. `GET /api/assistant/providers` lists each provider, whether it is configured, and its default model, and never returns a key. Keep the existing contract: `fake` works as now, and the 503 message with no provider still names `ANTHROPIC_API_KEY` (and the other key names). Add `openai` to the `workbench` extra in `pyproject.toml` with the installed version as the minimum. | provider tests pass with recorded or mocked HTTP replies (no network, no real keys); the API acceptance suite stays green |
| 317b | **Tool registry and agent loop.** Every internal capability becomes a tool with a JSON schema, generated from the same functions the HTTP API uses: list studies, get a study schema, list circuits and corridors, start a run, get a run, wait for a run, list runs, get telemetry (downsampled), compare runs, save, list and get setups, start and read sweeps, start and read optimizations, explain a run. A test fails if an `/api/` route other than health, static files and the assistant itself has no tool. `POST /api/assistant/chat` takes messages and runs a bounded tool-use loop (at most 12 tool calls and 50 started runs per request, configurable lower) with each provider's native tool calling (Anthropic tool use, OpenAI function calling, Gemini function declarations; compatible endpoints use the OpenAI format). It returns the reply plus every tool call with its arguments, result and error. Tool errors and invalid runs go back to the model as results and never become HTTP 500. Every result the model sees carries the Level-0 claim label. | scripted `fake` tool-use conversations and mocked provider tool-call replies pass for every provider; route-coverage test passes |
| 317c | **AI chat in the UI.** AI Tune workspace chat panel: provider and model picker (only configured providers can be chosen; an unconfigured one shows which environment variable to set), messages, every tool call shown as a collapsible card with arguments and result, runs started by the AI linked into run history, and a Stop button. A request that would start more than 20 runs asks the user first. | Vitest tests for the panel pass; the existing e2e contract still passes |

Acceptance (Work 327): rows 317a and 317b are checked by
`auto-loop-workbench/acceptance/test_workbench_ai_tools.py`, row 317c by
`acceptance/e2e/ai-chat.spec.ts`, and row 319 by
`acceptance/test_workbench_handin.py` (`scripts/run_workbench.ps1`,
`docs/workbench/USER_GUIDE.md` and `USER_GUIDE.th.md`). The contract is in
`auto-loop-workbench/GOAL.md`.

Rules for Phase 5b: API keys are read from the environment only and never
written to tracked files, logs, run records or HTTP responses. Tests never call
a real vendor API. The AI starts real Level-0 runs through the same run manager
as a user, so its results carry the same claim badge.

### Phase 6: end-to-end acceptance

| Work | Item |
|---|---|
| 318 | Install Playwright (exact version), make the human-owned e2e spec pass on Edge, fix what it finds |

### Phase 7: hand-in

| Work | Item |
|---|---|
| 319 | `scripts/run_workbench.ps1` (build and start in one command), demo setups, workbench user guide (English and Thai), screenshots under `artifacts/` |

### Phase 8: loadable vehicle models with downforce and fuel (owner amendment, Work 337, 2026-11-29)

The workbench is a platform: a user loads a ready-made car and experiments
with it (less downforce, more fuel, and so on), and a demo car ships with the
app. It is not a way to present or continue the project's research. The
contract is in `auto-loop-workbench/GOAL.md`, section "Vehicle models";
acceptance is `acceptance/test_workbench_vehicles.py` (Gate 3) and
`acceptance/e2e/vehicle.spec.ts` (Gate 5).

| Row | Item | Done when |
|---|---|---|
| 8a | **New Level-0 model** `src/formula_ultimate/physics/aero_lap.py`: synthetic closed circuit of straights and constant-radius corners (its x/y path closes within 1 m), `corner_speed_limit_mps`, `power_limited_top_speed_mps`, forward/backward speed passes with downforce, drag, rolling resistance and one friction coefficient, fuel in litres with mass that falls as fuel burns, `fuel_exhausted` outcome, per-lap energy residual. Numpy or the standard library only. Existing models unchanged. | unit tests in `tests/` for every law (closed forms, residual, fuel exhaustion, determinism, circuit closure) and the physics part of the vehicle acceptance suite pass |
| 8b | **Study `aero_lap_race`**: registry entry with the parameters, units and metrics from the goal, executor mapping, telemetry channels including `x_m`/`y_m`. | study and run checks of the vehicle acceptance suite pass; existing suites green |
| 8c | **Vehicles API and demo car**: vehicle store under `<data_dir>/vehicles/`, the endpoints from the goal, `vehicle_id` on runs, the built-in `demo_vehicle` with synthetic generic values, and its `.glb` made by a project script from original geometry (a simple low-poly car body with four wheels; no downloaded model). New routes get assistant tools so the route-coverage test passes. | the whole vehicle acceptance suite and the AI tools suite pass |
| 8d | **Vehicle UI** in the Setup workspace: vehicle picker, name, 3D view of the `.glb` with three.js `GLTFLoader` from the already installed `three` package (no new package), import of a `.json`, upload of a `.glb`, export, and selecting a vehicle loads it into the `aero_lap_race` parameter form. The track map also shows `aero_lap_race` runs. | Vitest tests pass; `vehicle.spec.ts` and all earlier e2e specs pass |
| 8e | **Guide**: a "Bring your own car" section in `docs/workbench/USER_GUIDE.md` and `.th.md`: the vehicle file format, the 3D model rule (display only), a walk-through with the demo car (less downforce, more fuel, compare two runs), and what Level-0 and synthetic mean here. | hand-in suite still passes; both guides updated |

Rules for Phase 8: the 3D model never changes a result. Vehicle values are
synthetic and generic: no real car, team or brand names and no measured data.
Litres are the one non-SI input, converted with stated constants. Every
vehicle result carries the Level-0 claim label.

The loop may split an item into more numbered items. It must not reorder
phases unless a later item blocks an earlier one, and it records why.

## 6. Quality rules

- Gate 1 (material boundary) and Gate 2 (whole repository suite) must pass
  before every commit. Gate 3 (API acceptance), Gate 4 (UI build and unit
  tests) and Gate 5 (e2e) define "done".
- Physics errors are shown to the user, never hidden or clamped.
- Same parameters and seed give the same `result_sha256`.
- Commit messages explain the change in a full subject line and a body. Names
  like "Auto 1" or "iteration 3" are forbidden.
- A bug found in already-committed work gets a bilingual problem report in
  `docs/problem_reports/` and its own fix work item with a regression test.

## 7. Non-goals

- No change to physics models or to research goal v2. The one addition is
  the new `aero_lap` model of Phase 8 (owner amendment, Work 337); existing
  models stay unchanged.
- No claim of physical validation. The UI says "Level-0" on every result.
- No cloud hosting, accounts or multi-user features.
- No real-circuit lap simulation until licensed centreline data with
  recorded provenance exists.

## 8. Risks

| Risk | Mitigation |
|---|---|
| A long default run makes the UI feel slow | defaults chosen so one run finishes in a few seconds; sweeps and optimizer run in the background |
| Users read Level-0 numbers as real lap times | claim badge on every result, wording in the user guide |
| Codex has no network | Claude in the loop installs packages with exact versions |
| Contract written before code | contract tests only public behaviour |
| Budget | `-MaxIterations` and `-MaxHours` bound every run |
