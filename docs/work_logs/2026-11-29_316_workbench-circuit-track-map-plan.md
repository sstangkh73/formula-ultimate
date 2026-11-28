# Work 316 Plan: Circuit Workspace with Catalogue Cards and a 2D Track Map

Thai companion: `2026-11-29_316_workbench-circuit-track-map-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 3, row "313"
(Circuit workspace: catalogue cards and a 2D track map from corridor
polylines with the car's path coloured by speed). Work numbers are shifted
by three, so this row takes 316.

## Objective

When the user opens the Circuit workspace, the viewport shows:

- A 2D `track-map` (an `<svg>` containing a `path`) of a synthetic corridor
  centreline from `GET /api/corridors` (`points` as `[x_m, y_m]`), with
  equal x/y scaling, y pointing up, a scale label in metres and the corridor
  claim level ("Level-0 synthetic corridor; not real-circuit geometry").
- When the last terminal run is a completed `corridor_lap` run, its car path
  (`x_m`, `y_m` telemetry) drawn over the corridor, segment colour mapped
  from `speed_mps` on a sequential scale, with a legend showing the minimum
  and maximum speed in m/s. The corridor shown is the run's
  `replay.corridor_id`. Null or non-finite samples break the path; they are
  never interpolated.
- Corridor toggle buttons (no `<select>`, see Risks) to view any corridor.
- A catalogue column of circuit cards from `GET /api/circuits` (name,
  country, `lap_length_m` in m, `race_laps`, and the honest note that the
  catalogue has no centreline geometry, so closed-loop laps run only on
  synthetic corridors).
- Loading and fetch errors shown in the viewport and logged to the Console.

The view cube and nav bar stay; zoom/pan/fit apply to the track map.

## Scope and planned files

- Codex writes: `ui/src/circuit/` (geometry helpers: bounds, projection,
  path string, speed colour segments; `TrackMap.tsx`; `CircuitCatalogue.tsx`;
  tests), changes to `ui/src/shell/Viewport.tsx` (optional circuit content),
  `ui/src/shell/Shell.tsx` (lazy catalogue loading on first entry to the
  Circuit workspace, selected corridor), `ui/src/App.tsx` (client type),
  `ui/src/shell/shell.css`.
- Claude: spec, review, docs, commit.
- No new packages. No API or physics change.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0, existing
  test files unchanged.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass. Vitest covers: projection keeps aspect and flips y; the
path string of a polyline; speed colour segments break on null; the track
map renders an svg with a corridor path and car path segments; the
legend shows min/max m/s; catalogue cards show length with unit; entering
the Circuit workspace loads catalogues once and shows a fetch error.

## Risks

- `App.test.tsx` counts exactly two `<option>` elements: corridor choice
  uses buttons.
- Horizontal overflow at 1280×800: catalogue column has a fixed width and
  the map shrinks (`min-width: 0`).
- Existing `Shell.test.tsx` reads the first `g` in the viewport in the
  default workspace: the default (Simulate) viewport stays unchanged.
- A speed scale could read as validated: the legend and the map label say
  Level-0 synthetic.

## Non-goals

3D view and timeline replay (Work 317), real-circuit geometry, any API or
physics change.
