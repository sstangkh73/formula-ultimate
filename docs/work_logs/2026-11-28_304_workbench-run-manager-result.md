# Work 304 Result: Workbench Run Manager for `full_race`

Thai companion: `2026-11-28_304_workbench-run-manager-result.th.md`

Plan: `2026-11-28_304_workbench-run-manager-plan.md`. Status: Completed.

## Files changed

- `src/formula_ultimate/workbench/executors.py` (new): `StudyResult`,
  `ModelInputError`, `StudyNotMappedError`, `run_full_race_study` (calls
  `run_full_race` through `full_race_inputs`; metrics, replay fields,
  residual summary, zero-order-hold telemetry in SI), `EXECUTORS` registry
  (`digital_race` and `corridor_lap` raise "no model mapping yet").
- `src/formula_ultimate/workbench/runs.py` (new): `RunManager` (thread pool
  with 2 workers, `queued → running → completed|failed|invalid`, atomic JSON
  persistence under `data_dir/runs/<run_id>/`, reload, interrupted runs shown
  as `failed` in memory only), `result_sha256`, `downsample_indices`,
  `downsample_telemetry` (≤ 5000 points, first and last kept).
- `src/formula_ultimate/workbench/app.py`: `POST /api/runs` (202),
  `GET /api/runs`, `GET /api/runs/{id}`, `GET /api/runs/{id}/telemetry`, 422
  for parameters, `seed` and `study_id` naming the field, 404 for unknown
  study or run, run-pool shutdown in the app lifespan.
- `tests/test_workbench_runs.py` (new, 16 tests; HTTP tests skip without
  FastAPI).

## Decisions

- Done by Claude, not Codex: the item fixed the run record shape, status
  mapping and hashing that every later item builds on, so it was design work
  more than a bounded coding task.
- Model outcomes `finished`, `depleted`, `failed` (thermal) and `timeout` are
  physical results of a numerically valid run, so the run status is
  `completed` and `outcome` carries the model outcome. Model outcome
  `invalid` → status `invalid` with `error`; model input rejection → `invalid`;
  any other exception → `failed` with type and message.
- `race_time_s` is `null` unless the race finished.
- `result_sha256` covers study, model version, resolved parameters, seed,
  status, outcome, metrics and full-resolution telemetry; run ids and
  timestamps are excluded. Non-finite floats become `null` before hashing.
- Telemetry is stored downsampled (`source_point_count`, `downsampled` are
  reported); the hash uses full resolution.
- No in-bounds parameter combination was found that makes the model reject
  its inputs, so that path is tested with an injected executor.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_health` | 0 | `Ran 36 tests`, `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -v` | 1 | `Ran 14 tests`, `FAILED (failures=12)`; now ok: `test_health`, `test_study_schema`, `test_input_validation`, `test_run_list_and_persistence`, `test_determinism_and_sensitivity`, `full_race` subtests of `test_every_study_runs_with_defaults` and `test_telemetry` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 PASS (`Ran 1205 tests`, `OK (skipped=11)`); Gate 3 FAIL as expected (`failures=12`, down from 19); Gates 4 and 5 not reached (script exit 3) |

## Limitations

- `digital_race` and `corridor_lap` runs end `failed` ("no model mapping
  yet"); circuits and corridors endpoints do not exist yet.
- No stop/cancel endpoint. Results remain Level-0 reduced-order, not
  physically validated.

## Follow-up

- Work 305: `digital_race` and `corridor_lap` executors, `/api/circuits`,
  `/api/corridors`.
