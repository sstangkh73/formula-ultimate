# Work 342 plan: "Bring your own car" guide and demo video scripts

Status: Completed

Thai companion: `2026-11-30_342_bring-your-own-car-guide-and-demo-video-plan.th.md`

## Objective

Finish plan row 8e (the loop ended with "goal met" after row 8d, so the
guide section was not written), and keep the scripts that record the
hackathon demo video in the repository so the video can be made again.

## Scope

- `docs/workbench/USER_GUIDE.md` and `.th.md`: `aero_lap_race` row in the
  studies table, vehicle controls in the Setup workspace, and a new section
  8 "Bring your own car": vehicle file format, the 3D model rule (display
  only), a walk-through with the demo car (less downforce, more fuel, too
  little fuel, compare runs), and what Level-0 and synthetic mean here.
- `scripts/demo_video/`: `demo.config.ts`, `demo.spec.ts`,
  `make_voiceover.py` copied from the gitignored `artifacts/demo-video/`,
  with paths adjusted, and `README.md` / `README.th.md`.

## Validation

- `python -m unittest auto-loop-workbench/acceptance/test_workbench_handin.py`
  (hand-in suite, guide in both languages).
- `python -m unittest discover -s tests -p "test_*bilingual*.py"` or the
  repository bilingual contract test, so every new `.md` has a `.th.md`.
- `git diff --cached --check`.

## Success criteria

Both guides describe the vehicle platform with the same facts; hand-in and
bilingual tests pass; the demo scripts contain no key or personal data.

## Risks

- The demo scripts are tooling, not product code; they are checked by
  running them (the recorded videos), not by unit tests.

## Non-goals

No product code change, no physics change, no recorded video or voice
files in Git (they stay in gitignored `artifacts/`), no API keys anywhere.
