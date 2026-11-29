# Work 342 result: "Bring your own car" guide and demo video scripts

Status: Completed

Thai companion: `2026-11-30_342_bring-your-own-car-guide-and-demo-video-result.th.md`

Plan: `2026-11-30_342_bring-your-own-car-guide-and-demo-video-plan.md`

## Files changed

- `docs/workbench/USER_GUIDE.md`, `docs/workbench/USER_GUIDE.th.md`:
  `aero_lap_race` row in the studies table, a pointer from the Setup
  workspace to the vehicle controls, and new section 8 "Bring your own car"
  (vehicle file format, 3D model rule, demo-car walk-through, Level-0 and
  synthetic meaning). This is plan row 8e.
- `scripts/demo_video/demo.config.ts`, `demo.spec.ts`, `make_voiceover.py`,
  `README.md`, `README.th.md` (new).

## Decisions

- The loop (`auto-loop-workbench/run-loop.ps1`) stopped after iteration 4
  with "goal met - verify passed on a clean tree in iteration 4" (HEAD
  `8e6c1bd`), because the acceptance gates do not check the 8e guide text.
  The owner session wrote row 8e by hand.
- Guide facts were checked against the code: `validate_vehicle_file` rejects
  an unknown parameter (`nope: is not a parameter of study aero_lap_race`)
  and an out-of-range value (`fuel_load_l: -5.0 L is outside [0.0, 200.0]`);
  a left-out parameter takes the study default; the executor returns outcome
  `fuel_exhausted` with `race_time_s` = null.
- The demo scripts write only to the gitignored `artifacts/demo-video/`. The
  ElevenLabs key is read from the environment only.

## Validation

- `python -m unittest tests.test_repository_contract`: exit 0, `Ran 6 tests ... OK`.
- `python -m unittest discover -s auto-loop-workbench/acceptance -p test_workbench_handin.py`:
  exit 0, `Ran 2 tests ... OK`.
- The scripts were run (from `artifacts/demo-video/`, same content):
  `DEMO_MODE=full` Playwright run `1 passed (6.4m)`, 29 scenes,
  `hasVehicles` true; `make_voiceover.py` wrote a 352.9 s MP4 (17.4 MB).
  A frame grid showed the demo car in 3D, the track map and the run history.
- `git diff --cached --check`: exit 0.

## Limitations

- The scripts were run from `artifacts/demo-video/`; the copies in
  `scripts/demo_video/` differ only in the output paths and were not run
  from that folder.
- No unit tests for the demo tooling; it is not a physics model.
- The demo uses the fake assistant provider; results are Level-0 synthetic.

## Follow-up

None required for the hand-in.
