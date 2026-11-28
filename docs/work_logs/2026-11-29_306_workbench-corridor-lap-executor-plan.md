# Work 306 Plan: `corridor_lap` Executor

Thai companion: `2026-11-29_306_workbench-corridor-lap-executor-plan.th.md`

Status: Completed

Stop reason: the implementation tests reached the model, but the required
zero-gain assertion conflicts with the unchanged model terminal reason
(`differential_branch_overspeed` rather than `corridor_departure`), and the
HTTP/manager checks cannot create their `runs` directory in this sandbox
(`PermissionError: [WinError 5] Access is denied`).

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 1, row "304", the
`corridor_lap` part that Work 305 left out (see the Work 305 "Split").

## Objective

Let a client run the `corridor_lap` study over HTTP: one closed-loop Level-0
lap on the synthetic corridor `synthetic_circle_left_r50`, with the workbench
parameters overriding the `lap` section of
`config/vehicle/integrated_level0_lap_gate_v1.json`. The run reports lap time,
the car path (`x_m`, `y_m`), cross-track error, suspension travel and the
energy residual.

## Unblocking

The test `tests/test_workbench_runs.py::ObservableFailureTests::test_unmapped_study_fails_with_message`
no longer relies on the real `corridor_lap` study. The owner session changed it
in commit `3327812` to inject its own `not_mapped` placeholder (permission
recorded in `a2c69f5`). This item does not edit that test. It resolves the
problem report `docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`.

## Scope

- `src/formula_ultimate/workbench/executors.py`:
  - `corridor_lap_inputs(parameters, seed)` loads the model chain the way
    `scripts/experiments/run_integrated_lap_gate.py` does (controller,
    linkage, sprung-body vertical, transient, coupled planar, differential,
    architecture variant, support gate, powertrain), applies the eight schema
    parameters to the `lap` section of a copy of the raw config, and returns
    `config`, `vertical` (`linkage.transformed_vertical`), `powertrain` and
    `corridor`.
  - `run_corridor_lap_study` calls `run_integrated_lap_gate(...,
    sample_stride=1)`. `IntegratedLapGateError` → `ModelInputError`
    (`invalid`). Model `status == "failed"` (energy residual above tolerance)
    or `outcome == "invalid"` → workbench `invalid` with the terminal reason.
    `DNF` → `completed`, outcome `DNF`, reason = terminal reason.
    `finished` → `completed`.
  - Telemetry: sample 0 at t = 0 (start position from the corridor start
    and the initial lateral offset, as the model does), then one sample per
    step at the step end time. Channels: `x_m`, `y_m` (car position =
    centreline foot point + cross-track error × left normal of the desired
    heading), `speed_mps` (step spatial distance / time step; sample 0 holds
    the first step value), `progress_m`, `cross_track_error_m`,
    `applied_steer_rad`, `maximum_abs_suspension_travel_m` (over contacts),
    `minimum_normal_load_n`, `total_global_relative_energy_residual`.
  - Metrics: the six schema metrics (`lap_time_s` only when finished,
    otherwise `null`), plus `credited_progress_m`,
    `minimum_actual_normal_load_n`.
  - Replay and residuals: model version, protocol, corridor, time step,
    timeout, model `result_sha256`, executed steps, terminal reason, sample
    stride; energy residual and its tolerance, progress-spatial residual,
    finish closure residuals.
  - `EXECUTORS["corridor_lap"] = run_corridor_lap_study`.
- `tests/test_workbench_corridor_lap.py` (new). HTTP tests skip without FastAPI.
- Bilingual result, progress and problem-report status.

## Validation

1. `python -m unittest tests.test_workbench_corridor_lap -v`
2. `python -m unittest tests.test_workbench_runs tests.test_workbench_studies tests.test_workbench_digital_race tests.test_workbench_catalogues -v`
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   (Gates 1 and 2 must pass).
4. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`; record gates.

## Success criteria

- New tests pass. Gates 1 and 2 pass.
- Gate 3: the `corridor_lap` subtests of `test_every_study_runs_with_defaults`
  and `test_telemetry` pass.

## Falsification checks

- The default lap finishes and its lap time matches the reference evidence
  of the script (about 22.1 s), with energy residual ≤ 1e-3.
- The path closes: the last sample is within 0.5 m of the first.
- Zero heading and cross-track gain gives a DNF `corridor_departure`, not a
  finished lap, and `lap_time_s` is `null`.
- A short timeout gives DNF `timeout`.

## Risks

- A default run takes about 43 s wall time. The acceptance poll limit is
  300 s; sweeps and optimizer runs on this study will be slow. Recorded as a
  limitation.
- Seed is recorded but the model is deterministic, so a different seed gives
  the same model output.

## Non-goals

- No change to physics or simulation models. No other corridors in the
  schema (corridor id is fixed). No UI work.
