# Work 341 result: vehicle UI in the Setup workspace (plan row 8d)

Status: Completed

Thai companion: `2026-11-30_341_vehicle-ui-result.th.md`

Plan: `2026-11-30_341_vehicle-ui-plan.md`

## Files changed

- `ui/src/api/types.ts`: `Vehicle` and `VehicleFile` types.
- `ui/src/api/client.ts`: `listVehicles`, `getVehicle`, `createVehicle`,
  `exportVehicle`, `uploadVehicleModel` (raw body,
  `Content-Type: model/gltf-binary`), `getVehicleModel` (ArrayBuffer, same
  `ApiError` on failure); `createRun` accepts `vehicle_id`.
- `ui/src/run/useRunManager.ts`: `start(studyId, parameters, seed, vehicleId?)`
  sends `vehicle_id` only when given.
- `ui/src/App.tsx`: passes the client as `vehicleClient`.
- `ui/src/shell/Shell.tsx`: vehicle state and loading on first Setup visit;
  selecting a vehicle selects `aero_lap_race` and fills the form with the
  vehicle values (also through the study-change form reset); choosing another
  study deselects the vehicle; runs and assistant suggestion runs send
  `vehicle_id` while the study matches; import, model upload and export
  handlers; Setup viewport = 3D vehicle view plus a side column with the
  vehicle panel and the existing setups panel; Simulate viewport shows
  `track-map` for a completed `aero_lap_race` run.
- `ui/src/shell/shell.css`: Setup view, vehicle view and vehicle panel styles.
- New `ui/src/vehicles/vehicleDraft.ts` (`vehicleDraft`, `exportFileName`,
  `circuitFromTelemetry`, `readJsonFile`), `VehiclePanel.tsx`,
  `VehicleView3D.tsx` (three.js `GLTFLoader.parse` from the installed
  `three` 0.187.0, box-and-wheels placeholder, error alert, camera framed on
  the model bounding box, "3D model is display only" overlay).
- New tests: `ui/src/api/vehicleClient.test.ts` (2),
  `ui/src/vehicles/vehicleDraft.test.ts`, `VehicleView3D.test.tsx`,
  `VehicleShell.test.tsx` (3).

## Who did the work

- Codex wrote the whole implementation and the tests from
  `artifacts/codex341_task.md` (log
  `auto-loop-workbench/.loop/codex/20261130-010247.log`). Its sandbox could
  not run npm, so it ran no tests. It also edited this work item's plan
  status to `Stopped` and wrote result files; Claude replaced both.
- Claude reviewed the diff and changed: the 3D camera was fixed at
  (5, 3.5, 5); it is now framed on the bounding box of the model or
  placeholder (`frameCamera` in `VehicleView3D.tsx`), as the spec asked.
  The fake fetch in `vehicleClient.test.ts` returned the binary GET body for
  the PUT upload too (`SyntaxError: "" is not valid JSON`); it now checks the
  method.

## Decisions

- The circuit drawn for `aero_lap_race` runs comes from the run's own
  telemetry `x_m`/`y_m` (the synthetic circuit has no corridor record).
- A vehicle stays selected only while its study is selected, so a run never
  sends a mismatched `vehicle_id` (server would answer 422).
- Sweeps and the optimizer do not send `vehicle_id` (not in the contract);
  they use the form values, which already hold the vehicle values.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui test` | 0 | `Test Files 38 passed (38)`, `Tests 130 passed (130)` (run twice) |
| `npm --prefix ui run build` | 0 | `built in 867ms` (chunk-size warning only) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 0 | Gate 1 PASS; Gate 2 `Ran 1369 tests` `OK (skipped=11)`; Gate 3 `Ran 45 tests` `OK`; Gate 4 `130 passed`; Gate 5 `9 passed (48.1s)`; `ALL GATES PASSED` |

The full verify includes Gates 1 and 2 on the same tree, so it stands in for
a separate `-RegressionOnly` run.

## Limitations

- The 3D view is display only; it is not checked visually beyond the e2e
  size check and a fake-renderer unit test.
- `GLTFLoader` is bundled into the main chunk (chunk-size warning).
- All vehicle results remain Level-0 synthetic.

## Follow-up

Work 342, plan row 8e: "Bring your own car" guide section in
`docs/workbench/USER_GUIDE.md` and `.th.md`.
