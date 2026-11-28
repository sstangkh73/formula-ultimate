# Work 300 Plan: Workbench UI Plan and Its Auto-Loop

Status: Completed

Thai companion: `2026-11-28_300_workbench-loop-setup-plan.th.md`

## Objective

Prepare the STEM2Connect AI Hackathon entry: a vehicle experiment and tuning
platform that wraps the existing Level-0 models in a CAD-style workbench UI,
with no CLI needed. Write the detailed plan and set up a separate Claude +
Codex auto-loop that implements the plan one work item at a time.

## Scope

- Branch `loop/workbench-ui`, cut from `loop/functional-composition-v2` at
  `9517089`. The research loop (goal v2) and its files are not changed.
- Detailed plan: `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`).
- New loop directory `auto-loop-workbench/`: goal, prompt, README, runner,
  judge (`verify.ps1`), Codex bridge, progress memory, and the acceptance
  contract (Python API suite and Playwright end-to-end spec).
- Loop rules added for this goal: descriptive commit messages with a body,
  and a problem report plus a separate fix work item for any bug found in
  work that was already committed.
- `.gitignore`: `node_modules/` and the copied e2e directory.

## Work numbering

Workbench work items use numbers from 300 upward so they never collide with
the research loop's numbers (164 onward) on the other branch.

## Validation

1. `python -m py_compile` on the acceptance suite.
2. `python -m unittest discover -s auto-loop-workbench/acceptance` must fail
   for the expected reason only (the `formula_ultimate.workbench` package does
   not exist yet), not because of a syntax or import error in the suite.
3. `pwsh -File auto-loop-workbench/run-loop.ps1 -PreflightOnly` exits 0.
4. Gate 1 and Gate 2 pass (`check_material_publication_boundary.py`,
   `python -m unittest discover -s tests`).
5. Every new English Markdown file has a Thai companion.
6. `git diff --cached --check` is clean.

## Success criteria

The plan and loop are committed, preflight passes, and the loop can be
started with one command.

## Risks

- The acceptance contract is written before the code exists. Contract
  mistakes would push the loop toward a wrong target. Mitigation: the contract
  tests public behaviour (HTTP API, `data-testid` regions), not internals.
- Every loop iteration spends both Claude and OpenAI budget.
- Codex runs without network access. Dependency installation is reserved for
  Claude in the loop, with exact versions.
- The e2e suite uses the installed Microsoft Edge (`channel: msedge`) so no
  browser download is needed.

## Non-goals

- No change to physics models, research goal v2, or existing tests.
- No cloud deployment, no merge to `main`, no push.
- The workbench does not claim physical validation. Every result stays
  labelled Level-0.
