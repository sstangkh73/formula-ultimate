# Work 318 Result: Setups Save, Load and Diff, and Run Comparison with Deltas and Telemetry Overlay

Thai companion: `2026-11-29_318_workbench-setups-compare-result.th.md`

Plan: `2026-11-29_318_workbench-setups-compare-plan.md` (Status: Completed)

## Outcome

- Setup workspace: the viewport shows `setups-panel`. The user names and
  saves the current form values (`setup-name`, `setup-save`,
  `POST /api/setups`; disabled with an empty name or form errors, then
  `setup-save-blocked` explains why), sees the saved setups of the selected
  study (`setup-item`, `GET /api/setups`, reloaded after each save), loads
  one into the form (`setup-load`) and diffs two setups (`setup-diff-a`,
  `setup-diff-b`, table `setup-diff` with label, unit, A, B and Δ (B − A),
  changed rows marked `is-changed`, summary `setup-diff-summary`).
- Results workspace: the viewport shows `compare-panel`. The user ticks 2 to
  10 terminal runs of one study (`compare-select-<run_id>`) and presses
  `compare-run` (`GET /api/compare`). `compare-table` lists every metric with
  unit, one value per run and the delta from the first (`—` for null), the
  primary metric in bold, and a caption with the Level-0 claim level;
  `compare-parameters` lists the parameters that differ. Telemetry of the
  compared completed runs is overlaid in `compare-overlay` (one path per
  run, `compare-channel` select, colour legend, axis ranges with units).
  Compare and telemetry errors appear in `compare-error` /
  `compare-overlay-error` and the Console.

## Files changed

- `ui/src/setups/diff.ts`, `ui/src/setups/SetupsPanel.tsx` (new).
- `ui/src/results/overlay.ts`, `ui/src/results/ComparePanel.tsx` (new).
- `ui/src/shell/Shell.tsx` (setup and compare clients, setup state, save
  and load handlers, viewport content for the Setup and Results workspaces).
- `ui/src/App.tsx` (client picks `createSetup`, `listSetups`,
  `compareRuns`).
- `ui/src/api/types.ts` (`CompareResult` values may be null; optional
  `study_id`, `claim_level`, `primary_metric`, `run_ids`, `statuses`,
  `parameters`).
- `ui/src/shell/shell.css` (panel and table styles).
- Tests (new): `ui/src/setups/diff.test.ts`,
  `ui/src/setups/SetupsShell.test.tsx`, `ui/src/results/overlay.test.ts`,
  `ui/src/results/ComparePanel.test.tsx`.

## Who did it

Codex wrote the implementation and the tests from
`artifacts/codex318_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-074306.log`). Claude specified and
reviewed it, then fixed after review:

- The compare tables and the overlay took their columns from the live
  checkbox selection, so unticking a run after a comparison shifted the
  columns against the values. Columns now follow the compared run ids
  (`result.run_ids`, else the request ids). Added the regression test
  "keeps the compared columns when the ticks change afterwards".
- An empty "Changed parameters" table was rendered when no parameter
  differed; it is now hidden.
- A stale comparison could clear the loading flag of a newer one; only the
  latest request does that now.
- Dense one-line JSX split into a `RowsTable` component and readable lines;
  a duplicate `.fu-num` CSS rule and an ESLint directive (no ESLint in the
  project) removed.
- The save test now checks that the list reloads and shows the new setup.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | built; Vite chunk-size warning (> 500 kB, three.js), as in Work 317 |
| `npm --prefix ui run test` | 0 | `Test Files 24 passed (24)`, `Tests 82 passed (82)` (67 before, 15 new) |
| `mv ui/node_modules artifacts/ui-node_modules-parked`, `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`, move back | 0 | Gate 1 pass; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | Gate 3 `Ran 14 tests`, `OK` |

Gate 5 (Playwright) was not run; it is Work 321 (plan row "318").
`ui/node_modules` was parked because of the open 312 problem report.

## Limitations

- Setups are listed and loaded only for the selected study; no rename or
  delete (the API has none).
- The overlay plots one channel against time; runs with different time step
  counts share one time axis, with no lap alignment.
- Comparisons are Level-0 model output, not validated results.
- The real browser layout at 1280×800 is not yet checked (Gate 5).

## Follow-up

Work 319 (plan row "316"): sweep panel and heatmap of the primary metric.
