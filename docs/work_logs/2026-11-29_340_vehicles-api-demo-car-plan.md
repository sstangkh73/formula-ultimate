# Work 340 plan: vehicles API and demo car (plan row 8c)

Thai companion: `2026-11-29_340_vehicles-api-demo-car-plan.th.md`

Status: Completed (see `2026-11-29_340_vehicles-api-demo-car-result.md`)

## Objective

Build plan row 8c of `docs/plans/workbench_ui_v1/PLAN.md`: a persisted
vehicle store, the vehicles API from `auto-loop-workbench/GOAL.md` section
"Vehicle models", `vehicle_id` on runs, the built-in `demo_vehicle` with
synthetic generic values and a procedurally generated low-poly `.glb`
(car body plus four wheels, original geometry), and assistant tools for every
new route.

## Scope and planned files

- New `src/formula_ultimate/workbench/vehicles.py`: `VehicleStore` under
  `<data_dir>/vehicles/`, vehicle-file validation (`VehicleValidationError`
  naming the field), `.glb` header validation, demo vehicle record,
  `vehicle_sha256`.
- New `src/formula_ultimate/workbench/demo_model.py`: deterministic
  pure-Python builder of the demo `.glb` (binary glTF 2.0, one mesh per part,
  at most 2 MB).
- New `scripts/make_demo_vehicle_glb.py`: writes the demo `.glb` to a path
  (default under `artifacts/`) so the model is "made by a project script".
- `src/formula_ultimate/workbench/runs.py`: `submit(..., vehicle=None)`,
  vehicle parameters as the base, `vehicle_id`/`vehicle_name` on records
  (null without a vehicle) and in `list()`.
- `src/formula_ultimate/workbench/app.py`: the seven vehicle routes and
  `vehicle_id` handling in `POST /api/runs` (404 unknown, 422 naming
  `vehicle_id` on a study mismatch).
- `src/formula_ultimate/workbench/tools.py`: tools for the vehicle routes;
  `start_run` accepts `vehicle_id`.
- New `tests/test_workbench_vehicles_store.py` (skips without FastAPI).

## Validation

1. `python -m unittest tests.test_workbench_vehicles_store`
2. `python -m unittest discover -s auto-loop-workbench/acceptance -p "test_workbench_vehicles.py"`
   and `-p "test_workbench_ai_tools.py"` (both must pass).
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. Full `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.
   Gate 5 `vehicle.spec.ts` is expected to fail until row 8d.

## Success criteria

The whole vehicle acceptance suite and the AI tools suite pass; Gates 1-3
pass; existing runs tests unchanged and green.

## Risks

- The demo `.glb` must be valid glTF 2.0 with a mesh; checked by parsing in
  tests (header, JSON chunk, BIN chunk alignment, accessor bounds).
- Raw-body upload route is async; the tool calls the store directly while
  naming the route in `api`.
- Demo vehicle runs take several seconds each; acceptance has a 300 s limit.

## Non-goals

- No UI (row 8d), no guide (row 8e).
- The 3D model never changes a result. No real car, team or brand values.
- No change to physics models.
