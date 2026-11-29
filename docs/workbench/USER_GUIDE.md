# Formula Ultimate Workbench: User Guide

Thai companion: `USER_GUIDE.th.md`

The workbench is a browser app for running vehicle experiments on the
project's existing Python models, reading the telemetry, tuning a setup and
asking an AI assistant for help. Everything is done by clicking; no command
line is needed after the start command.

**Every result is Level-0.** Level-0 means a reduced-order or synthetic model
run. It is useful for comparing setups with each other under the same model,
seed and assumptions. It is **not** a lap-time prediction, not a real-circuit
result and not a physical validation. The `Level-0` badge on every result says
this, and the claim text of each study says what the model is.

## 1. Start the workbench

Requirements: Python 3.11 or newer, Node.js with `npm`, and the workbench
Python extra (`python -m pip install -e ".[workbench]"`).

From the repository root, in PowerShell 7:

```
pwsh -NoProfile -File scripts/run_workbench.ps1
```

`scripts/run_workbench.ps1` installs the UI packages when `ui/node_modules` is
missing (`npm --prefix ui ci`), builds the UI (`npm --prefix ui run build`)
and starts `python -m formula_ultimate.workbench` on `127.0.0.1`. Open
`http://127.0.0.1:8765/` in Edge or another modern browser. Stop with Ctrl+C.

| Option | Default | Meaning |
|---|---|---|
| `-Port` | `8765` | TCP port of the server |
| `-DataDir` | `artifacts/workbench` | where runs, setups, sweeps and optimizations are stored |
| `-SkipInstall` | off | do not run `npm ci` |
| `-SkipBuild` | off | reuse the existing `ui/dist/` |

The server binds to `127.0.0.1` only, so other computers cannot reach it.
Runs and setups persist in the data directory; a restart shows earlier work.

Exit codes of the script: 2 bad port, 3 `npm` or `python` missing, 4
`-SkipBuild` without a built UI, 5 FastAPI or uvicorn missing; otherwise the
exit code of the failing npm or server command.

### Open it as a desktop program (no browser tabs)

Create a desktop icon once:

```
pwsh -NoProfile -File scripts/install_workbench_shortcut.ps1
```

Double-click **Formula Ultimate Workbench** on the Desktop. The workbench
opens in its own window with no address bar or tabs. Closing the window
stops the server. The same works from a terminal with
`pwsh -NoProfile -File scripts/run_workbench.ps1 -App`.

How `-App` works:

- The UI is rebuilt only when `ui/dist/index.html` is missing or older than
  the UI sources, so later starts are fast.
- The server runs in the background on `127.0.0.1`. Its output goes to
  `<DataDir>/logs/server.out.log` and `server.err.log`.
- The window is a Microsoft Edge app window with its own profile in
  `<DataDir>/edge-app-profile`, separate from your normal Edge.
- If a workbench server already answers on the port, the window uses it and
  leaves it running.
- Errors are shown in a popup, because the shortcut hides the console.

Extra exit codes in `-App` mode: 6 Edge not found, 7 the server stopped
while starting or did not answer within 60 s (see `server.err.log`).

The shortcut starts outside your terminal, so it does not see keys set with
`$env:...` in a terminal. The simplest way to use a vendor assistant from the
shortcut is to type the key in the app under **AI Tune → AI chat → Providers &
API keys** (section 6); it is saved for the next start. Alternatively, store
the key as a user environment variable (it is kept in your Windows user
profile, not in the repository), then sign out and in, or restart Explorer:

```
[Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', '<your key>', 'User')
```

Remove it again with the same command and `$null` as the value.

## 2. The screen

The layout follows the familiar parametric CAD pattern:

- **Top:** application menu, quick-access bar, and the workspace switcher
  (Setup, Circuit, Simulate, Results, AI Tune). The ribbon below shows the
  command groups of the active workspace.
- **Left:** browser tree with vehicle parameter groups, circuit, studies and
  runs.
- **Centre:** viewport with a view cube and a navigation bar.
- **Right:** property panel with the study selector and the parameter form.
- **Bottom:** Telemetry, Residuals, Console and Replay tabs, then the timeline
  and the status bar (run status, seed, model version, result hash).

Drag the splitters to resize the browser tree, the property panel and the
bottom panel.

| Key | Action (only when the focus is not in a text field) |
|---|---|
| `R` | start a run with the current parameters |
| `Esc` | stop the current run |
| `F` | fit the view |

## 3. Studies

Pick a study in the **Study** selector of the property panel.

| Study | Model | Primary metric |
|---|---|---|
| `full_race` | reduced-order full-race completion on a published race distance | `race_time_s` (s) |
| `digital_race` | synthetic multi-lap strategy race with seeded reliability draws | `race_time_s` (s) |
| `corridor_lap` | closed-loop lap on a synthetic corridor | `lap_time_s` (s) |
| `aero_lap_race` | Level-0 downforce and fuel lap race on a synthetic circuit (section 8) | `race_time_s` (s) |

Every parameter shows its SI unit next to the field. A value outside the
allowed range shows a red message under the field and disables Run until it is
fixed. OK applies the edited values; Cancel returns to the last applied ones.

## 4. Workspaces

### Setup

Save the current parameter values as a named setup, and load a saved setup
back into the form. Saved setups are stored on the server and listed with a
diff against the current values. The ribbon groups are Study, Vehicle and
Setups.

The vehicle controls (picker, 3D view, Import vehicle, Upload 3D model,
Export) are here too; see section 8.

### Circuit

Shows the circuit catalogue (10 circuits with lap length and race laps) and
the synthetic corridors. For `corridor_lap` runs the track map draws the
corridor and the car's path coloured by speed. Switch between the 2D map and
the 3D view; the timeline moves the car along the path.

The real-circuit catalogue has no centreline geometry, so closed-loop laps run
only on synthetic corridors.

### Simulate

Run (`Run ▶` or `R`) and Stop (`Stop ■` or `Esc`) the selected study. The
status bar shows `queued`, `running`, then `completed`, `failed` or `invalid`.
A physics or numerical failure is shown with its error message; it is never
hidden. Each run appears in the run history.

The sweep panel (1D or 2D sweep) varies one or two parameters over a grid (at
most 400 points) and shows the primary metric of each point as a heatmap.

### Results

Pick two or more runs to compare. The panel lists every metric with its unit
and the change from the first run, and overlays the telemetry channels.

### AI Tune

- **Optimizer:** choose variables and their bounds inside the study bounds,
  set a budget and a seed, and start. It shows live progress, the baseline and
  the best setup found; the same request gives the same best setup. Apply the
  best setup to the form to run it yourself.
- **Explain run:** the assistant explains the selected run and proposes
  parameter changes. Suggestions are untested until you run them; applying a
  suggestion only fills the form.
- **AI chat:** pick a provider and an optional model, then ask in plain
  language. The assistant can call every workbench tool (list studies, start
  runs, read telemetry, compare, save setups, sweep, optimize). Each tool call
  is shown as a card with its arguments and result, and every run the AI
  starts appears in the run history with the same Level-0 badge. Stop cancels
  the request. A request that may start more than 20 runs asks first. The
  label on every answer shows which provider answered. **Providers & API
  keys** below the picker is where you paste keys and add other providers
  (section 6).

## 5. Bottom panel

- **Telemetry:** charts of the run channels (for example `speed_mps`,
  `remaining_energy_j`) with one shared cursor.
- **Residuals:** conservation residuals; values out of tolerance are
  highlighted.
- **Console:** messages from the app and the server.
- **Replay:** the replay metadata (seed, model version) and `result_sha256`.
  The same parameters and seed always give the same hash.

## 6. Assistant settings

### In the app (recommended)

Open **AI Tune → AI chat → Providers & API keys**:

- **Anthropic, OpenAI, Gemini:** paste the key and press **Save key**.
- **Any other provider with a base URL** (DeepSeek, Groq, OpenRouter, Mistral,
  xAI, Together AI, a local Ollama or LM Studio, ...): pick it under **Start
  from** or type your own, fill **Base URL**, **API key** (empty for a local
  server that needs none), **Model** and **API format** (`OpenAI chat
  completions` or `Anthropic Messages`), then press **Add provider**. You can
  add several.

The app writes these settings to `<DataDir>/.env` (`artifacts/workbench/.env`
by default, gitignored) and loads them again at the next start. The file holds
keys in **plain text**; do not copy or share it. Values saved in the app take
precedence over environment variables of the same name. Keys are never shown
again in the app and never written to logs, run records or HTTP responses.
Remote base URLs must use `https://`; `http://` is allowed only for
`localhost`. Changing a provider's base URL clears its saved key unless you
enter it again. Details: [ASSISTANT_PROVIDERS.md](ASSISTANT_PROVIDERS.md).

### Environment variables

The same settings can be given as environment variables, set before running
the start script:

| Variable | Meaning |
|---|---|
| `FU_ASSISTANT_PROVIDER` | `fake`, `anthropic`, `openai`, `gemini` or `openai_compatible` |
| `ANTHROPIC_API_KEY` | key for `anthropic` (default model `claude-sonnet-5-5`) |
| `OPENAI_API_KEY` | key for `openai` |
| `GEMINI_API_KEY` or `GOOGLE_API_KEY` | key for `gemini` |
| `FU_ASSISTANT_BASE_URL` | base URL of an OpenAI-format endpoint for `openai_compatible` |
| `FU_ASSISTANT_API_KEY` | optional key for `openai_compatible` |
| `FU_ASSISTANT_MODEL` | model name that overrides the provider default |

`openai_compatible` works with any OpenAI-format endpoint, for example
OpenRouter, Groq, Mistral, DeepSeek, xAI, Together, or a local Ollama,
LM Studio or vLLM server (a local server may need no key). For several such
providers at once, use the in-app form or `FU_CUSTOM_PROVIDERS=id1,id2` with
`FU_CUSTOM_<ID>_BASE_URL`, `_MODEL`, `_API_KEY`, `_FORMAT` and `_LABEL` (see
[ASSISTANT_PROVIDERS.md](ASSISTANT_PROVIDERS.md)).

Without `FU_ASSISTANT_PROVIDER`, the workbench uses the first vendor with a
key, in the order `anthropic`, `openai`, `gemini`, `openai_compatible`, then
custom providers in list order. The
`fake` provider is offline and rule-based; it is meant for tests and offline
demos and is always available. Example:

```
$env:FU_ASSISTANT_PROVIDER = 'fake'
pwsh -NoProfile -File scripts/run_workbench.ps1
```

With no provider configured, the assistant answers HTTP 503 and names the key
variables to set. Providers that are not configured are disabled in the
picker, and their label shows which variable to set.

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| Script exits 5 | `python -m pip install -e ".[workbench]"` |
| Script exits 3 | install Node.js or Python and add it to PATH |
| Port already in use | `-Port 8800` |
| Assistant 503 | add a key under Providers & API keys, set a key variable from section 6, or `FU_ASSISTANT_PROVIDER=fake` |
| A run is `invalid` or `failed` | read the error in the status bar and Console; the model rejected the inputs or hit a numerical limit |

## 8. Bring your own car

The workbench is a platform: load a car, change one thing, and see what it
does. A built-in **Demo Level-0 car** comes with the app.

### The vehicle file

A vehicle is a JSON file, plus an optional 3D model:

```json
{
  "format": "formula-ultimate-vehicle",
  "format_version": 1,
  "name": "My car",
  "description": "optional, at most 2000 characters",
  "study_id": "aero_lap_race",
  "parameters": { "dry_mass_kg": 750, "downforce_area_m2": 3.0, "fuel_load_l": 50 }
}
```

- `study_id` must be `aero_lap_race`.
- `parameters` uses the study's parameter names and SI units (fuel in litres,
  `L`). A parameter you leave out takes the study default; an unknown name or
  a value outside the allowed range is rejected with a message.
- Other top-level fields are rejected.

The parameters are `dry_mass_kg` (kg), `drag_area_m2` (m^2),
`downforce_area_m2` (m^2), `tyre_friction_coefficient` (1),
`maximum_power_w` (W), `rolling_resistance_coefficient` (1),
`engine_efficiency` (1), `fuel_load_l` (L), `fuel_energy_density_j_per_l`
(J/L), `fuel_density_kg_per_l` (kg/L), `race_laps` (1),
`air_density_kg_per_m3` (kg/m^3) and `distance_step_m` (m).

### The 3D model

Upload a binary glTF file (`.glb`, glTF version 2, at most 25 MiB) with
**Upload 3D model**. The model is for display only: it never changes a
result. The built-in demo car cannot be changed or deleted; export it and
import the copy to edit it.

### Walk-through with the demo car

1. Open the **Setup** workspace and choose **Demo Level-0 car** in the
   vehicle picker. The 3D view shows the car and the study switches to
   `aero_lap_race` with the car's values.
2. Run it once in **Simulate**. This is the baseline.
3. Set `downforce_area_m2` to `0` and run. Corners get slower and straights a
   little faster; the race time shows which effect wins.
4. Put `downforce_area_m2` back, set `fuel_load_l` to `180` and run. The car
   is heavier, so the first laps are slower.
5. Set `fuel_load_l` to `5` and run. The tank runs dry: the outcome is
   `fuel_exhausted`, `race_time_s` is empty and `laps_completed` shows how
   far it got.
6. Compare the runs in **Results**.

**Export** saves the vehicle file with its current values, so you can share
it or load it later with **Import vehicle**.

### What the model is (and is not)

`aero_lap_race` is a Level-0 model: corner speed comes from tyre friction
times weight plus downforce, the straights from engine power against drag
and rolling resistance, a backward pass handles braking, and fuel turns into
energy and mass, so the car gets lighter every lap. The energy residual of
every lap is reported. The demo car and its circuit are synthetic, not a
real car, team or track. Results are for comparing ideas, not for claiming a
real car's performance.
