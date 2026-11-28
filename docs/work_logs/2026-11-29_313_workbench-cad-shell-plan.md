# Work 313 Plan: CAD Layout Shell

Thai companion: `2026-11-29_313_workbench-cad-shell-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 2, row "310" (CAD
layout). Work numbers are shifted by three, so this row takes 313.

## Objective

Replace the placeholder `App` with the parametric-CAD layout pattern: app
menu, quick-access bar, workspace switcher (Setup, Circuit, Simulate,
Results, AI Tune), a ribbon whose command groups change with the workspace,
a browser tree, a central viewport (svg) with a view cube and navigation
bar, a property panel, a bottom panel with the Telemetry, Residuals, Console
and Replay tabs, a timeline and a status bar, with resizable splitters and
keyboard shortcuts. The existing study select and claim badge keep working.

## Scope

- Claude installs `lucide-react@1.83.0` (exact) and commits the lockfile.
- Codex writes `ui/src/shell/*` (layout components, workspace and ribbon
  definitions, splitter, shortcut hook), the new `ui/src/App.tsx`,
  `ui/src/theme/theme.css` layout styles, and Vitest tests in a new file
  `ui/src/shell/Shell.test.tsx`. Existing `ui/src/App.test.tsx` may be kept
  passing as is.
- `data-testid`s from `GOAL.md` "UI contract", Shell bullet.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.
- Optional: start the server with the built UI and check the shell in Edge
  with a quick Playwright smoke test of the first e2e test (`CAD-style shell
  is complete`); recorded, not required.

## Success criteria

Gates 1–4 pass. Every shell `data-testid` renders; switching workspace
changes the ribbon text; body luminance below 0.2; no horizontal scroll at
1280×800 by construction (flex layout, `min-width: 0`, `overflow: hidden`).

## Risks

- Layout overflow at 1280 px; mitigated by fixed panel widths with
  minimums and no fixed total width.
- Shortcuts must not fire inside inputs.

## Non-goals

Schema-driven parameter form, run/stop logic, run history, charts, track
map, 3D (later items). Shortcuts `R`/`Esc` are wired to placeholder
callbacks only; real run/stop arrives in the next item. No physics change.
