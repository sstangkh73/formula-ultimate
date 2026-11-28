# Work 314 Plan: Schema-Driven Parameter Panel and Run Controls

Thai companion: `2026-11-29_314_workbench-parameter-panel-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 2, row "311"
(schema-driven property panel, study selection, run/stop, run history). Work
numbers are shifted by three, so this row takes 314.

## Objective

Replace the read-only parameter list with a schema-driven form and make the
workbench start real runs through the API:

- one input `param-<name>` per study parameter, grouped by `group`, with the
  unit label `unit-<name>`, bounds and description as tooltip;
- inline error `param-error-<name>` (shown after blur or OK) for a
  non-number or out-of-bounds value; any error disables `run-button`;
- OK applies the edited values, Cancel restores the last applied values;
  Run uses the current valid draft;
- seed input (`run-seed`, integer, default 0);
- `run-button` / `stop-button` (also ribbon Run/Stop and the `r` / `Escape`
  shortcuts): Run posts `POST /api/runs`, adds a `run-item` to
  `run-history`, polls `GET /api/runs/{id}` until terminal and shows the
  status text in `run-status`;
- Stop stops watching the active run. The API has no cancel endpoint, so the
  UI says that the server run is not cancelled (no silent claim);
- run errors (`error` field, HTTP 422 detail) are shown, never hidden.

## Scope and planned files

- Codex writes: `ui/src/params/*` (validation helpers, `ParameterForm`),
  `ui/src/run/*` (run manager hook), changes to `ui/src/App.tsx`,
  `ui/src/shell/Shell.tsx`, `PropertyPanel.tsx`, `StatusBar.tsx`,
  `BrowserTree.tsx` (runs folder), `shell.css`, and new tests
  `ui/src/params/*.test.ts(x)`, `ui/src/run/*.test.ts(x)`.
- Claude: spec, review, docs, commit.
- No new packages. No API or physics change.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0; existing
  `App.test.tsx`, `Shell.test.tsx`, `client.test.ts`, `tokens.test.ts` stay
  unchanged and pass.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report); then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass. Vitest covers: out-of-bounds and non-number errors disable
Run; Cancel restores; Run sends resolved parameters and seed; history grows
by one item per run; `run-status` shows `completed`/`failed`/`invalid`
from the polled record; Stop leaves the run honest.

## Risks

- `App.test.tsx` counts exactly two `<option>` elements: the form must not
  render any other `<option>`.
- Polling timers in tests: inject the client and a short interval.
- Hidden failures: a failed `createRun` must show its detail.

## Non-goals

Telemetry charts, residuals, replay (Work 315 onward), setups save/load,
sweeps, optimizer, assistant. No server-side cancel. No physics change.
