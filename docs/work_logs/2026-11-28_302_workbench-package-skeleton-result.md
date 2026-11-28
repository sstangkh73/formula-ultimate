# Work 302 Result: Workbench Package Skeleton

Status: Completed

Thai companion: `2026-11-28_302_workbench-package-skeleton-result.th.md`

Plan: `2026-11-28_302_workbench-package-skeleton-plan.md`

## Files changed

- `src/formula_ultimate/workbench/__init__.py` (new): `WORKBENCH_VERSION`,
  `CLAIM_LEVEL`; imports nothing from FastAPI.
- `src/formula_ultimate/workbench/app.py` (new): `create_app(data_dir,
  static_dir=None)`, `GET /api/health`, static UI mounted at `/` after the
  API routes.
- `src/formula_ultimate/workbench/__main__.py` (new): CLI with `--host`
  (default `127.0.0.1`), `--port` (default 8765), `--data-dir` (default
  `artifacts/workbench`), `--static-dir`; runs uvicorn.
- `pyproject.toml`: optional dependency group `workbench` (fastapi, uvicorn,
  httpx, anthropic).
- `tests/test_workbench_health.py` (new, 5 tests; HTTP tests skip without
  FastAPI/httpx).
- `auto-loop-workbench/progress.md`, `progress.th.md`: Work 302 log.
- This plan and result pair, in English and Thai.

## Decisions

- A missing `static_dir` raises `FileNotFoundError` instead of silently
  serving nothing, so a wrong path is visible at startup.
- Done by Claude alone: the item is small and Codex review overhead would
  exceed the work.

## Commands and results

| Command | Exit | Output |
|---|---|---|
| `python -m unittest tests.test_workbench_health -v` | 0 | `Ran 5 tests`, `OK` |
| `python artifacts/workbench_cli_smoke.py` (starts the CLI on port 8799, GETs `/api/health`) | 0 | `(200, {'status': 'ok', ...})` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gate 1 PASS; Gate 2 `Ran 1174 tests in 622.521s`, `OK (skipped=11)`; Gate 3 `test_health ... ok`, `FAILED (failures=16)` on studies/runs endpoints (not yet implemented) |

## Limitations

- Only the health endpoint exists. Gates 3 to 5 are not met.
- The smoke script lives in gitignored `artifacts/`.

## Follow-up

Work 303: study registry and parameter schema (`/api/studies`, `full_race`
mapping).
