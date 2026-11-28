# Work 315 Plan: Telemetry Charts, Residuals, Console and Replay Tabs

Thai companion: `2026-11-29_315_workbench-telemetry-residuals-replay-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 3, row "312"
(telemetry charts with one shared cursor, event markers, Residuals tab with
out-of-tolerance highlighting, Console tab, Replay tab with metadata and
hash). Work numbers are shifted by three, so this row takes 315.

## Objective

Show the result of the last terminal run in the bottom panel:

- Telemetry tab: `telemetry-chart` with one SVG strip chart per selected
  channel from `GET /api/runs/{id}/telemetry`, each with its SI unit, one
  shared cursor (hover on any strip moves a vertical line on all strips and a
  readout shows every channel's value with its unit at the cursor time), and
  event markers derived from the data (lap boundaries where `lap_index`
  increases; the run end). Channel toggles. Loading and fetch errors are
  shown, never hidden.
- Residuals tab: every entry of the run's `residuals` object and every metric
  whose name contains `residual`, with unit inferred from the name suffix
  (`_j` J, `_m` m, `_rad` rad, otherwise 1). A value whose magnitude exceeds
  the declared display tolerance, or that is non-finite, is highlighted as
  out of tolerance; `null` is shown as "not applicable". The tolerances are
  labelled as a workbench display threshold, not a validation criterion.
- Console tab: the existing log lines (unchanged behaviour).
- Replay tab: run id, study, status, outcome, seed, claim level, every
  `replay` key/value, and the full 64-hex `result_sha256`.

## Scope and planned files

- Codex writes: `ui/src/results/` (telemetry helpers, `TelemetryChart`,
  `ResidualsPanel`, `ReplayPanel`, tests), changes to
  `ui/src/shell/BottomPanel.tsx`, `ui/src/shell/Shell.tsx` (selected result
  run, telemetry fetch), `ui/src/run/useRunManager.ts` (`RunClient` gains
  optional `getTelemetry`), `ui/src/App.tsx` (client type), `shell.css`.
- Claude: spec, review, docs, commit.
- No new packages. No API or physics change.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0, existing
  test files unchanged.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass. Vitest covers: nearest-index lookup, lap markers, residual
classification (within, out of tolerance, non-finite, null), the chart
rendering an svg with a path per channel and a shared cursor readout, the
Replay tab showing the 64-hex hash, the Residuals tab text containing
"residual", a telemetry fetch error shown in the tab.

## Risks

- Large telemetry (≤ 5000 points × 7 channels): paths are built once per
  telemetry with `useMemo`; cursor moves only redraw a line.
- Inventing tolerances: they are UI display thresholds, named as such, and
  never change the run status.
- `App.test.tsx` counts exactly two `<option>` elements: no `<select>` in the
  new panels.

## Non-goals

Track map, 3D view and timeline replay (Work 316–317), run comparison
overlay, server-side tolerance fields. No physics change.
