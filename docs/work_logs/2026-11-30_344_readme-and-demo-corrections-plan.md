# Work 344 plan: README for the hackathon and demo corrections

Status: Completed

Thai companion: `2026-11-30_344_readme-and-demo-corrections-plan.th.md`

## Objective

Give the README the facts the hackathon requires (what the project does, how
to run it, AI tools, credits, prior work), and correct the demo video claims.

## Scope and planned files

- `README.md`, `README.th.md`: Workbench section.
- `scripts/demo_video/`: the API-key wording (keys are sent to the chosen
  provider), a visible and spoken test-provider notice, voice clips cached by
  text, and an end trim.

## Validation and success criteria

The documented commands work from a fresh clone in a new virtual environment;
the repository contract and full `verify.ps1` pass; the new video is under
6 minutes and its AI scenes show the notice; `git diff --cached --check`
exits 0.

## Risks and non-goals

Little time before 11:59 (GMT+7). No product or physics change, no key or
video in Git, no history rewrite. `main` is only fast-forwarded.
