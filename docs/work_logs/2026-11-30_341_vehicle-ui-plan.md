# Work 341 plan: vehicle UI in the Setup workspace (plan row 8d)

Status: Completed

Thai companion: `2026-11-30_341_vehicle-ui-plan.th.md`

## Objective

Let a user pick, import, export and view a vehicle in the Setup workspace,
upload a `.glb` 3D model for it, and run `aero_lap_race` with that vehicle,
as required by `auto-loop-workbench/GOAL.md` section "Vehicle UI" and
`auto-loop-workbench/acceptance/e2e/vehicle.spec.ts` (Gate 5).

## Scope

- API client: `listVehicles`, `getVehicle`, `createVehicle`,
  `exportVehicle`, `uploadVehicleModel` (raw `.glb` body), `getVehicleModel`
  (ArrayBuffer); `createRun` accepts an optional `vehicle_id`.
- `Vehicle` type in `ui/src/api/types.ts`.
- New `ui/src/vehicles/` module: `VehiclePanel.tsx` (select, name, import,
  model upload, export, errors), `VehicleView3D.tsx` (canvas `vehicle-3d`,
  three.js `GLTFLoader.parse` from the installed `three` 0.187.0, simple box
  placeholder when the vehicle has no model), pure helpers with tests.
- `Shell.tsx`: vehicle state; selecting a vehicle selects study
  `aero_lap_race` and fills the parameter form with the vehicle values; a run
  sends `vehicle_id` only while the selected study equals the vehicle's study;
  `track-map` shown in Simulate for a completed `aero_lap_race` run (circuit
  path built from telemetry `x_m`/`y_m`).
- `useRunManager.start` accepts an optional `vehicle_id`.
- Vitest tests for the new behaviour.

## Planned files

`ui/src/api/client.ts`, `ui/src/api/types.ts`, `ui/src/App.tsx`,
`ui/src/run/useRunManager.ts`, `ui/src/shell/Shell.tsx`,
`ui/src/shell/shell.css`, new `ui/src/vehicles/*` (code and tests), new
`ui/src/run/*`/`ui/src/shell/*` test files if needed, work logs and progress.

## Validation

1. `npm --prefix ui test` and `npm --prefix ui run build`.
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
3. Full `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (UI change):
   Gate 5 must include both `vehicle.spec.ts` tests passing.

## Success criteria

All Vitest tests pass, the build passes, Gates 1-5 pass.

## Risks

- The parameter form resets on study change; the vehicle values must survive
  the reset (handled by using the vehicle values in the reset when the vehicle
  belongs to the new study).
- WebGL in headless Chromium: the existing 3D view already renders there.
- A model run must not change results: the `.glb` is display only.

## Non-goals

No new npm package, no server or physics change, no guide text (row 8e).
