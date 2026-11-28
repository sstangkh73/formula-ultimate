# Work 316 Result: Circuit Workspace with Catalogue Cards and a 2D Track Map

Thai companion: `2026-11-29_316_workbench-circuit-track-map-result.th.md`

Status: Completed

Plan: `2026-11-29_316_workbench-circuit-track-map-plan.md`

## What changed

- `ui/src/circuit/geometry.ts` (new): `boundsOf`, `makeProjection` (one
  px/m scale for both axes, centred, y flipped, zero span treated as 1 m),
  `polylinePath`, `speedSegments` (a pair is drawn only when both points and
  the start speed are finite; null/NaN breaks the path, no interpolation),
  `speedColour` (3-stop sequential scale `#2b5c8a` → `#69b7ff` →
  `#f3bd54`), `finiteRange`.
- `ui/src/circuit/TrackMap.tsx` (new): `<svg data-testid="track-map">`
  with the corridor centreline (`track-centreline`, `Z` when closed), start
  marker, car path segments (`car-path-segment`) coloured by `speed_mps`,
  speed legend with min/max in m/s, a scale bar in metres that stays 60–200
  px at the current zoom, and the corridor `claim_level` plus id
  (`track-claim`). Without a car path it says
  "No corridor_lap run on this corridor yet".
- `ui/src/circuit/CircuitCatalogue.tsx` (new): corridor toggle buttons
  (`corridor-option-<id>`, `aria-pressed`, length in m, closed/open) and
  circuit cards (`circuit-card`: name, country, lap length in m, laps,
  turns, "no centreline" tag) with the note that laps run only on synthetic
  corridors. Loading and `role="alert"` errors.
- `ui/src/shell/Viewport.tsx`: optional `content` and `className`; without
  them it renders exactly as before.
- `ui/src/shell/Shell.tsx`: optional `catalogueClient`; catalogues load once
  on the first entry to the Circuit workspace; errors go to the catalogue
  and the Console (`Catalogue error: ...`); a completed `corridor_lap`
  result run selects its `replay.corridor_id`; the car telemetry is passed
  only when it belongs to that run and the shown corridor.
- `ui/src/App.tsx`: client type gains `listCircuits`, `listCorridors`;
  passed as `catalogueClient`.
- `ui/src/api/types.ts`: optional `Circuit` fields `country`, `turns`,
  `has_centreline`; `Corridor` fields `length_m`, `claim_level` (type only;
  Codex edited it despite the spec, accepted because it is type-only).
- `ui/src/shell/shell.css`: circuit view flex row, 220 px catalogue column,
  view cube shifted left of the column in the Circuit workspace.
- Tests (new): `ui/src/circuit/geometry.test.ts`,
  `ui/src/circuit/TrackMap.test.tsx`, `ui/src/circuit/CircuitShell.test.tsx`
  (12 tests; UI total 57).

## Who did it

- Codex wrote the implementation and tests from `artifacts/codex316_task.md`
  (log `auto-loop-workbench/.loop/codex/20261129-063005.log`). Its vitest
  could not spawn (`EPERM`); its tsc and build passed.
- Claude specified, reviewed with `git diff`, and fixed after review
  (`artifacts/trackmap_patch.py`): the scale bar ignored the view zoom and
  fell back to 10 m, drawing 380 px beyond the 800 px viewBox (now scaled by
  the zoom, candidates 0.1 m–5 km, regression test at zoom 0.2/1/8); the
  no-speed fallback path joined points across null samples (now drawn as
  segments that break); the legend overlapped the "View:" label (moved
  down); two Codex assertions were wrong (`'B'` in a button text without it;
  `getByText` on a split text node). Two new tests added by Claude.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run test` (first, Codex code) | 1 | `2 failed \| 53 passed` (the wrong assertions above) |
| `npm --prefix ui run test` (after fixes) | 0 | `Tests 57 passed (57)` |
| `npm --prefix ui run build` | 0 | `built in 574ms` |
| `mv ui/node_modules artifacts/ui-node_modules-parked` then `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm --prefix ui run build && npm --prefix ui run test` (Gate 4, node_modules restored) | 0 | `Tests 57 passed (57)` |

Gate 5 (Playwright e2e) not run; it belongs to Work 321 (plan row "318").

## Limitations

- Corridors are synthetic Level-0 geometry; the real circuit catalogue has
  no centreline, so real circuits appear only as cards.
- Speed is the model's per-step spatial distance divided by the time step,
  shown as is; the colour scale is relative to the run's own min/max.
- Not checked in a real browser in this item (no Playwright run); the 1280
  px no-overflow rule is met by layout design (fixed 220 px column,
  `min-width: 0` map) and is checked by Gate 5 later.

## Follow-up

- Next: Work 317, plan row "314": 3D viewport (three.js, exact version
  installed by Claude) with view cube and nav bar; timeline replay moves the
  car.
