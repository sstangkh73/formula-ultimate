# Work 315 Result: Telemetry Charts, Residuals, Console and Replay Tabs

Thai companion: `2026-11-29_315_workbench-telemetry-residuals-replay-result.th.md`

Plan: `2026-11-29_315_workbench-telemetry-residuals-replay-plan.md`
(Status: Completed)

## Files changed

- New `ui/src/results/telemetry.ts`: `nearestIndex` (binary search),
  `lapMarkers` (times where `lap_index` increases), `valueRange` (finite
  values only), `buildPath` (SVG path, gaps start a new `M`, y inverted),
  `defaultChannels`, `formatValue`.
- New `ui/src/results/residuals.ts`: `residualUnit` by name suffix,
  `DISPLAY_TOLERANCE` (`J` 1.0, `m` 1e-3, `rad` 1e-6, `1` 1e-6),
  `collectResiduals` (run `residuals` plus metrics named `*residual*`, states
  `within`, `out_of_tolerance`, `non_finite`, `not_applicable`).
- New `ui/src/results/TelemetryChart.tsx`: `telemetry-chart` with channel
  checkboxes, one SVG strip per channel with unit and min/max, dashed event
  markers (lap boundaries and run end), one shared cursor across all strips
  and a `telemetry-readout` with every value and unit at the cursor.
- New `ui/src/results/ResidualsPanel.tsx`, `ReplayPanel.tsx`: residual table
  with out-of-tolerance and non-finite rows highlighted (`fu-residual-bad`)
  and the note that tolerances are a display threshold, not a validation
  criterion; replay metadata with the full `result_sha256`.
- `ui/src/shell/BottomPanel.tsx`: tabs render the new panels; `TelemetryTab`
  shows loading, fetch error (`telemetry-error`, role alert) and the reason
  when a run is `failed`/`invalid`. Console unchanged.
- `ui/src/shell/Shell.tsx`: result run = last terminal run with a record;
  one `getTelemetry` per finished run (effect keyed on run id and status),
  stale responses ignored, errors logged to the Console.
- `ui/src/api/types.ts`: `RunRecord.residuals`, `Telemetry.downsampled`,
  `source_point_count`, nullable channel values (type-only change; the
  Codex spec said not to touch `ui/src/api/`, accepted after review because
  it only describes fields the server already returns).
- `ui/src/run/useRunManager.ts` (`RunClient.getTelemetry` type),
  `ui/src/App.tsx` (client type), `ui/src/shell/shell.css`.
- New tests: `ui/src/results/telemetry.test.ts`, `residuals.test.ts`,
  `TelemetryChart.test.tsx`, `panels.test.tsx`,
  `ui/src/shell/BottomPanelResults.test.tsx` (11 new tests).

## Decisions

- Out-of-tolerance uses UI display thresholds per unit because the API does
  not expose model tolerances. They never change a run's status and are
  labelled as not a validation criterion. A follow-up could expose the
  corridor model's `energy_relative_tolerance` from the API.
- Event markers come from the data only (lap index changes, run end); no
  invented events.
- `TelemetryChart` is keyed by run id and filters its selection to the
  channels present, so a later run of another study cannot crash it.

## Done by

Codex wrote the implementation and tests (`artifacts/codex315_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-055128.log`) and the review fixes
(`artifacts/codex315_fix.md`, log `.loop/codex/20261129-055733.log`: failing
test query, crash on a later run with other channels, duplicate telemetry
fetch, missing integration test, reformatting). Claude specified, reviewed,
added the missing `afterEach(cleanup)` in `TelemetryChart.test.tsx`, and
wrote the docs.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built in 475ms` |
| `npm --prefix ui run test` | 0 | `Test Files 12 passed (12)`, `Tests 45 passed (45)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (with `ui/node_modules` parked, open 312 report) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` |

Gate 5 (Playwright on Edge) not run; it is Work 321 (plan row 318).

## Limitations

- One `npm --prefix ui run test` run, right after `ui/node_modules` was
  moved back, reported `1 failed | 44 passed`; the failing test name was not
  captured. Eleven later runs (three under parallel load) all passed 45/45.
  Possibly a `waitFor` timeout on a cold cache. Watch item, not a confirmed
  bug.
- The chart was checked in jsdom only, not in a real browser.
- Display tolerances are workbench thresholds, not model tolerances.
- All results stay Level-0.

## Follow-up

- Work 316 (plan row 313): Circuit workspace with catalogue cards and a 2D
  `track-map` from corridor polylines, car path coloured by speed.
