# Work 319 Plan: Sweep Panel and Primary-Metric Heatmap

Thai companion: `2026-11-29_319_workbench-sweep-panel-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 4, row "316" (sweep
panel and heatmap of the primary metric). Work numbers are shifted by three,
so this row takes 319.

## Objective

- Simulate workspace: the property panel shows a sweep section
  (`sweep-panel`) under the run bar. The user picks 1 or 2 axes
  (`sweep-dimensions`); for each axis a parameter (`sweep-axis-<i>-param`),
  a minimum (`sweep-axis-<i>-min`), a maximum (`sweep-axis-<i>-max`) and a
  point count (`sweep-axis-<i>-steps`), each with its SI unit. Defaults: the
  first study parameter (second one for axis 2), a range of ±20 % around the
  current form value clamped to the study bounds, 5 points (1D) or 4×4 (2D).
  Inputs are validated against the study bounds, min < max, 2..20 points per
  axis and at most 400 grid points; errors are shown inline and disable
  `sweep-start`. The base parameters are the current valid form values and
  the seed.
- `sweep-start` posts `POST /api/sweeps` and polls `GET /api/sweeps/{id}`
  until `completed`. The viewport of the Simulate workspace then shows the
  sweep result (`sweep-result`) as soon as the sweep is created: status and
  progress (terminal points / total), the metric name and unit, the Level-0
  claim level, and
  - 1D: an SVG line chart (`sweep-line`) of `metric_value` against the axis
    value, with missing or failed points shown as gaps and marked;
  - 2D: an SVG heatmap (`sweep-heatmap`) with one `rect` per grid cell
    (`sweep-cell`), coloured by `metric_value` with a legend in the metric
    unit, failed or null cells drawn as hatched/grey "no value" cells.
  The best point from the API (`best`) is highlighted and listed with its
  parameters. A `sweep-close` button returns to the default viewport. API
  and poll errors are shown in the result and the Console, never hidden.
- The Simulate ribbon commands "1D sweep" and "2D sweep" switch the axis
  count.

## Scope and planned files

- Codex writes: `ui/src/sweep/` (`grid.ts` pure helpers: linspace, default
  axis, validation, grid layout and colour scale; `SweepPanel.tsx`;
  `SweepResult.tsx`), wiring in `ui/src/shell/Shell.tsx`,
  `ui/src/shell/PropertyPanel.tsx` (optional extra content slot),
  `ui/src/shell/workspaces.ts` / `Ribbon.tsx` (sweep actions),
  `ui/src/App.tsx` (client methods), `ui/src/shell/shell.css`, new test files.
- Claude: spec, review, docs, commit. No dependency, API or physics change.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0;
  existing test files unchanged.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass. Vitest covers: linspace and default axes inside bounds;
validation errors (bounds, min ≥ max, steps, grid > 400) disable start; start
posts the expected body (base parameters, axes, seed); `sweep-result` appears
and polls to completion; the 1D line and the 2D heatmap draw one mark per
point, with null/failed points shown as gaps or "no value" cells; the best
point is highlighted; API errors are visible.

## Risks

- A sweep queues many runs on the two-worker run pool, which delays later
  runs and the e2e optimizer; the 1D default stays at 5 points.
- The sweep's runs are not added to the UI run history (they are API runs);
  this is stated in the panel.

## Non-goals

Choosing the metric (the API sweeps the primary metric only), cancelling a
sweep (no API), sweep history lists, exporting, any API or physics change.
