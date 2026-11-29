# Work 317 Result: 3D Viewport with View Cube and Navigation Bar, and Timeline Replay

Thai companion: `2026-11-29_317_workbench-3d-viewport-timeline-result.th.md`

Plan: `2026-11-29_317_workbench-3d-viewport-timeline-plan.md`
(`docs/plans/workbench_ui_v1/PLAN.md` Phase 3, row "314").

Status: Completed

## Files changed

- `ui/package.json`, `ui/package-lock.json`: `three` 0.187.0 (dependency)
  and `@types/three` 0.187.0 (dev dependency), exact versions, installed by
  Claude.
- `ui/src/viewport3d/scene.ts` (new): `cameraPose(face, bounds, zoom, panX)`
  for TOP / FRONT / RIGHT (world Z up, track in XY, 35° elevation for FRONT
  and RIGHT, distance `1.6 · span / zoom`, pan in nav-bar pixels mapped to
  metres along screen-right), `pathSegmentArrays` (line-segment positions
  and per-vertex speed colours; null or non-finite samples break the path,
  no interpolation), `carSample` (finite `x_m`/`y_m` at an index or `null`).
- `ui/src/viewport3d/TrackView3D.tsx` (new): `track-view-3d` canvas drawn by
  three.js `WebGLRenderer` (injectable `RendererFactory` for tests): metre
  grid, corridor centreline, speed-coloured car path, car marker. Scene built
  once per corridor/telemetry; marker and camera effects only move objects
  and re-render; ResizeObserver; geometries, materials and renderer disposed.
  A renderer failure shows `view3d-unavailable` with the error and calls
  `onError` once (logged to the Console). Overlay `track-3d-claim` names the
  Level-0 synthetic corridor.
- `ui/src/shell/Viewport.tsx`: optional controlled `view` / `onViewChange`;
  active cube face has `aria-pressed`.
- `ui/src/shell/Timeline.tsx`: real replay over `time_s`: play/pause
  (interval 50 ms, stride `ceil(n/200)`, stops at the last sample, restarts
  from 0), step back/forward (clamped), slider, `timeline-time` label
  `t = … s (sample i/n)`. Disabled without telemetry.
- `ui/src/shell/Shell.tsx`: view face, `2d`/`3d` view mode with
  `view-mode-2d` / `view-mode-3d` buttons in the Circuit workspace, timeline
  index (reset when the telemetry run changes) passed to both views;
  optional `createRenderer3D` prop. `ui/src/App.tsx` passes it through.
- `ui/src/circuit/TrackMap.tsx`: optional `timeIndex`, `car-marker` circle at
  the indexed sample, absent on a null sample.
- `ui/src/shell/shell.css`: 3D view, overlay, view-mode toolbar styles.
- New tests: `ui/src/viewport3d/scene.test.ts`,
  `ui/src/viewport3d/TrackView3D.test.tsx`,
  `ui/src/viewport3d/Shell3D.test.tsx`, `ui/src/shell/Timeline.test.tsx`,
  `ui/src/circuit/CarMarker.test.tsx` (10 tests).

## Who did what

- Codex wrote the implementation (`artifacts/codex317_task.md`, log
  `auto-loop-workbench/.loop/codex/20261129-070324.log`) and the review fixes
  with all tests (`artifacts/codex317_fix.md`, log
  `auto-loop-workbench/.loop/codex/20261129-070945.log`).
- Claude installed the packages, wrote the spec, reviewed with `git diff`
  and found: (1) the first pass wrote no test files at all (57 tests, the
  same as before); (2) `TrackView3D` rebuilt every geometry on each timeline
  tick (every 50 ms while playing); (3) `Math.min(...spread)` speed range
  instead of `finiteRange`. All three were fixed by Codex in the second pass.
  Claude ran all gates and wrote the docs.

## Decisions

- The 3D view lives in the Circuit workspace behind a 2D/3D toggle; the 2D
  map stays the default, so the existing Circuit and Simulate tests and the
  e2e `track-map` check are unaffected.
- Render on demand only (no animation loop) to keep idle CPU at zero.
- Track is flat (z = 0): there is no elevation data; the overlay says so.
- The timeline drives the car marker only; moving the telemetry chart
  cursor from the timeline is left for later (plan non-goal).
- The 800 kB bundle (217 kB gzip) triggers Vite's chunk-size warning; it is
  a warning, not a failure, and code splitting was not in scope.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built`, chunk-size warning (799.95 kB) |
| `npm --prefix ui run test` | 0 | `Test Files 20 passed (20)`, `Tests 67 passed (67)` |
| `mv ui/node_modules artifacts/ui-node_modules-parked` then `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 `PASS`; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)` |
| `mv artifacts/ui-node_modules-parked ui/node_modules` then `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` |
| Gate 4 again after restoring `ui/node_modules` | 0 | build OK, `Tests 67 passed (67)` |

Gate 5 (Playwright on Edge) not run; it belongs to plan row "318".

## Limitations

- WebGL rendering was not checked in a real browser in this item: Vitest
  runs in jsdom with a fake renderer. The real `WebGLRenderer` path and the
  visual result are first exercised by Gate 5 / the hand-in screenshots.
- The new test files are dense (several statements per line), unlike the
  older multi-line tests; behaviour is covered, style is not ideal.
- Level-0 only: the 3D path is the synthetic corridor lap; no real-circuit
  geometry, no elevation, no vehicle model geometry.
- The full `verify.ps1` still fails Gate 2 while `ui/node_modules` exists
  (open 312 report) and in the runner on the bridge test (open 308 report).

## Follow-up

- Next plan row "315" (Work 318): setups save/load and diff, run comparison
  overlay with deltas.
- Optionally link the telemetry chart cursor to the timeline index.
