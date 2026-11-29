# Work 318 Plan: Setups Save, Load and Diff, and Run Comparison with Deltas and Telemetry Overlay

Thai companion: `2026-11-29_318_workbench-setups-compare-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 4, row "315"
(setups save/load and diff, run comparison overlay with deltas). Work numbers
are shifted by three, so this row takes 318.

## Objective

- Setup workspace: the viewport shows a setups panel (`setups-panel`). The
  user types a name (`setup-name`) and saves the current form values of the
  selected study (`setup-save`, `POST /api/setups`); the button is disabled
  while the name is empty or the form has errors. Saved setups of the
  selected study are listed (`setup-item`, from `GET /api/setups`) with a
  load button (`setup-load`) that puts the setup's parameters into the form
  (draft and applied). Two selects (`setup-diff-a`, `setup-diff-b`) choose
  setups to diff; the diff table (`setup-diff`) lists each parameter with
  label, unit, both values and the delta, marking changed rows. API errors
  are shown, never hidden.
- Results workspace: the viewport shows a compare panel (`compare-panel`).
  The user ticks terminal runs of one study (`compare-select-<run_id>`;
  runs of another study than the first ticked one are disabled) and presses
  `compare-run` (enabled with 2 to 10 runs), which calls `GET /api/compare`.
  The table (`compare-table`) shows every metric with unit, one value per run
  and `delta_from_first`; null values show `—`. A channel select
  (`compare-channel`) and an SVG overlay (`compare-overlay`, one `path` per
  run that has telemetry) plot that channel against `time_s` for the
  compared runs. The Level-0 claim level is shown.

## Scope and planned files

- Codex writes: `ui/src/setups/diff.ts`, `ui/src/setups/SetupsPanel.tsx`,
  `ui/src/results/ComparePanel.tsx`, `ui/src/results/overlay.ts`,
  `ui/src/shell/Shell.tsx`, `ui/src/App.tsx`, `ui/src/api/types.ts`
  (nullable compare values), `ui/src/shell/shell.css`, new test files.
- Claude: spec, review, docs, commit. No dependency, API or physics change.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0;
  existing test files unchanged.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass. Vitest covers: parameter diff rows and deltas; save posts the
current values and refreshes the list; save disabled with an empty name or a
form error; load fills the form; the compare button needs 2+ runs of one
study; the table shows values, deltas and `—` for null; the overlay draws one
path per run; API errors are visible.

## Risks

- Loading a setup must not be undone by the Shell effect that resets the
  form when the study changes: only setups of the selected study are listed.
- Telemetry fetches for the overlay can be many; fetch only for compared
  runs, at most 10.

## Non-goals

Loading setups across studies, renaming or deleting setups (no API),
right-click context menus, exporting comparisons, any API or physics change.
