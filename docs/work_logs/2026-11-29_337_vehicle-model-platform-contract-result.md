# Work 337 Result: contract for loadable vehicle models with downforce and fuel

Plan: `2026-11-29_337_vehicle-model-platform-contract-plan.md`

Status: Completed

Owner-session work item. Claude wrote the contract and the acceptance tests;
no feature code. The loop builds Phase 8 next (Codex writes, Claude reviews).

## Files changed

- `docs/plans/workbench_ui_v1/PLAN.md` and `.th.md`: Phase 8, rows 8a-8e and
  its rules; the non-goal on physics now names the one allowed new model.
- `auto-loop-workbench/GOAL.md` and `.th.md`: the physics exception sentence
  and section "Vehicle models" (physics functions and equations, study
  `aero_lap_race`, vehicle file, demo vehicle, vehicles API, vehicle UI test
  ids).
- `auto-loop-workbench/acceptance/test_workbench_vehicles.py` (new): 4
  closed-form physics tests and 18 API tests.
- `auto-loop-workbench/acceptance/e2e/vehicle.spec.ts` (new): demo vehicle in
  3D plus a less-downforce run; import, `.glb` upload and export.
- `auto-loop-workbench/progress.md` and `.th.md`: owner-session note.
- This plan and result (EN/TH).

## Decisions

- The owner chose: vehicle file plus 3D model; a new lap model with
  downforce; fuel in litres; Codex builds it through the loop.
- The physics contract fixes the equations (corner limit, power and
  traction limit, braking, fuel energy and mass) so the closed-form tests are
  exact, and leaves the circuit layout and demo values to the loop.
- Tests derived from the demo run (fuel per lap) instead of fixed numbers, so
  an honest model with different demo values still passes.
- The 3D model is display only and must be original geometry from a project
  script; vehicle values are synthetic and generic.

## Validation

- `python -m unittest auto-loop-workbench/acceptance/test_workbench_vehicles.py`
  -> `Ran 22 tests`; the 4 physics tests error with the missing module
  `formula_ultimate.physics.aero_lap`, and the 18 API tests fail with
  `unknown study: aero_lap_race` or `404 Not Found`. The first run showed a
  test bug (`TypeError: Object of type TextTestResult is not JSON serializable`,
  the helper named `run` hid `TestCase.run`); renamed to `start` before this
  run.
- `npx playwright test --config e2e-acceptance/playwright.config.ts --list`
  -> `Total: 9 tests in 4 files`, including both `vehicle.spec.ts` tests.
- `python -m unittest auto-loop-workbench/acceptance/test_workbench_api.py auto-loop-workbench/acceptance/test_workbench_ai_tools.py auto-loop-workbench/acceptance/test_workbench_handin.py`
  -> `Ran 23 tests`, `OK`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  -> exit 0 (regression gates 1-2 passed).

## Limitations

- The physics contract has not been checked against a running implementation
  yet; if an honest model cannot meet a test, the loop must report it in a
  problem report instead of weakening the test, and the owner decides.
- Gate 5 uses port 8765; a workbench app left open on that port makes Gate 5
  fail when the loop reaches it.

## Follow-up

Run the loop for Phase 8.
