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

- [Resolved] docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md: the runner kept iterating and ran verify while `claude -p` could not log in (introduced in a468cfd/Work 300, fixed in Work 301)

## Log

### Work 300: plan and loop setup, Completed

- Done: detailed plan, this loop, acceptance contract (API suite and e2e
  spec), commit-message and bug-report rules.
- Who: Claude (interactive session with the project owner).
- Next: Work 301, package skeleton (`create_app`, `/api/health`, CLI,
  optional dependency group, skip-without-FastAPI tests).

### Work 301: stop the loop when the agent cannot run (bug fix), Completed

- Done: `tools/agent-health.ps1` (`Get-AgentFailureReason`), agent probe in
  preflight, per-iteration failure check, exit code 5, regression test
  `tests/test_workbench_loop_agent_health.py`.
- Who: Claude (interactive session with the project owner), after iterations
  1 to 9 of the first loop run failed with an expired OAuth session.
- Numbering: 301 is used by this fix. The plan item labelled 301 (package
  skeleton) takes the next free number, 302, and every later plan item uses
  the next free number in order.
- Next: Work 302 package skeleton (`create_app`, `/api/health`, CLI, optional
  dependency group, tests that skip without FastAPI).

### Work 302: workbench package skeleton, Completed

- Done: `formula_ultimate.workbench` (`create_app`, `GET /api/health`, static
  UI mount, CLI `python -m formula_ultimate.workbench`), optional dependency
  group `workbench` in `pyproject.toml`, `tests/test_workbench_health.py`
  (5 tests, skip without FastAPI).
- Who: Claude (small item, Codex not used).
- Gates: 1 PASS, 2 PASS (`Ran 1174 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`test_health` ok, 16 failures on studies/runs), 4 and 5 not reached.
- Problems: the loop's Bash tool blocks compound commands (`&&`, `$?`,
  `sed -i`, `kill`). Use one command per call, the Write/Edit tools, and a
  Python script under `artifacts/` for server smoke tests.
- Bugs: none opened or closed.
- Next: Work 303 study registry and parameter schema (`/api/studies`,
  `full_race` mapping).

### Work 303: study registry and parameter schema, Completed

- Done: `workbench/studies.py` (schema dataclasses, registry for
  `full_race`, `digital_race`, `corridor_lap`, `resolve_parameters` that
  never clamps, `ParameterValidationError` naming the parameter,
  `full_race_inputs` mapping to `run_full_race`), `GET /api/studies` and
  `GET /api/studies/{id}`, `tests/test_workbench_studies.py` (15 tests).
- Who: Claude (design-heavy and small, Codex not used).
- Gates: 1 PASS, 2 PASS (`Ran 1189 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`test_health` and `test_study_schema` ok, `failures=19`; the
  count rose from 16 because tests now get past `/api/studies` and fail once
  per subtest). Gates 4 and 5 not reached.
- Decisions: the `full_race` circuit is fixed to `monaco_2026` because
  parameters must be numbers. The `digital_race` and `corridor_lap` schemas
  exist but have no model mapping yet; Work 304 may refine them. The default
  `full_race` finishes in about 0.16 s (3371.3 s simulated).
- Problems: the full verify takes about 13 min (Gate 2 744 s). Run it in the
  background and use the Grep tool on its output, because shell pipes into
  grep need approval.
- Bugs: none opened or closed.
- Next: Work 304 run manager for `full_race` (thread pool, states,
  persistence under `data_dir`, `result_sha256`, telemetry downsampled to
  ≤ 5000 points, model errors → `invalid`/`failed` with `error`,
  `POST/GET /api/runs`, 422 from `ParameterValidationError`). This item is
  well bounded, so it is a good Codex candidate.

### Work 304: run manager for `full_race`, Completed

- Done: `workbench/executors.py` (`run_full_race_study`, `StudyResult`,
  `ModelInputError`, `EXECUTORS`), `workbench/runs.py` (`RunManager`, thread
  pool, atomic persistence under `data_dir/runs/`, reload, `result_sha256`,
  telemetry ≤ 5000 points), `POST/GET /api/runs`, `GET /api/runs/{id}`,
  `GET /api/runs/{id}/telemetry`, `tests/test_workbench_runs.py` (16 tests).
- Who: Claude (design of the run record, status mapping and hash; Codex not
  used).
- Gates: 1 PASS, 2 PASS (`Ran 1205 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`failures=12`, down from 19; validation, persistence,
  determinism and the `full_race` run and telemetry subtests now pass).
  Gates 4 and 5 not reached.
- Decisions: model outcomes `finished`/`depleted`/`failed`/`timeout` give
  status `completed` with that `outcome`; model `invalid` → status `invalid`;
  other exceptions → `failed`. `race_time_s` is `null` unless finished.
  Unmapped studies end `failed` with "no model mapping yet".
- Problems: `echo "exit=$?"` after a command needs approval; redirect verify
  output to `artifacts/verify<NNN>.txt` and read it with the Grep tool.
- Bugs: none opened or closed.
- Next: Work 305 `digital_race` and `corridor_lap` executors (add to
  `EXECUTORS` in `executors.py`), `/api/circuits`, `/api/corridors` with
  polylines (≥ 50 points, closed loops within 0.5 m). Telemetry for
  `corridor_lap` must include `x_m` and `y_m`.
