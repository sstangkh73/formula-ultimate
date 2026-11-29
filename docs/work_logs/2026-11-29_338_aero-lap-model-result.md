# Work 338 Result: Level-0 downforce lap model `aero_lap` (plan row 8a)

Plan: `2026-11-29_338_aero-lap-model-plan.md`

Status: Completed

## Files changed

- New `src/formula_ultimate/physics/aero_lap.py`: `corner_speed_limit_mps`,
  `power_limited_top_speed_mps` (bisection on the monotonic cubic),
  `CircuitSegment`, `default_circuit()` (synthetic four-corner circuit in a
  2800 m x 800 m box, corner radii 25/90/200/60 m, lap about 7039 m),
  `discretise_circuit`, `AeroLapInputs`, `AeroLapRecord`,
  `AeroLapRaceResult`, `simulate_aero_lap_race`, `AeroLapInputError`,
  `AeroLapNumericalError`. Standard library only.
- New `tests/test_aero_lap.py`: 10 tests (closed forms, force balance,
  infinite corner limit, power balance, circuit closure and spans, energy
  residual, fuel accounting and lap-start mass, speed below top speed and
  corner limits, downforce and fuel trends, fuel exhaustion including zero
  fuel, determinism, input validation, custom circuit closure and naming).
- Work logs 338 (plan and result, EN/TH), `auto-loop-workbench/progress.md`
  and `progress.th.md`.

No existing physics or simulation file changed.

## Decisions

- Long straights (2715 m and 2510 m) let the car get close to its
  power-limited top speed, so lowering downforce raises the maximum speed as
  the owner's experiment expects; on short straights earlier braking with
  less grip could lower it.
- Lap 1 is a standing start; later laps start at the previous lap's final
  speed. The braking pass is swept twice so it is periodic at the seam.
- Energy accounting per distance step: required force from the speed change
  plus drag and rolling resistance at the mean step speed; positive part is
  tractive work, negative part is brake work.
- On fuel exhaustion the race stops at the start of the step the remaining
  fuel cannot cover; that uncovered remainder (less than one step) counts as
  used, so `fuel_remaining_l` is exactly 0.0.

## Who did what

- Codex wrote the model and the first six tests from
  `artifacts/codex338_task.md` (log
  `auto-loop-workbench/.loop/codex/20261129-224039.log`).
- Claude reviewed with `git diff`/reading: the tests left out fuel
  accounting, the speed-limit checks, the more-fuel trend, exhaustion
  telemetry and integer laps, and every circuit was labelled with the default
  name. These went back to Codex (log
  `auto-loop-workbench/.loop/codex/20261129-224517.log`), which added the
  `AeroLapReviewGapTests` class (4 tests), the custom circuit name and the
  limitation docstring. Claude reviewed again.

## Validation

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_aero_lap` | 0 | `Ran 10 tests` `OK` |
| `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_vehicles.py -k AeroLapPhysics` | 0 | `Ran 4 tests` `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 `PASS`; Gate 2 `Ran 1340 tests` `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |

The full `verify.ps1` was not run: this item adds no API or UI. Gate 3 still
fails on the vehicle suite until rows 8b and 8c are done.

## Limitations

- Level-0 only: a point mass on a synthetic circuit, not a real track or car.
- Explicit Euler distance steps, so lap times depend on `distance_step_m`.
- Mass is constant within a lap and updated at each lap start.
- The energy residual is a bookkeeping identity over the speed profile; it
  checks the accounting, not whether the tractive force stayed within the
  power and grip limits at every step.
- The `fuel_remaining_l` telemetry channel at the stop point shows the fuel
  before the uncovered step; the result field is 0.0.

## Follow-up

Plan row 8b: study `aero_lap_race` in the workbench registry with executor
mapping, metrics and telemetry (downsampled to at most 5000 points).
