# Work 340 result: vehicles API and demo car (plan row 8c)

Thai companion: `2026-11-29_340_vehicles-api-demo-car-result.th.md`

Plan: `2026-11-29_340_vehicles-api-demo-car-plan.md`

Status: Completed

## Files changed

- New `src/formula_ultimate/workbench/vehicles.py`: `VehicleStore`
  (`<data_dir>/vehicles/<id>/vehicle.json` and `model.glb`, thread lock,
  model SHA-256 computed once on load and on upload), `validate_vehicle_file`
  (error message starts with the field name), `validate_glb` (header, version
  2, length, first chunk JSON, 25 MiB limit; messages start with `glb:`),
  `vehicle_sha256`, built-in `DEMO_VEHICLE` (validated through
  `resolve_parameters`), `BuiltinVehicleError`.
- New `src/formula_ultimate/workbench/demo_model.py`:
  `build_demo_vehicle_glb()`, a deterministic pure-Python binary glTF 2.0
  low-poly open-wheel car (chassis, nose, cockpit, front and rear wing, four
  16-segment wheels; 9 meshes, 2 materials, flat normals, 29 520 bytes) and a
  `--output` CLI.
- New `scripts/make_demo_vehicle_glb.py`: writes the demo `.glb`
  (default `artifacts/demo_vehicle.glb`).
- `src/formula_ultimate/workbench/runs.py`: `submit(..., vehicle=None)`;
  records carry `vehicle_id` and `vehicle_name` (null without a vehicle, also
  for old reloaded records); `replay` carries `vehicle_id` and
  `vehicle_sha256` when a vehicle is used; `list()` includes both fields.
  `result_sha256` is unchanged.
- `src/formula_ultimate/workbench/app.py`: `GET/POST /api/vehicles`,
  `GET /api/vehicles/{id}`, `GET .../export`, `PUT/GET .../model`,
  `DELETE /api/vehicles/{id}`; `POST /api/runs` takes `vehicle_id` (vehicle
  parameters are the base, request parameters override; 404 unknown vehicle;
  422 naming `vehicle_id` on a study mismatch).
- `src/formula_ultimate/workbench/tools.py`: seven vehicle tools
  (`list_vehicles`, `get_vehicle`, `import_vehicle`, `export_vehicle`,
  `delete_vehicle`, `get_vehicle_model_info` (size and hash, never bytes),
  `upload_vehicle_model` (base64)); `start_run` accepts `vehicle_id`.
- New `tests/test_workbench_vehicles_store.py` (18 tests, skip without
  FastAPI/httpx).

## Decisions

- The demo `.glb` is generated in memory at first use instead of being
  committed as a binary; the script writes the same bytes for inspection.
- Vehicle files reject unknown top-level keys (naming the key) so a typo such
  as `paramters` is not silently ignored.
- The 3D model never enters `result_sha256`; the vehicle id and hash are
  recorded in `replay` for deterministic replay.
- Demo vehicle values are synthetic and generic (750 kg, CdA 1.1 m^2,
  ClA 3.0 m^2, mu 1.6, 400 kW, 50 L fuel, 10 laps).

## Review

Codex wrote the first implementation (`artifacts/codex340_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-235218.log`). Claude's review found:
(1) a geometry bug: the box faces formed bow-ties (two overlapping triangles
per face, half of each face missing, mixed winding); (2) a run with a vehicle
and no `parameters` key used the study defaults instead of the vehicle's
values; (3) no locking, the model re-read and re-hashed on every `get`,
shared parameter dicts; (4) `;`-joined one-line code and thin tests writing
into the repository. Codex fixed all of them from `artifacts/codex340_fix.md`
(log `auto-loop-workbench/.loop/codex/20261130-000049.log`). Claude then
removed a duplicate hash function body and a redundant lookup, and proved the
new geometry test fails on the first-pass `_box`
(`python artifacts/prove340.py` → `AssertionError: -1.0 != 1.0`,
`OLD_BOX_FAILS`). These defects were never committed, so no problem report.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_vehicles_store` | 0 | `Ran 18 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p "test_workbench_vehicles.py"` | 0 | `Ran 22 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p "test_workbench_ai_tools.py"` | 0 | `Ran 7 tests`, `OK` |
| `python -m unittest tests.test_workbench_vehicles_store tests.test_workbench_runs tests.test_workbench_chat tests.test_workbench_aero_lap_study` | 0 | `Ran 60 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (`artifacts/verify340.txt`) | 5 | Gate 1 PASS; Gate 2 `Ran 1369 tests` `OK (skipped=11)`; Gate 3 `Ran 45 tests` `OK`; Gate 4 build OK, `Tests 121 passed (121)`; Gate 5 `7 passed`, `2 failed` (both `vehicle.spec.ts`: no `vehicle-select` / `vehicle-import-file` yet, plan row 8d) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | after the docs: Gate 1 PASS; Gate 2 `Ran 1369 tests` `OK (skipped=11)` |

## Limitations

- Level-0 only: vehicle values are synthetic; the model and circuit are not a
  real car or track. The 3D model is display only.
- `validate_glb` checks the GLB container header and first chunk type only,
  not the full glTF schema of an uploaded file.
- The vehicle UI (row 8d) and the guide (row 8e) are not built, so Gate 5
  fails the two vehicle e2e tests.

## Follow-up

- Work 341, plan row 8d: vehicle UI in the Setup workspace (`vehicle-select`,
  `vehicle-name`, `vehicle-3d` with `GLTFLoader` from the installed `three`,
  `vehicle-import-file`, `vehicle-model-file`, `vehicle-export`), runs send
  `vehicle_id`, track map for `aero_lap_race` runs.
