# Work 304 Plan: Workbench Run Manager for `full_race`

Thai companion: `2026-11-28_304_workbench-run-manager-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "303" (run
manager). Plan rows take the next free work number (see
`auto-loop-workbench/progress.md`).

## Objective

Let a client start a `full_race` run over HTTP, poll its status, and read its
metrics, replay metadata, `result_sha256` and telemetry. Runs execute in a
background thread pool, persist under `data_dir`, and survive a new app on
the same `data_dir`. Model errors are observable run states, never HTTP 500.

## Scope

- `src/formula_ultimate/workbench/executors.py` (new): one executor per
  study. `full_race` calls `run_full_race` through `full_race_inputs` and
  returns outcome, metrics, replay fields, full-resolution telemetry and a
  canonical payload for hashing. Studies without a mapping yet
  (`digital_race`, `corridor_lap`) raise a clear "not mapped yet" error, so
  their runs end `failed` with that `error` (next item maps them).
- `src/formula_ultimate/workbench/runs.py` (new): `RunManager` with a
  `ThreadPoolExecutor`, states `queued → running → completed|failed|invalid`,
  atomic JSON persistence (`data_dir/runs/<run_id>/run.json`,
  `telemetry.json`), reload on start (runs left `queued`/`running` by a
  stopped server are shown as `failed` with an explanatory `error`),
  telemetry downsampling to ≤ 5000 points keeping first and last samples,
  `result_sha256` = SHA-256 of canonical JSON of study, model version,
  resolved parameters, seed, outcome, metrics and full-resolution telemetry.
- `src/formula_ultimate/workbench/app.py`: `POST /api/runs` (202),
  `GET /api/runs`, `GET /api/runs/{id}`, `GET /api/runs/{id}/telemetry`;
  `ParameterValidationError` and bad `seed` → 422 naming the field; unknown
  study → 404; executor shutdown on app shutdown.
- `tests/test_workbench_runs.py` (new): manager tests (lifecycle,
  determinism, sensitivity, persistence and reload, downsampling, invalid
  model input becomes `invalid`, unexpected exception becomes `failed`) and
  HTTP tests; HTTP tests skip without FastAPI.

## Physics and status mapping

- `run_full_race` outcomes `finished`, `depleted`, `failed` (thermal) and
  `timeout` are physical results of a numerically valid run: status
  `completed`, `outcome` = model outcome, `reason` kept.
- Outcome `invalid` (runtime numerical failure) → status `invalid`, `error` =
  model reason. `RaceInputError`/`ValueError` from model input construction
  → status `invalid` with the message. Any other exception → `failed` with
  type and message.
- `race_time_s` is the finish time only when the outcome is `finished`,
  otherwise `null` (an unfinished race has no race time). Non-finite metric
  values become `null` and are listed in `nonfinite_metrics`, never hidden.
- Telemetry: zero-order hold. Sample *i* is the state at the start of step
  *i* plus that step's applied force, derating and energy residual; a final
  sample holds the end state with the last step's step quantities. Channels
  in SI: `distance_m`, `speed_mps`, `remaining_energy_j`, `temperature_k`,
  `derating_factor`, `applied_tractive_force_n`,
  `energy_accounting_residual_j`.

## Validation

1. `python -m unittest tests.test_workbench_runs -v`
2. `python -m unittest tests.test_workbench_studies tests.test_workbench_health -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass; Gates 1 and 2 pass.
- Gate 3: `test_input_validation`, `test_run_list_and_persistence`,
  `test_determinism_and_sensitivity` and the `full_race` subtests of
  `test_every_study_runs_with_defaults` and `test_telemetry` pass. Tests that
  need other studies, circuits, corridors, setups, compare, sweeps,
  optimizer or assistant may still fail.

## Risks

- Thread-pool runs and the TestClient lifespan: shutdown must not hang; the
  manager cancels queued futures and waits for running ones.
- Two apps on one `data_dir` (acceptance persistence test): reload marks
  interrupted runs `failed` in memory only, so it never overwrites a record
  that another live manager is still finishing.
- JSON float repr is deterministic in CPython, so equal inputs give equal
  hashes; NaN/inf are mapped to `null` before hashing.

## Non-goals

- No `digital_race`/`corridor_lap` mapping, circuits or corridors (next item).
- No stop/cancel endpoint (UI items may add one).
- No change to `src/formula_ultimate/physics/` or `simulation/`.
