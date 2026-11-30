# Work 344 result: README for the hackathon and demo corrections

Status: Completed

Thai companion: `2026-11-30_344_readme-and-demo-corrections-result.th.md`

Files: `README.md`, `README.th.md`, `scripts/demo_video/` (`demo.spec.ts`,
`make_voiceover.py`, both READMEs).

Decisions: the README states project, setup, AI tools, credits, prior work and
limits. The video no longer says keys never leave the machine, and says it uses
the rule-based test provider. Voice clips are cached by narration text.

## Validation

- Fresh clone of `loop/workbench-ui` at `6d5cf8e` in a new virtual environment:
  `python -m pip install -e ".[workbench]"` finished; `run_workbench.ps1 -Port 8795`
  built the UI and served it (health ok, UI 200, demo vehicle listed, a `fake`
  chat completed a run).
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1`: exit 0, ALL GATES PASSED
  (1369 repository tests with 11 skipped, 45 API, 131 UI, 9 e2e).
- Recording from `scripts/demo_video` at `aa68dff`: 1 passed (6.2m); the voice-over
  wrote a 341.4 s MP4. Frames show the test-provider notice and no red residual row.
- `git diff --cached --check`: exit 0.

## Limitations

The fresh clone did not yet contain Works 343-344. The audio was checked by
level and timing, not by ear. No live AI provider was tested.

Follow-up: none required for the hand-in.
