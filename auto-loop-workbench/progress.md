# Workbench Loop Progress

Thai companion: `progress.th.md`

Memory between iterations. The agent appends to the Log section every
iteration and commits it with its work item. The Thai companion is updated in
the same commit.

## Starting state (Work 300)

- Goal: `auto-loop-workbench/GOAL.md`. Plan: `docs/plans/workbench_ui_v1/PLAN.md`.
- Branch `loop/workbench-ui`, cut from `loop/functional-composition-v2`
  at `9517089`.
- Next free work number: 301 (workbench numbers start at 300).
- Gates 1 and 2 pass. Gate 3 fails because `formula_ultimate.workbench` does
  not exist yet. Gates 4 and 5 fail because `ui/` does not exist yet.
- Environment seen on 2026-11-28: Python 3.14.3 with fastapi 0.135.3,
  uvicorn 0.44.0, httpx 0.28.1, pydantic 2.12.5, anthropic 1.8.0;
  Node 24.15.0, npm 11.12.1; Microsoft Edge installed.
- `pyproject.toml` depends only on numpy, and CI installs only that. New
  workbench tests in `tests/` must skip when FastAPI is missing.
- Several existing tests read gitignored local evidence (`artifacts/`,
  `papers/`). Run the loop in this checkout only.
- If Gate 2 fails in tests unrelated to your change, rerun once and record
  the test names here.

## Bugs

Open and resolved problem reports for workbench work. Format:
`- [Open|Resolved] docs/problem_reports/<file>.md: one line (introduced in <hash>/Work NNN, fixed in Work MMM)`

- none yet

## Log

### Work 300: plan and loop setup, Completed

- Done: detailed plan, this loop, acceptance contract (API suite and e2e
  spec), commit-message and bug-report rules.
- Who: Claude (interactive session with the project owner).
- Next: Work 301, package skeleton (`create_app`, `/api/health`, CLI,
  optional dependency group, skip-without-FastAPI tests).
