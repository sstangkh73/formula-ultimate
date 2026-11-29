# Work 317 Plan: 3D Viewport with View Cube and Navigation Bar, and Timeline Replay

Thai companion: `2026-11-29_317_workbench-3d-viewport-timeline-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 3, row "314"
(3D viewport (three.js) with view cube and navigation bar; timeline replay
moves the car). Work numbers are shifted by three, so this row takes 317.

## Objective

- The Circuit workspace gets a `2D map` / `3D view` toggle (buttons,
  `view-mode-2d`, `view-mode-3d`). The 3D view (`track-view-3d`, a
  `<canvas>` drawn by three.js `WebGLRenderer`) shows the corridor
  centreline, the `corridor_lap` car path coloured by `speed_mps` (null
  samples break the path), a ground grid in metres and a car marker.
- The view cube (TOP / FRONT / RIGHT) and the navigation bar (pan, zoom in,
  zoom out, fit) drive the 3D camera. The view face is lifted out of
  `Viewport` into `Shell` so both views share it.
- If WebGL cannot start, the 3D view shows a visible message with the error
  (`view3d-unavailable`) and logs it to the Console; it never fails silently.
- The `Timeline` becomes real: when the result run has telemetry, play /
  pause, step back / forward and the range slider move one sample index over
  `time_s`, and the label shows `t = <time_s[index]> s`. With no telemetry
  the controls stay disabled. The index resets to 0 when the result run
  changes; playback stops at the last sample.
- The car marker (`car-marker`) sits at `x_m[index]`, `y_m[index]` on both
  the 2D track map and the 3D view; it is hidden when that sample is null or
  non-finite (never interpolated).

## Scope and planned files

- Claude: install `three@0.187.0` and `@types/three@0.187.0` (exact,
  lockfile committed), spec, review, docs, commit.
- Codex writes: `ui/src/viewport3d/` (pure scene helpers: camera pose per
  face, zoom and pan; path segment positions and colours; `TrackView3D.tsx`
  with an injectable renderer factory for tests; tests), `ui/src/shell/Timeline.tsx`,
  `ui/src/shell/Viewport.tsx` (optional controlled view face),
  `ui/src/shell/Shell.tsx` (view mode, view face, timeline index),
  `ui/src/circuit/TrackMap.tsx` (car marker), `ui/src/shell/shell.css`, new
  test files.
- No API or physics change.

## Validation

- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0; existing
  test files unchanged.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass. Vitest covers: camera pose for each face looks at the track
centre with the right up vector; zoom and fit change camera distance; path
segments break on null; the 3D view shows the unavailable message when the
renderer factory throws; the timeline is disabled without telemetry, steps,
scrubs, plays to the end and stops; the car marker follows the index and is
hidden on a null sample.

## Risks

- jsdom has no WebGL: tests inject a fake renderer factory; the real
  renderer is used only in the browser.
- Bundle size grows by three.js (~600 kB); Vite may warn about chunk size.
  A warning is accepted; a build failure is not.
- `Shell.test.tsx` reads the first `g` in the default Simulate viewport:
  the default viewport stays unchanged; 3D lives in the Circuit workspace.
- Horizontal overflow at 1280×800: the canvas follows its container size.

## Non-goals

Moving the telemetry chart cursor from the timeline, a 3D car model or
elevation data, real-circuit geometry, any API or physics change.
