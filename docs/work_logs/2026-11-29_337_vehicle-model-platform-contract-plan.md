# Work 337 Plan: contract for loadable vehicle models with downforce and fuel

Status: Completed

## Objective

The owner wants the workbench to be a platform: a user loads a ready-made
car (a vehicle file plus a 3D model), then experiments with it, for example
less downforce or more fuel, and compares the results. A demo car ships with
the app. This is a product feature, not a research presentation.

This work item is the owner-session part only: write the plan rows, the loop
goal amendment and the protected acceptance tests. The loop (Codex writes the
code, Claude reviews) builds the feature afterwards.

## Owner decisions (2026-11-29)

- Vehicle = a JSON vehicle file plus an optional binary glTF (`.glb`) 3D
  model. The 3D model is display only; it does not change any result.
- Downforce needs a new Level-0 lap model with corners. This is an explicit
  owner amendment to the "no physics change" rule: a new model file is added,
  existing models stay unchanged.
- Fuel is entered in litres and converted with a stated energy density and
  engine efficiency. Fuel mass is part of the vehicle mass.
- Codex writes the code through the loop.

## Scope

- `docs/plans/workbench_ui_v1/PLAN.md` and `.th.md`: Phase 8, rows 8a-8e.
- `auto-loop-workbench/GOAL.md` and `.th.md`: section "Vehicle models"
  (physics functions, `aero_lap_race` study, vehicles API, UI test ids).
- New protected acceptance tests:
  `auto-loop-workbench/acceptance/test_workbench_vehicles.py` and
  `auto-loop-workbench/acceptance/e2e/vehicle.spec.ts`.
- Progress note in `auto-loop-workbench/progress.md` and `.th.md`.

## Validation

- The new Python acceptance tests are collected and fail only because the
  feature is missing (import error or 404), not because of test bugs.
- The existing acceptance suite still passes:
  `python -m unittest auto-loop-workbench.acceptance.test_workbench_api` etc.
  are run through `python -m unittest discover -s auto-loop-workbench/acceptance`
  and only the new file fails.
- `npx tsc --noEmit` style check of the new spec is covered by Playwright
  listing it: `npx playwright test --list` shows the new test.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`.
- `git diff --cached --check`.

## Success criteria

The contract is precise enough that the loop can build it without asking,
the tests check public behaviour and physics closed forms, and nothing
existing regresses.

## Risks

- Acceptance values that the loop cannot meet with an honest model; the
  tests use relative checks (derived from the demo run) where possible.
- Scope is large; the loop may split rows into more work items.

## Non-goals

No code for the feature itself in this item. No change to the existing
`full_race`, `digital_race` or `corridor_lap` models. No real car data, no
downloaded 3D models, no claim of physical validation.
