# Work 303 Plan: Workbench Study Registry and Parameter Schema

Thai companion: `2026-11-28_303_workbench-study-registry-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "302" (study
registry and parameter schema). Work 301 was used by a loop bug fix, so every
plan item takes the next free number (see `auto-loop-workbench/progress.md`).

## Objective

Describe every workbench study as data: its title, claim level, metrics with
units and optimisation direction, and a parameter schema (name, label, SI
unit, default, bounds, group, description). Serve it at `GET /api/studies`
and `GET /api/studies/{id}`, and provide one parameter-resolution function
that later run, setup, sweep and optimizer endpoints share.

## Scope

- `src/formula_ultimate/workbench/studies.py` (new, numpy-free and
  FastAPI-free): `ParameterSpec`, `MetricSpec`, `StudySpec`, the registry for
  `full_race`, `digital_race` and `corridor_lap`, `get_study`,
  `resolve_parameters` and `ParameterValidationError`.
- `full_race` mapping: a function that turns resolved parameters into the
  `RaceVehicle` and `RaceControl` inputs of `physics/race.py`
  (`run_full_race`), without calling the model differently from its public
  API. The run manager (next item) calls it.
- `src/formula_ultimate/workbench/app.py`: the two study routes.
- `tests/test_workbench_studies.py` (new): schema invariants, resolution and
  validation, `full_race` mapping builds valid model inputs and a default run
  finishes; HTTP tests skip without FastAPI.

## Physics assumptions (`full_race` defaults)

SI units throughout. Defaults are a moderate Level-0 single-seater, not
measured data: mass 800 kg, drag area 1.2 m², rolling-resistance coefficient
0.012, commanded tractive force 4500 N, onboard energy 2.0e9 J, waste heat
20 kW, auxiliary 500 W, heat capacity 2.0e5 J/K, passive conductance
100 W/K, active conductance 500 W/K at cooling command 0.5, derating start
360 K, failure 400 K, ambient and initial temperature 300 K, time step 1 s,
timeout 10000 s, circuit `monaco_2026` (first catalogue entry). A prototype
run (`artifacts/workbench_proto/proto_full_race.py`) finished in 0.16 s with
outcome `finished` at 3371.3 s.

`digital_race` and `corridor_lap` receive their schema now (the acceptance
suite needs all three in `/api/studies`); their model mapping is the next
plan item. `corridor_lap` defaults come from
`config/vehicle/integrated_level0_lap_gate_v1.json`.

## Validation

1. `python -m unittest tests.test_workbench_studies -v`
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` and record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass.
- Gate 3 `test_study_schema` passes. Other Gate 3 tests may still fail
  (run endpoints are the next item).

## Risks

- Parameters must be numbers (contract: non-number → 422), so the circuit
  is fixed for `full_race` in this item. A numeric circuit selector or a
  separate field is left for a later item.
- A parameter combination inside the bounds can still be rejected by the
  model (for example derating start ≥ failure temperature). That must become
  an observable `invalid` run, not a clamp; the bounds of the two
  temperatures do not overlap so the default region is always valid.

## Non-goals

- No run manager, telemetry or persistence (next item).
- No change to `src/formula_ultimate/physics/` or `simulation/`.
