# Work 303 Result: Workbench Study Registry and Parameter Schema

Thai companion: `2026-11-28_303_workbench-study-registry-result.th.md`

Plan: `2026-11-28_303_workbench-study-registry-plan.md`

Status: Completed

## Files changed

- `src/formula_ultimate/workbench/studies.py` (new): `ParameterSpec`,
  `MetricSpec`, `StudySpec`, registry `STUDIES` with `full_race`,
  `digital_race`, `corridor_lap`; `get_study`, `list_studies`,
  `resolve_parameters`, `ParameterValidationError`, `full_race_inputs`.
- `src/formula_ultimate/workbench/app.py`: `GET /api/studies` and
  `GET /api/studies/{study_id}` (unknown id → 404).
- `tests/test_workbench_studies.py` (new): 15 tests (registry invariants,
  parameter resolution and rejection, `full_race` mapping runs the real
  model, HTTP routes; the HTTP class skips without FastAPI).

## Decisions

- The registry is plain data with no FastAPI or physics import, so CI (numpy
  only) can test it. `full_race_inputs` imports the physics lazily and builds
  `RaceVehicle` and `RaceControl` through their public constructors. Model
  input errors propagate unchanged, so the run manager can record them as
  `invalid` runs instead of hiding them.
- `resolve_parameters` never clamps. Unknown names, non-numbers (booleans
  included), non-finite values and out-of-bounds values raise
  `ParameterValidationError` with the parameter name.
- The `full_race` circuit is fixed to `monaco_2026` because the contract
  requires numeric parameters. Stated in `known_limits`.
- `derating_start_temperature_k` bounds [320, 380] K and
  `failure_temperature_k` bounds [385, 450] K do not overlap, so no in-bounds
  combination breaks the model's `derating < failure` rule.
- `initial_temperature_k` follows `ambient_temperature_k` (one parameter).
- `digital_race` and `corridor_lap` get their schema now. Their model mapping
  (sector layout, weather and traffic events, corridor selection) is Work 304,
  and the schema may be refined there.
- Found while testing: `dataclasses.asdict` keeps tuples, so `to_dict` now
  emits lists for `metrics` and `parameters`. This was caught before commit,
  so no problem report is needed.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python artifacts/workbench_proto/proto_full_race.py` | 0 | default `finished` at 3371.3 s in 0.16 s |
| `python -m unittest tests.test_workbench_studies -v` | 0 | `Ran 15 tests`, `OK` |
| `python -m unittest auto-loop-workbench/acceptance/test_workbench_api.py -k test_study_schema` | 0 | `Ran 1 test`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 `Ran 1189 tests`, `OK (skipped=11)`; Gate 3 FAIL as expected: `test_health` and `test_study_schema` ok, `Ran 14 tests`, `FAILED (failures=19)`. The run, setup, sweep, optimizer, assistant, circuit and corridor endpoints do not exist yet. The failure count rose from 16 because tests now get past `/api/studies` and fail once per subtest. Gates 4 and 5 not reached. |

## Limitations

- Level-0 only. Defaults describe a generic vehicle, not measured data.
- `CIRCUIT_CATALOG_PATH` is relative to the source checkout. It is not
  resolved for a wheel install.
- No run endpoints yet, so most Gate 3 tests still fail.

## Follow-up

- Work 304: run manager (thread pool, states, persistence,
  `result_sha256`, downsampled telemetry, observable failures) for
  `full_race`.
