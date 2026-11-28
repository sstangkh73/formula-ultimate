# Work 302 Plan: Workbench Package Skeleton

Status: Completed

Thai companion: `2026-11-28_302_workbench-package-skeleton-plan.th.md`

## Objective

Create the `formula_ultimate.workbench` package so the later API work has a
home: `create_app(data_dir, static_dir=None)`, `GET /api/health`, a
`python -m formula_ultimate.workbench` entry point, and an optional
`workbench` dependency group. This is plan item "301" of
`docs/plans/workbench_ui_v1/PLAN.md`, renumbered to 302 (see Work 301).

## Scope

- `src/formula_ultimate/workbench/__init__.py`, `app.py`, `__main__.py`.
- `pyproject.toml`: optional dependency group `workbench` (fastapi, uvicorn,
  httpx, anthropic).
- New test `tests/test_workbench_health.py`, skipped when FastAPI is absent.

## Behaviour

- `create_app` creates `data_dir` if needed and stores it on `app.state`.
- `GET /api/health` returns `{"status": "ok", "service":
  "formula-ultimate-workbench", "version", "claim_level"}`; claim level says
  Level-0.
- When `static_dir` is given and exists, it is mounted at `/` with
  `html=True`, after the API routes.
- CLI: `--host` (default `127.0.0.1`), `--port` (default 8765),
  `--data-dir` (default `artifacts/workbench`), `--static-dir` (optional).
  Runs uvicorn.

## Validation

1. `python -m unittest tests.test_workbench_health -v` passes.
2. CLI smoke: start on a free port, `GET /api/health` returns 200, stop.
3. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
   exits 0.
4. Full verify: record gates; Gate 3 is expected to fail on study tests
   (Work 303+), `test_health` should pass.

## Success criteria

Health test and CLI smoke pass; Gates 1 and 2 pass.

## Risks

- Importing FastAPI at package import would break CI (numpy only).
  Mitigation: `__init__.py` imports nothing from FastAPI.

## Non-goals

- No studies, runs or UI (Work 303 onward). No physics changes.
