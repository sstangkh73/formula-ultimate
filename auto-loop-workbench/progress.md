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
- [Resolved, Work 306; test changed by the owner session in 3327812] docs/problem_reports/2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md: `tests/test_workbench_runs.py::test_unmapped_study_fails_with_message` asserts that the real `corridor_lap` study has no model mapping, so mapping it breaks Gate 2; the file is protected (introduced in 3c471a7/Work 304, fix needs a human, planned as Work 306)

- [Resolved] docs/problem_reports/2026-11-29_308_bridge-test-resolves-wsl-bash.md (fixed in Work 321, owner session): `tests/test_workbench_loop_failover.py::CodexBridgeTest` runs `shutil.which("bash")`, which in the runner's environment is the WSL launcher (`WindowsApps\bash.EXE`) that cannot open a Windows path, so Gate 2 fails in every runner verify (introduced in dbb2904/Work 307, needs the owner; opened in Work 308)

- [Resolved] docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md (fixed in Work 321, owner session): `tests/test_repository_contract.py::test_every_english_markdown_has_a_thai_companion` scans the gitignored `ui/node_modules` and fails 177 subtests on vendored READMEs, so the full verify cannot pass once UI dependencies are installed (conflict between 6b2d4cd and a468cfd/Work 300; needs the owner; opened in Work 312)

- [Resolved] docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md: `ui/src/params/ParameterForm.test.tsx` fails (`param-error-mass` not found) on the first `npm --prefix ui run test` after `ui/node_modules` moves back, passes on rerun; seen in Work 315 and Work 319 (form reset effect from 2bcbdf6/Work 314; opened in Work 319, fixed in Work 320)

- [Resolved] docs/problem_reports/2026-11-29_323_work-area-grid-hides-viewport.md: `.fu-work-area` had 3 column tracks for 5 children (two splitters), so the centre column wrapped into a 280 px column and the viewport was 0 px high; Gate 5 `CAD-style shell is complete` failed (introduced in d385b34/Work 313, fixed in Work 323)
- [Resolved] docs/problem_reports/2026-11-29_324_catalogue-lazy-import-deadlock.md: concurrent first `/api/circuits` + `/api/corridors` requests raised an import `_DeadlockError` / `KeyError: 'formula_ultimate.physics'` in the lazy imports of `src/formula_ultimate/workbench/catalogues.py` → HTTP 500 (introduced in 2f6e852/Work 305, fixed in Work 324)
- [Resolved] docs/problem_reports/2026-11-29_328_stale-run-shortcut-handler.md: `useShortcuts` re-bound its `keydown` listener in a passive effect, so a key pressed right after a commit called the previous render's `onRun` (flaky `starts from the r shortcut` test; introduced in d385b34/Work 313, fixed in Work 328)

## Needs a human decision

- **Resolved 2026-11-29 in Work 326 (owner session):** `test-results` and
  `playwright-report` are now excluded by the bilingual test. Stop moving
  `ui/test-results` aside. The bullet below is kept as history.
- **Gate 2 fails after a failed Gate 5 (seen in Work 323).** Playwright
  writes `ui/test-results/<test>/error-context.md` for each failed e2e test;
  `tests/test_repository_contract.py` (protected) does not exclude
  `test-results`, so the next Gate 2 fails with `Missing Thai companion for
  ui\test-results\...\error-context.md`. Recommendation: add
  `"test-results"` and `"playwright-report"` to `excluded_parts`.
  **Workaround until then:** before Gate 2, run
  `mv ui/test-results artifacts/<name>` (gitignored generated output). The
  problem goes away once every Gate 5 test passes.

- **Resolved 2026-11-29 in Work 321 (owner session): reports 308 and 312.**
  The bilingual test now excludes `node_modules`, and the bridge test uses
  Git Bash. Stop parking `ui/node_modules`: run the full verify with it in
  place. The two bullets below are kept as history.
- **Gate 2 fails whenever `ui/node_modules` exists (opened Work 312).** See
  the open 312 report. Recommended: add `"node_modules"` to `excluded_parts`
  in `tests/test_repository_contract.py`. Junctions do not help (Python 3.14
  `rglob` follows them) and real symlinks need a privilege this account lacks.
  **Interim procedure for every iteration until fixed:** before Gates 1–2 run
  `mv ui/node_modules artifacts/ui-node_modules-parked`, run
  `verify.ps1 -RegressionOnly`, then
  `mv artifacts/ui-node_modules-parked ui/node_modules` and run Gate 3
  (`python -m unittest discover -s auto-loop-workbench/acceptance`) and Gate 4
  (`npm --prefix ui run build && npm --prefix ui run test`) directly. If you
  find `artifacts/ui-node_modules-parked` at the start of an iteration, move
  it back first. The full verify (and the runner's) will keep failing Gate 2
  until the owner acts.

- **Runner verify fails Gate 2 on the Codex bridge test (opened Work 308).**
  See the open 308 report. The test and the runner are protected. Options:
  make the test prefer Git Bash (recommended), or put
  `C:\Program Files\Git\usr\bin` before `WindowsApps` on the runner `PATH`.
  Gate 2 passes in the agent's shell, so the loop keeps committing.

- **`corridor_lap` is blocked by a protected test.** See the open report
  above. Recommended: the owner changes that test to inject an unmapped
  executor (`executors={**EXECUTORS, "corridor_lap": _not_mapped}`), or
  allows the loop to make that one edit as Work 306. Until then the loop
  skips the `corridor_lap` executor and continues with later plan items.
  When the test no longer names `corridor_lap`, the next iteration does
  Work 306: register the `corridor_lap` executor (notes in the Work 305 log).
- **Owner decision, 2026-11-29: the loop makes the edit.** The project owner
  answered "Let the loop fix it". As Work 306, following the bug rule, the
  loop may change `tests/test_workbench_runs.py::test_unmapped_study_fails_with_message`
  so that it injects its own unmapped placeholder executor instead of relying
  on the real `corridor_lap` study, then register the `corridor_lap`
  executor in the same work item. This permission covers only that one test
  in that one file, which the loop itself added in Work 304 (`3c471a7`). Every
  other existing test stays protected. Record the permission in the Work 306
  plan, result and commit body, and resolve the 306 problem report.
- **Update, same day: the test edit is already done.** The runner protects
  every tracked test at preflight, so a loop edit would trip the guard.
  Claude made the edit in the owner session instead: the test now injects its
  own `not_mapped` placeholder (16 runs tests OK). Work 306 only registers the
  `corridor_lap` executor, cites this commit, and resolves the 306 report. Do
  not edit `tests/test_workbench_runs.py`.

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

### Work 305: `digital_race` executor, circuit and corridor catalogues, Completed

- Done: `run_digital_race_study` and `digital_race_inputs` in
  `executors.py` (three sectors 0.3/0.4/0.3, one pace for every lap, weather
  from the middle lap, one traffic event at lap index 1 sector 0),
  `workbench/catalogues.py` (`list_circuits`, `list_corridors` with polylines
  from `integrate_corridor`, spacing min(2 m, length/49)), `GET /api/circuits`,
  `GET /api/corridors`, `tests/test_workbench_digital_race.py` (10 tests),
  `tests/test_workbench_catalogues.py` (5 tests).
- Who: Claude (Codex not used; the item needed model exploration and timing).
- Gates: 1 PASS, 2 PASS (`Ran 1220 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`failures=9`, down from 12; circuits, corridors and the
  `digital_race` run now pass). Gates 4 and 5 not reached.
- Problems: `corridor_lap` is blocked by a protected test (see "Needs a human
  decision" and the open bug). The plan row was split, and the loop goes on.
- Notes for the `corridor_lap` executor (Work 306 once unblocked): load the
  chain as `scripts/experiments/run_integrated_lap_gate.py` does, from
  `config/vehicle/integrated_level0_lap_gate_v1.json`, and override `lap`
  fields from the parameters. Corridor fixed to `synthetic_circle_left_r50`.
  Use `sample_stride=1`. The reference run takes 43 s wall time for 22.1 s
  simulated. dt 0.01 s gives DNF `shaft_connection_failure`, and throttle
  ≥ 0.5 gives DNF `differential_branch_overspeed`, so keep the reference
  defaults. Car x/y: `px − e·sin h`, `py + e·cos h` from `step.projection`.
  Speed: `spatial_distance_m / time_step_s`. Model status `failed`
  (energy residual) or outcome `invalid` → workbench `invalid`; DNF →
  `completed` with outcome `DNF`; `lap_time_s` only when finished.
- Bugs: opened `2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`.
- Next: Work 306 setups (save/list, persisted) and run comparison
  (`POST/GET /api/setups`, `GET /api/compare`). Use the next free number;
  if the human has fixed the test by then, do the `corridor_lap` executor
  first.

### Work 307: agent failover and wait-and-resume (owner session), Completed

- Done: when Claude is out of quota, Codex leads the iteration and the runner
  commits for it from `.loop/codex-commit/` after checking the request and
  running `verify.ps1 -RegressionOnly`; when Codex is out, `tools/codex.sh`
  exits 75 and Claude writes the code; when both are out, the runner waits
  for the earliest reset and continues. Tests:
  `tests/test_workbench_loop_failover.py`.
- Who: Claude (interactive session with the project owner).
- Numbering: 307 is taken by this item. Work 306 (the `corridor_lap`
  executor) is still free and comes next; after it, use the next free number
  (308).

### Work 306: `corridor_lap` executor, Completed

- Done: `run_corridor_lap_study`, `corridor_lap_inputs` and the cached model
  chain in `workbench/executors.py`; `EXECUTORS["corridor_lap"]` is mapped;
  `tests/test_workbench_corridor_lap.py` (7 tests). The 306 problem report is
  resolved.
- Who: Codex wrote the executor and tests from Claude's spec
  (`artifacts/codex306_task.md`, log `.loop/codex/20261129-011952.log`).
  Claude reviewed the diff, fixed the zero-gain test (the model gives DNF
  `differential_branch_overspeed`, not `corridor_departure`) and the HTTP
  status check (201 or 202), and wrote the docs and the commit.
- Gates: 1 PASS, 2 PASS (`Ran 1240 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`failures=7`, down from 9; all are 404s from setups, compare,
  sweeps, optimizer and assistant). The `corridor_lap` subtests pass. Gates 4
  and 5 not reached.
- Problems: Codex's sandbox cannot write the test run directory, so it
  marked the item `Stopped` and wrote result files of its own. Claude deleted
  them and reran the tests outside the sandbox. Tell Codex in future specs not
  to write work logs or change plan status, and to report sandbox-blocked tests
  as "not run".
- Earlier verify (`last-verify.txt`, 01:16): `test_bridge_has_quota_exit_code`
  failed with `/bin/bash: ...codex.sh: No such file or directory`. It did not
  reproduce in either verify run this iteration. The likely cause is that
  `bash` resolved to the WSL launcher in that runner environment. If it comes
  back, open a bug report (the test is protected, so the fix is to the
  environment or needs the owner).
- `codex.sh` usage: pass a short task that points to a spec file under
  `artifacts/`. The Bash tool rejects `"$(cat file)"`.
- Bugs: resolved `2026-11-28_306_runs-test-locks-corridor-lap-unmapped.md`.
- Next: Work 308 setups (save/list, persisted) and run comparison
  (`POST/GET /api/setups`, `GET /api/compare`). 307 is taken.

### Work 308: setups and run comparison, Completed

- Done: `workbench/setups.py` (`SetupStore`, persisted under
  `data_dir/setups/`), `workbench/compare.py` (`compare_runs`, 2 to 10 runs
  of one study, `null` deltas never turned into 0), `POST/GET /api/setups`,
  `GET /api/setups/{id}`, `GET /api/compare`,
  `tests/test_workbench_setups_compare.py` (6 tests).
- Who: Codex wrote the modules, routes and tests from
  `artifacts/codex308_task.md` (log `.loop/codex/20261129-015129.log`).
  Claude reviewed, strengthened the tests and wrote the docs.
- Gates: 1 PASS, 2 PASS (`Ran 1246 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`failures=5`, down from 7; `test_setups` and `test_compare` pass;
  left: sweeps, optimizer, assistant). Gates 4 and 5 not reached.
- Problems: the runner's verify (01:49) failed Gate 2 on
  `test_bridge_has_quota_exit_code` again. Cause found: WSL `bash` launcher
  first on the runner `PATH`. Reported for the owner (see Bugs).
- Bugs: opened `2026-11-29_308_bridge-test-resolves-wsl-bash.md`.
- Next: Work 309 parameter sweeps, 1D and 2D, at most 400 points, values
  validated (422), `POST /api/sweeps`, `GET /api/sweeps/{id}`; run points
  through `RunManager` so each has a `run_id`.

### Work 309: parameter sweeps, Completed

- Done: `workbench/sweeps.py` (`SweepManager`, `SweepValidationError`,
  `MAX_SWEEP_POINTS = 400`; every grid cell is a real run through
  `RunManager.submit`; only the definition is persisted under
  `data_dir/sweeps/`, status and points are derived live from run records),
  `POST /api/sweeps` (202), `GET /api/sweeps`, `GET /api/sweeps/{id}`,
  `tests/test_workbench_sweeps.py` (6 tests).
- Who: Codex wrote the module, routes and tests from
  `artifacts/codex309_task.md` (log `.loop/codex/20261129-021913.log`).
  Claude reviewed and sent the tests back once (missing spec cases, one case
  testing the wrong error); Codex fixed them from `artifacts/codex309_fix.md`
  (log `.loop/codex/20261129-022334.log`). Claude ran the tests.
- Gates: 1 PASS, 2 PASS (`Ran 1252 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`failures=2`, down from 5; `test_sweeps` passes; left:
  `test_optimizer`, `test_assistant`). Gates 4 and 5 not reached.
- Decisions: sweep `status` is `completed` once every point is terminal,
  even if points failed; failed points keep `null` `metric_value`. Grid size
  is checked before per-value validation.
- Problems: Codex's first tests were thin; spell out each test case in the
  spec and review the test file, not only the module. Codex still cannot run
  tests in its sandbox.
- Bugs: none opened or closed. The 308 bridge-test report stays open (the
  runner's `last-verify.txt` 02:17 still fails Gate 2 on it).
- Next: Work 310 seeded optimizer (`POST/GET /api/optimizations`, numpy
  only, variable bounds inside study bounds or 422, budget includes the
  baseline, `best` no worse than `baseline`, same request → same `best`).
  Run evaluations through `RunManager` so each has a `run_id`; reuse the
  sweep pattern (definition persisted, live view) but the optimizer must run
  sequentially in a background thread since each step depends on results.

### Work 310: seeded optimizer, Completed

- Done: `workbench/optimizer.py` (`OptimizationManager`,
  `OptimizationValidationError`, budget 2 to 200, 1 to 8 variables; baseline,
  seeded uniform exploration, then a (1+1) ES; every evaluation is a real run
  through `RunManager`, persisted after each step under
  `data_dir/optimizations/`; interrupted records reload as `failed`),
  `POST /api/optimizations` (202), `GET /api/optimizations`,
  `GET /api/optimizations/{id}`, `tests/test_workbench_optimizer.py`
  (10 tests).
- Who: Codex wrote the module, routes and tests from
  `artifacts/codex310_task.md` (log `.loop/codex/20261129-025140.log`).
  Claude reviewed, fixed the projected baseline not being stored or used
  (caught before commit, so no problem report), and strengthened the tests.
- Gates: 1 PASS, 2 PASS (`Ran 1262 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (`failures=1`; `test_optimizer` passes; only `test_assistant`
  left). Gates 4 and 5 not reached.
- Problems: Codex's sandbox could not run Python or git (`EPERM`); Claude
  ran all tests. Spelling out every test case in the spec worked well.
- Bugs: none opened or closed. The 308 bridge-test report stays open.
- Next: Work 311 AI assistant (`POST /api/assistant/explain`; provider from
  `FU_ASSISTANT_PROVIDER` (`fake`, `anthropic`), default `anthropic` when
  `ANTHROPIC_API_KEY` is set, else 503 whose detail names
  `ANTHROPIC_API_KEY`; model from `FU_ASSISTANT_MODEL`, default
  `claude-sonnet-5-5`; suggestions validated against the study bounds;
  `evidence_note` says suggestions are untested until run; unknown run 404).
  Read the env vars per request (the acceptance test sets them after
  `create_app`). Tests must not call the network: inject a fake client for
  the `anthropic` provider.

### Work 311: AI assistant, Completed (Phase 1 done)

- Done: `workbench/assistant.py` (`select_provider`, `check_suggestions`
  that never clamps and lists refused items in `rejected_suggestions`,
  offline `fake_explain`, `anthropic_explain` via the official SDK with an
  injectable client, `explain_run`), `POST /api/assistant/explain` (404,
  409 run not finished, 422, 502 provider failure, 503 no provider),
  `create_app(..., assistant_client_factory=None)`,
  `tests/test_workbench_assistant.py` (8 tests).
- Who: Codex wrote the module, route and tests from
  `artifacts/codex311_task.md` (log `.loop/codex/20261129-032100.log`).
  Claude reviewed, mapped client-construction errors to 502, and added the
  missing spec test cases (rejection reasons, HTTP anthropic and 502 paths).
- Gates (full verify, `artifacts/verify311.txt`): 1 PASS, 2 PASS
  (`Ran 1270 tests`, `OK (skipped=11)`), 3 PASS (`Ran 14 tests`, `OK`),
  4 FAIL as expected (`ui/package.json missing`), 5 not reached.
- Problems: the claude-api skill failed to load; the SDK call shape was
  checked with `inspect.signature` on the installed `anthropic` 1.8.0. The
  live Anthropic call is untested (no key in tests).
- Bugs: none opened or closed. The 308 bridge-test report stays open.
- Next: Work 312, Phase 2 plan row "309": scaffold `ui/` (Vite, React,
  TypeScript, Vitest, `@playwright/test` dev dependency), design tokens,
  dark theme, API client; FastAPI serves `ui/dist`. Claude installs the
  packages with exact versions first (`npm --prefix ui install --save-exact`)
  and commits the lockfile; Codex then writes the app code and tests.

### Work 312: UI scaffold, Completed (Phase 2 started)

- Done: `ui/` with Vite 8.4.0, React 19.3.1, TypeScript 5.9.3, Vitest 5.1.2,
  jsdom, Testing Library, `@playwright/test` 1.65.1 (exact versions,
  lockfile committed); dark theme tokens with WCAG luminance helper and
  `--fu-*` CSS variables; typed API client for every `GOAL.md` endpoint
  (`ApiError`, `pollUntilTerminal`); placeholder `App` (study select,
  `claim-badge`, visible API errors); 9 Vitest tests;
  `tests/test_workbench_static_ui.py` (2 tests, FastAPI serves `ui/dist`
  without shadowing `/api`).
- Who: Codex wrote the UI files and tests from `artifacts/codex312_task.md`
  (log `.loop/codex/20261129-035014.log`). Claude installed packages,
  reviewed, fixed the study select (it had a disabled empty placeholder
  option, so not every option value was a study id) and wrote the docs.
- Gates: 1 PASS, 2 PASS only with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`); with it present Gate 2 fails 177 subtests (see Bugs).
  3 PASS (`Ran 14 tests`, `OK`). 4 PASS (build OK, `Tests 9 passed`).
  5 not run (shell test ids not built yet).
- Problems: Codex's sandbox cannot run vitest (`spawn EPERM`). The Bash tool
  refuses `$?` in commands; use `a && b` instead.
- Bugs: opened `2026-11-29_312_bilingual-test-scans-ui-node-modules.md`.
- Next: Work 313, plan row "310": CAD layout shell (app menu, quick access,
  workspace switcher with the five `workspace-*` buttons, ribbon with
  `ribbon-group`s per workspace, browser tree, viewport with svg, `view-cube`,
  `nav-bar`, property panel, bottom panel tabs, timeline, status bar,
  splitters, shortcuts). Read `auto-loop-workbench/acceptance/e2e/workbench.spec.ts`
  for the exact test ids. Plan says icons from Lucide: Claude installs
  `lucide-react` (exact version) first.

### Work 313: CAD layout shell, Completed

- Done: `lucide-react` 1.83.0 installed (exact, lockfile committed);
  `ui/src/shell/*` with every shell `data-testid` from `GOAL.md` (app menu,
  quick access, five workspace buttons, ribbon groups per workspace in
  `workspaces.ts`, browser tree, viewport svg with `view-cube` and `nav-bar`,
  property panel with `study-select` and `claim-badge`, bottom tabs,
  timeline, status bar with `run-status` = `idle`), splitters, shortcuts
  (`r`, `Escape`, `f`; ignored in inputs); `Shell.test.tsx` (10 tests).
- Who: Codex wrote everything from `artifacts/codex313_task.md` (log
  `.loop/codex/20261129-043101.log`) and the review fixes from
  `artifacts/codex313_fix.md` (log `.loop/codex/20261129-043726.log`:
  reformatted one-line components, single viewport transform state so `f`
  resets it, Escape stops once). Claude installed the package, specified,
  reviewed and wrote the docs.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (`Tests 19 passed`).
  5 not run.
- Problems: Codex wrote stray `docs/work_logs/..._314_...` files although told
  not to; Claude deleted them. Tell Codex again: "do not create work logs".
  The session's permission settings refuse `pwsh -File <own script>`,
  `cp -r` and `cd ... && git`; an Edge smoke of the first e2e test could not
  be run. `verify.ps1` itself is allowed.
- Bugs: none opened or closed (both review bugs were in uncommitted code).
- Next: Work 314, plan row "311": schema-driven property panel
  (`param-<name>` inputs, `unit-<name>`, `param-error-<name>` on blur for
  out-of-bounds or non-number, disables `run-button`; OK/Cancel), real
  run/stop via the API client (`run-button`, `stop-button`, `run-status`
  text = run status, `run-history` with one `run-item` per run, poll until
  terminal), wired into `Shell`'s `onRun`/`onStop` (shortcut `r` already
  calls `onRun`). Keep `App.test.tsx` passing (no extra `<option>`s).

### Work 314: schema-driven parameter panel, run/stop, run history, Completed

- Done: `ui/src/params/` (validation that never clamps, grouped
  `ParameterForm` with `param-<name>`, `unit-<name>`, `param-error-<name>`,
  `run-seed`, OK/Cancel), `ui/src/run/useRunManager.ts` (createRun, poll
  `getRun` at `pollIntervalMs`, busy ref against double submit, honest Stop:
  `stopped watching (server run not cancelled)` since there is no cancel
  endpoint), wired into `Shell`/`PropertyPanel` (`run-button`,
  `stop-button`), `StatusBar` (`run-status` = status text, last error) and
  `BrowserTree` (`run-history` / `run-item`). 15 new Vitest tests.
- Who: Codex wrote it (`artifacts/codex314_task.md`, log
  `.loop/codex/20261129-051301.log`) and the review fixes
  (`artifacts/codex314_fix.md`, log `.loop/codex/20261129-051920.log`:
  `intervalMs: 0` busy-polling, late poll overwrote Stop status, double
  submit, `console.log` instead of Console tab, effect deps, missing tests).
  Claude specified, reviewed, guarded the catch path of a stopped poll, and
  wrote the docs.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 34 passed`). 5 not run.
- Problems: the Bash tool's working directory moved into `ui/src/run` after
  a `cd` inside a command, and `pwsh -File` with a relative path then failed
  (exit 64); `cd "C:/Formula Ultimate"` alone fixes it. Combined commands
  with `pwsh` or `$?` need approval; run them alone.
- Bugs: none opened or closed (the review defects were in uncommitted code).
- Next: Work 315, plan row "312": `telemetry-chart` (svg) in the Telemetry
  tab from `GET /api/runs/{id}/telemetry` with one shared cursor and event
  markers, Residuals tab (text contains "residual", out-of-tolerance
  highlighted, from run metrics such as `maximum_abs_energy_residual_j`),
  Console tab, Replay tab with `replay` metadata and the 64-hex
  `result_sha256`. Shows the last completed run.

### Work 315: telemetry charts, Residuals, Console and Replay tabs, Completed

- Done: `ui/src/results/` (telemetry helpers, `TelemetryChart` with channel
  checkboxes, one SVG strip per channel, shared cursor and readout, lap/end
  markers; `ResidualsPanel` with UI display tolerances J 1.0, m 1e-3,
  rad 1e-6, 1 1e-6, labelled as not a validation criterion; `ReplayPanel`
  with full `result_sha256`), wired into `BottomPanel` and `Shell` (result
  run = last terminal run, one `getTelemetry` per finished run, errors in
  the tab and Console). 11 new Vitest tests (45 total).
- Who: Codex wrote it (`artifacts/codex315_task.md`, log
  `.loop/codex/20261129-055128.log`) and the review fixes
  (`artifacts/codex315_fix.md`, log `.loop/codex/20261129-055733.log`:
  crash when a later run lacks a selected channel, duplicate telemetry
  fetch, failing test query, missing integration test, one-line JSX).
  Claude specified, reviewed, added a missing `afterEach(cleanup)`, wrote
  the docs. Codex also edited `ui/src/api/types.ts` (type-only) despite the
  spec; accepted.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 45 passed`). 5 not run.
- Problems: one UI test run (right after moving `ui/node_modules` back)
  showed `1 failed | 44 passed`, name not captured; 11 later runs passed.
  If it recurs, capture the output to `artifacts/` and treat it as a flaky
  test bug (suspect a `waitFor` 1 s timeout on a cold cache). Codex's vitest
  still cannot spawn (`EPERM`); always run the tests yourself. Commands
  with `$?`, `&` or `for` loops need approval; write output to files instead.
- Bugs: none opened or closed.
- Next: Work 316, plan row "313": Circuit workspace with catalogue cards
  (`GET /api/circuits`) and a 2D `track-map` (svg with a `path`) from
  `GET /api/corridors` polylines, and the `corridor_lap` car path (`x_m`,
  `y_m` telemetry) coloured by speed. Read e2e spec for `track-map` use.

### Work 316: Circuit workspace, catalogue cards and 2D track map, Completed

- Done: `ui/src/circuit/` (`geometry.ts` projection with one px/m scale and
  y up, path strings, speed segments that break on null, 3-stop speed
  colour; `TrackMap.tsx` `track-map` svg with centreline, car path coloured
  by `speed_mps`, m/s legend, zoom-aware scale bar, corridor claim level;
  `CircuitCatalogue.tsx` corridor toggle buttons and `circuit-card`s with the
  "no centreline" note). `Viewport` takes optional `content`; `Shell` loads
  circuits and corridors once on the first Circuit-workspace entry and
  selects a completed `corridor_lap` run's `replay.corridor_id`. 12 new
  Vitest tests (57 total).
- Who: Codex wrote it (`artifacts/codex316_task.md`, log
  `.loop/codex/20261129-063005.log`). Claude specified, reviewed and fixed
  after review (`artifacts/trackmap_patch.py`): scale bar ignored zoom and
  overflowed the viewBox, no-speed fallback joined across null samples,
  legend overlapped the view label, two wrong Codex assertions; added two
  tests. Codex again edited `ui/src/api/types.ts` (type-only); accepted.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 57 passed`). 5 not run.
- Problems: the Bash tool rejects commands with `$?`, `$(...)` or `${...}`
  inside quotes; pass Codex a short prompt pointing at the task file
  (`bash auto-loop-workbench/tools/codex.sh "Your full task specification is
  in the file artifacts/codexNNN_task.md ..."`) and write patch scripts with
  the Write tool. No flaky UI test this time.
- Bugs: none opened or closed.
- Next: Work 317, plan row "314": 3D viewport with three.js (Claude installs
  an exact version with `npm --prefix ui install --save-exact three@<v>` and
  `@types/three`), view cube and nav bar driving the 3D camera, and the
  Timeline replaying a run (scrub time moves the car on the track map / 3D
  view). Keep the default Simulate viewport `g` transform that
  `Shell.test.tsx` reads.

### Work 317: 3D viewport, view cube and nav bar, timeline replay, Completed

- Done: `three` 0.187.0 and `@types/three` 0.187.0 (exact, lockfile).
  `ui/src/viewport3d/` (`scene.ts`: `cameraPose` TOP/FRONT/RIGHT with zoom
  and pan, `pathSegmentArrays` breaking on null, `carSample`;
  `TrackView3D.tsx`: on-demand three.js render with injectable
  `RendererFactory`, visible `view3d-unavailable` on WebGL failure).
  Circuit workspace has `view-mode-2d` / `view-mode-3d` (2D default); view
  face lifted into `Shell` (controlled `Viewport`); `Timeline` plays, steps
  and scrubs `time_s` (`timeline-time`), and the `car-marker` follows it on
  the 2D map and in 3D. 10 new Vitest tests (67 total).
- Who: Codex wrote it (`artifacts/codex317_task.md`, log
  `.loop/codex/20261129-070324.log`) and the review fixes
  (`artifacts/codex317_fix.md`, log `.loop/codex/20261129-070945.log`):
  first pass had no tests at all, rebuilt every geometry each timeline tick,
  spread `Math.min`. Claude installed packages, specified, reviewed, wrote
  the docs.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK with Vite
  chunk-size warning 800 kB, `Tests 67 passed`). 5 not run.
- Problems: Codex skipped a whole spec section (tests) and still reported
  success; always compare the test count. The real WebGL path is not yet
  exercised (jsdom fake renderer); check it when Gate 5 runs. New tests are
  dense one-liners (style only).
- Bugs: none opened or closed.
- Next: Work 318, plan row "315": setups save/load and diff (`POST/GET
  /api/setups`), run comparison overlay with deltas (`GET /api/compare`).

### Work 318: setups save/load/diff, run comparison with deltas and overlay, Completed

- Done: `ui/src/setups/` (`diff.ts` parameter diff rows and study filter;
  `SetupsPanel.tsx` `setups-panel` with `setup-name`/`setup-save` (blocked
  with form errors), `setup-item`/`setup-load`, `setup-diff-a`/`-b` and the
  `setup-diff` table), `ui/src/results/` (`overlay.ts` shared-range overlay
  paths; `ComparePanel.tsx` `compare-panel` with `compare-select-<run_id>`
  (one study, 2..10 runs), `compare-run`, `compare-table` with deltas and `—`
  for null, `compare-parameters`, `compare-channel`/`compare-overlay`).
  `Shell` shows SetupsPanel in the Setup workspace (list loaded on first
  entry and after each save; load fills draft and applied) and ComparePanel
  in the Results workspace. 15 new Vitest tests (82 total).
- Who: Codex wrote it (`artifacts/codex318_task.md`, log
  `.loop/codex/20261129-074306.log`). Claude specified, reviewed and fixed
  after review: compare columns followed the live ticks instead of the
  compared ids (regression test added), empty changed-parameters table,
  stale request clearing loading, dense JSX, duplicate `.fu-num` rule, save
  test did not check the reload.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK with the
  chunk-size warning, `Tests 82 passed`). 5 not run.
- Problems: none new. Bash tool rejects `$?` in commands; use `&& echo OK`.
- Bugs: none opened or closed.
- Next: Work 319, plan row "316": sweep panel (`POST /api/sweeps`, poll
  `GET /api/sweeps/{id}`) with `sweep-start` and `sweep-result`, and a
  heatmap (2D) or line (1D) of the primary metric. Read the e2e spec for how
  `sweep-start`/`sweep-result` are used before writing the Codex task.

### Work 319: sweep panel and primary-metric heatmap, Completed

- Done: `ui/src/sweep/` (`grid.ts` linspace, ±20 % default axes clamped to
  bounds, axis validation with the 400-point limit, direction-aware colour,
  `heatmapCells` in API row-major order `index = i0*len(axis1)+i1`;
  `SweepPanel.tsx` `sweep-panel`/`sweep-start` in the Simulate property
  panel; `SweepResult.tsx` `sweep-result` in the Simulate viewport with
  `sweep-status`, 1D `sweep-line`, 2D `sweep-heatmap`/`sweep-cell`,
  `sweep-best`, `sweep-table`, `sweep-close`). Shell POSTs and polls with a
  generation counter and cleared timeouts; ribbon "1D/2D sweep" set the axis
  count. 10 new Vitest tests (92 total).
- Who: Codex wrote it (`artifacts/codex319_task.md`, log
  `.loop/codex/20261129-081638.log`) and the review fixes
  (`artifacts/codex319_fix.md`, output `artifacts/codex319_fix_out.txt`):
  swapped heatmap rows/columns hidden by a 2×2 test, a bare `J` unit span
  that broke the protected `Shell.test.tsx` (`getByText('J')`), drafts reset
  on every form edit, 2D forced to 1D before studies loaded, browser-tree
  study change did not clear the sweep, uncleared poll timeouts, dense JSX,
  wrong test arithmetic and timing. Claude specified, reviewed, wrote docs.
  Codex again edited the plan files (set `Stopped` because it cannot run
  Vitest) and wrote result drafts; Claude restored the plan and rewrote the
  results. Tell Codex explicitly not to touch `docs/`.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK with the
  chunk-size warning, `Tests 92 passed`; see the flaky run below). 5 not run.
- Problems: first Vitest run after moving `node_modules` back failed
  `ParameterForm.test.tsx` (`param-error-mass` not found), 3 reruns passed.
  Second occurrence (first in Work 315), so opened report 320. The e2e spec
  clicks `sweep-start` in the Simulate workspace right after a run, so the
  sweep UI must stay there.
- Bugs: opened `2026-11-29_320_parameterform-test-flaky-first-run.md`.
- Next: Work 320, bugs first: fix the flaky ParameterForm test in UI code
  (test file protected; reproduce with a cleared Vite/Vitest cache, check
  whether the Shell `[study]` reset effect clears `touched` late), with a
  new regression test. Then Work 321, plan row "317": AI Tune workspace
  (`optimizer-start`, live progress, `optimizer-best`; `assistant-explain`,
  `assistant-text`, provider shown, suggestion → new run).

### Work 320: parameter form reset race (bug 320), Completed

- Done: root cause confirmed in `ui/src/shell/Shell.tsx`: the form state
  was reset in a passive `useEffect([study])`, so the first commit with a
  study showed an empty draft and the late effect overwrote the user's first
  change and cleared `touched`. Now a render-phase reset guarded by
  `formStudyKey`, keyed on `study_id` (a refetch with the same id keeps
  edits). New `ui/src/params/ParameterFormReset.test.tsx` (3 tests, 2 fail
  on the old Shell).
- Who: Codex wrote the fix and test (`artifacts/codex320_task.md`, log
  `.loop/codex/20261129-085731.log`). Claude found the cause, specified,
  reviewed, proved the test fails on the old code, validated and wrote docs.
  Codex left `docs/` alone this time.
- Gates: 1 PASS, 2 PASS with `ui/node_modules` parked (`Ran 1272 tests`,
  `OK (skipped=11)`), 3 PASS (`Ran 14 tests`), 4 PASS (build OK, Vitest
  `95 passed` in 5 of 5 runs, first with caches cleared, last right after
  the move-back). 5 not run.
- Problems: the Bash tool rejects `for` loops with `$i`; run repeats as
  separate commands.
- Bugs: resolved `2026-11-29_320_parameterform-test-flaky-first-run.md`.
- Next: Work 321, plan row "317": AI Tune workspace (`optimizer-start`, live
  progress, `optimizer-best`; `assistant-explain`, `assistant-text`,
  provider shown, suggestion → new run). Read the e2e spec for the test ids
  first; split into optimizer (321) and assistant (322) if large.

### Work 321: Gate 2 passes in the runner's own verify (owner session), Completed

- Done: `tests/test_workbench_loop_failover.py` finds Git Bash next to `git`
  and never the WindowsApps WSL launcher, and runs `bash -n` on the relative
  path with `cwd=ROOT` (new regression test with WindowsApps first on PATH);
  `tests/test_repository_contract.py` excludes `node_modules`. Reports 308
  and 312 resolved. Regression gates pass with `ui/node_modules` present.
- Who: Claude (interactive session with the project owner).

### Work 322: plan amendment, Phase 5b (owner session), Completed

- Owner request (2026-11-29): the assistant must work with the API of any
  vendor, and the AI must be able to use every internal tool.
- `docs/plans/workbench_ui_v1/PLAN.md` (+ `.th.md`) gained Phase 5b, rows
  317a (provider layer: fake, anthropic, openai, gemini, openai_compatible),
  317b (tool registry for every `/api/` capability, bounded tool-use loop,
  `POST /api/assistant/chat`) and 317c (AI chat panel with tool-call cards).
  Do them after row 317 and before row 318.
- Next: plan row 317 (AI Tune workspace), then 317a, 317b, 317c, using the
  next free work number (323 onward).

### Work 323: work-area grid hid the viewport (bug 323), Completed

- Done: Gate 5 `CAD-style shell is complete` failed (`viewport` hidden).
  Edge probe: `.fu-work-area` had `220px 1fr 280px` for 5 children (two
  splitters), so the centre column wrapped to a 280 px column and the
  viewport was 280×0. `ui/src/shell/Shell.tsx` now uses
  `${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px`; viewport
  770×377. New `ui/src/shell/WorkAreaGrid.test.tsx` (2 tests, both fail on
  the old template).
- Who: Claude wrote the fix and test under the exception rule: both calls of
  `bash auto-loop-workbench/tools/codex.sh "<task>"` were refused by the tool
  permission layer (`This command requires approval`); no Codex log. Spec in
  `artifacts/codex323_task.md`. `verify.ps1` was refused the same way, so
  each gate ran as its own command.
- Gates: 1 PASS, 2 PASS (`Ran 1273 tests`, `OK (skipped=11)`, after moving
  stale `ui/test-results` aside), 3 PASS (`Ran 14 tests`), 4 PASS (build OK,
  `Tests 97 passed (97)`), 5 test 1 PASS (`-g "CAD-style shell"`); other
  Gate 5 tests not rerun, test 5 waits for plan row 317.
- Problems: stale Playwright `error-context.md` breaks Gate 2 (see "Needs a
  human decision"). Gate 5 server log showed an import deadlock in
  `workbench/catalogues.py` on concurrent catalogue requests.
- Bugs: opened and resolved report 323.
- Next: Work 324, bugs first: write the problem report and fix the
  concurrent lazy-import deadlock in `src/formula_ultimate/workbench/catalogues.py`
  (import the physics modules at module load, or guard the lazy import with a
  lock), with a regression test that calls `list_circuits` and
  `list_corridors` from several threads in a fresh interpreter
  (subprocess). Then plan row 317 (AI Tune workspace).

### Work 324: catalogue lazy-import deadlock (bug 324), Completed

- Done: `src/formula_ultimate/workbench/catalogues.py` imports the physics
  loaders at module level instead of inside the functions, so the
  `physics/__init__` import cannot race a direct `physics.corridor` import in
  FastAPI's thread pool. New `tests/test_workbench_catalogue_concurrency.py`
  (3 fresh-interpreter trials, 8 threads each; fails 3 of 3 on the old code).
- Who: Codex wrote the fix and test (`artifacts/codex324_task.md`, log
  `.loop/codex/20261129-110008.log`). Claude reproduced the bug, wrote the
  report and spec, reviewed the diff, proved the test fails on the old code,
  validated and wrote docs. `codex.sh` worked this iteration when given a
  short prompt pointing at the spec file (a long inline `$(cat ...)` prompt
  was refused by the permission layer).
- Gates: 1 PASS, 2 PASS (`Ran 1274 tests`, `OK (skipped=11)`, after moving
  stale `ui/test-results` aside), 3 PASS (`Ran 14 tests`), 4 PASS
  (`Tests 97 passed (97)`), 5 tests 1-4 PASS, test 5 FAIL (`optimizer-start`
  missing, plan row 317). No deadlock in the Gate 5 server log.
  `ui/test-results` moved to `artifacts/ui-test-results-324b` afterwards.
- Problems: the Bash tool refuses `${PIPESTATUS[...]}`, `$?` and `sed -i`;
  use separate commands and the Edit tool.
- Bugs: opened and resolved report 324. Follow-up (not a bug yet):
  `executors.py` and `studies.py` use the same function-level imports.
- Next: Work 325, plan row 317: AI Tune workspace (`optimizer-start`, live
  progress, `optimizer-best`; `assistant-explain`, `assistant-text`,
  provider shown, suggestion → new run). Read
  `ui/e2e-acceptance/workbench.spec.ts` test 5 for the test ids first; split
  into optimizer (325) and assistant (326) if large.

### Work 325: AI Tune workspace (plan row 317), Completed

- Done: optimizer panel (`optimizer-start`, live `optimizer-progress`,
  `optimizer-best` "Best so far"/"Best", baseline and delta, apply best) and
  assistant panel (`assistant-explain`, provider and model, `assistant-text`,
  evidence note, suggestion → new run) in the AI Tune property panel; ribbon
  commands wired. New `ui/src/tune/` with 3 test files (10 tests).
- Who: Codex wrote the implementation and the first tests
  (`artifacts/codex325_task.md`, log `.loop/codex/20261129-121824.log`).
  Claude reviewed with `git diff`, removed dead state, tied the reply to the
  explained run, added an explain generation guard and
  `TuneFailures.test.tsx`. Codex had set the plan `Stopped` because its
  sandbox blocks Vitest workers (`spawn EPERM`); Claude ran the full suite
  outside it.
- Gates: full `verify.ps1` exit 0, `ALL GATES PASSED` (Gate 2 `Ran 1274
  tests` OK, Gate 3 `Ran 14 tests` OK, Gate 4 `107 passed`, Gate 5
  `5 passed`), after moving stale `ui/test-results` to
  `artifacts/ui-test-results-325a` (first verify failed Gate 2 on it).
- Problems: `src/run/useRunManager.test.tsx > starts from the r shortcut`
  failed in 1 of 5 full Vitest runs (`createRun` called 0 times). Suspected
  stale `onRun` in `ui/src/shell/useShortcuts.ts` (handler bound in a passive
  effect). Not yet a report.
- Next: Work 326, bugs first: problem report and fix for the flaky `r`
  shortcut (keep the handler in a ref updated during render or in a layout
  effect, register once), with a regression test that presses `r` right
  after the study loads. Then plan row 317a (provider layer).

### Work 326: exclude Playwright output from the bilingual test (owner session), Completed

- Done: `tests/test_repository_contract.py` excludes `test-results` and
  `playwright-report`, so a failed Gate 5 no longer breaks the next Gate 2.
- Who: Claude (interactive session with the project owner).

### Work 327: acceptance contract for Phase 5b and hand-in (owner session), Completed

- Why: the loop reached "goal met" in iteration 3 of the run started after
  Work 322 (all five gates passed), so it stopped before Phase 5b and the
  hand-in row, which had no acceptance tests.
- Done: new protected acceptance files
  `acceptance/test_workbench_ai_tools.py` (providers, tools, chat; 7 tests),
  `acceptance/test_workbench_handin.py` (start script, bilingual user guide;
  2 tests) and `acceptance/e2e/ai-chat.spec.ts` (AI chat with tool-call cards);
  `GOAL.md` (+ `.th.md`) sections "Assistant providers and tools", "Hand-in"
  and the AI chat test ids; the existing assistant test now clears every
  vendor key before its 503 check.
- Expected state: Gate 3 fails 9 tests (404 for the new endpoints, missing
  hand-in files) until rows 317a, 317b and 319 are built; Gate 5 fails the
  new chat test until row 317c is built.
- Who: Claude (interactive session with the project owner).
- Next: the flaky `r` shortcut test the loop noted (if still seen), then plan
  rows 317a, 317b, 317c, then 318 checks and 319 hand-in, using the next free
  work number (328 onward).

### Work 328: stale keyboard shortcut handler (bug 328), Completed

- Done: `ui/src/shell/useShortcuts.ts` keeps the callbacks in a ref updated
  in `useLayoutEffect` and registers the `keydown` listener once. New
  `ui/src/shell/useShortcuts.test.tsx` (4 tests); the regression test fails
  on the old hook (`expected [ 1 ] to deeply equal [ 2 ]`).
- Who: Codex wrote the fix and tests (`artifacts/codex328_task.md`, log
  `.loop/codex/20261129-142732.log`). Claude found the root cause, wrote the
  report and spec, reviewed the diff, added input cleanup in one test, proved
  the test fails on the old hook, validated and wrote docs.
- Gates: 1 PASS, 2 PASS (`Ran 1274 tests`, `OK (skipped=11)`), 3 FAIL as
  expected (9 Work 327 tests: rows 317a, 317b, 319), 4 PASS run directly
  (build OK, `Tests 111 passed (111)`), 5 not run (verify stops at Gate 3).
- Problems: heredocs with many quotes in one Bash call failed to parse; use
  the Write tool for docs. `cmd; echo $?` chains need approval; run one
  command per call.
- Bugs: opened and resolved report 328.
- Next: Work 329, plan row 317a (provider layer and
  `GET /api/assistant/providers`). Read
  `auto-loop-workbench/acceptance/test_workbench_ai_tools.py` first.

### Work 329: assistant provider layer (plan row 317a), Completed

- Done: new `src/formula_ultimate/workbench/providers.py` (fake, anthropic,
  openai, gemini over `httpx` REST, openai_compatible via
  `FU_ASSISTANT_BASE_URL`; neutral `ToolSpec`/`ToolCall`/`ProviderReply`;
  native tool-call translation; key values scrubbed from errors),
  `GET /api/assistant/providers`, `explain_run` works with every named
  provider, `openai>=2.32` in the `workbench` extra. New
  `tests/test_workbench_providers.py` (9 tests, mocks only).
- Decision: this machine has `OPENAI_API_KEY` set, and the full auto order
  made the existing explain HTTP test call OpenAI for real (502). Explain
  keeps its documented default: `EXPLAIN_AUTO_ORDER = ("anthropic",)`;
  other vendors only when named. The chat endpoint (row 317b) must use the
  full auto order through `resolve_provider_name(requested, environ)`.
- Who: Codex wrote the implementation and tests (`artifacts/codex329_task.md`,
  log `.loop/codex/20261129-151421.log`; tests expanded from
  `artifacts/codex329b_task.md`, log `.loop/codex/20261129-152022.log`).
  Claude reviewed, restored client-creation error wrapping in
  `explain_run`, added `EXPLAIN_AUTO_ORDER` and its regression test, and
  deleted stray Work 330 work logs Codex had written. Codex's sandbox cannot
  run Python with temp dirs (`WinError 5`); Claude ran the tests.
- Gates: 1 PASS, 2 PASS (`Ran 1283 tests`, `OK (skipped=11)`), 3 FAIL as
  expected with 8 failures (was 9): 6 chat/tools tests (row 317b), 2 hand-in
  tests (row 319). Gates 4 and 5 not run (no UI change; verify stops at 3).
- Problems: tell Codex explicitly not to write work logs.
- Bugs: none opened.
- Next: Work 330, plan row 317b: tool registry generated from the HTTP API
  functions (`GET /api/assistant/tools` covering every `/api/` route except
  health and assistant), `POST /api/assistant/chat` with a bounded tool loop
  (`max_tool_calls` 0..12, 422 otherwise; unknown provider 422; unconfigured
  503), scripted fake tool use (study id in message → start run, wait,
  reply with run id and primary metric; else list studies). Split into
  registry (330) and chat (331) if large.

### Work 330: assistant tool registry and chat loop (plan row 317b), Completed

- Done: new `src/formula_ultimate/workbench/tools.py` (20 tools whose
  handlers call the app's own route endpoints, `execute_tool` never raises,
  per-request run budget, Level-0 label on every result), new `chat.py`
  (`run_chat`: `max_tool_calls` 0..12, `max_runs` 0..50, validated before
  provider selection), scripted tool-using `FakeProvider`,
  `GET /api/assistant/tools` and `POST /api/assistant/chat`. New
  `tests/test_workbench_chat.py` (15 tests, mocked OpenAI, compatible,
  Anthropic and Gemini tool calling).
- Who: Codex wrote the code and tests (`artifacts/codex330_task.md`, log
  `.loop/codex/20261129-160841.log`; tests expanded from
  `artifacts/codex330b_task.md`, log `.loop/codex/20261129-161601.log`).
  Claude reviewed and fixed: `runs_started` only from run-starting tools;
  only executed calls in the history (OpenAI needs a tool reply per call id);
  tools stay defined after the limit (Anthropic needs them with tool history);
  fake looks only at this turn's tool results, deterministic study match,
  no `TypeError` on a missing metric.
- Gates: full `verify.ps1` exit 3: 1 PASS, 2 PASS (`Ran 1298 tests`,
  `OK (skipped=11)`), 3 `Ran 23 tests`, 2 failures, both hand-in (row 319);
  all 7 AI-tools tests pass. Gates 4 and 5 not reached (no UI change).
- Problems: Codex's first pass wrote only 4 of the requested tests; check
  test counts against the spec.
- Bugs: none opened.
- Next: Work 331, plan row 317c: AI chat panel in the AI Tune workspace.
  Read `auto-loop-workbench/acceptance/e2e/ai-chat.spec.ts` and the AI chat
  test ids in `GOAL.md` first. Provider picker from
  `GET /api/assistant/providers`, tool-call cards from `tool_calls`, runs
  from `runs_started` linked into run history, Stop button (abort the fetch),
  confirm before a request that could start more than 20 runs (`max_runs`).

### Work 331: AI chat panel in the AI Tune workspace (plan row 317c), Completed

- Done: `useChat` hook owned by `Shell` (transcript and pending request
  survive workspace switches), presentational `ChatPanel` with every GOAL
  AI-chat test id, provider picker (unconfigured disabled, label names its
  key variable), model, max runs (default 5, confirm above 20), Stop (abort),
  one collapsible `tool-call-card` per tool call, `runs_started` fetched and
  added to run history via new `useRunManager.addExternalRun` (dedup by id).
  Client `listProviders()` and `chat(body, signal)`. New
  `ui/src/tune/ChatPanel.test.tsx` (5 tests covering 8 cases).
- Who: Codex wrote code and tests (`artifacts/codex331_task.md`, log
  `.loop/codex/20261129-165636.log`). Claude reviewed and fixed: a provider
  load error hid every later chat error (`providerError ?? error`; Codex's
  own test failed); guarded `JSON.stringify(undefined)` in tool results.
- Gates: `npm --prefix ui run build` 0; `npm --prefix ui run test` 0
  (`116 passed`); full `verify.ps1` exit 3: 1 PASS, 2 PASS (`Ran 1298 tests`,
  `OK (skipped=11)`), 3 only the 2 hand-in failures (row 319). Gate 5 not run.
- Problems: (1) a Bash heredoc that wrote the plan files did not persist;
  plan re-created with the Write tool and annotated. Use the Write tool for
  work logs. (2) In this session Bash commands with `$?`, `cd`, `cp`,
  `git check-ignore` or quoted `$(...)` needed approval; run Codex as
  `bash auto-loop-workbench/tools/codex.sh "Read the file artifacts/<task>.md ..."`.
  (3) A separate Playwright run (`npx playwright test --config e2e-acceptance/playwright.config.ts`
  from `ui/` after copying `acceptance/e2e` to `ui/e2e-acceptance`) needed
  approval, so the AI chat e2e spec is unverified.
- Bugs: none opened (the hidden-error defect was caught before commit).
- Next: Work 332, plan row 318: run the Playwright e2e specs on Edge and fix
  what they find. `verify.ps1` stops at Gate 3 until row 319 exists, so run
  Gate 5 directly as above; if that is not possible, do row 319 (start
  script and user guide) first so verify reaches Gate 5, and record why.

### Work 332: start script and user guide (plan row 319, first half), Completed

- Done: `scripts/run_workbench.ps1` (npm ci when needed, `npm --prefix ui run build`,
  FastAPI check, `python -m formula_ultimate.workbench --host 127.0.0.1 ...
  --static-dir ui/dist`; exit codes 2/3/4/5), new
  `tests/test_workbench_start_script.py` (9 tests), and the bilingual
  `docs/workbench/USER_GUIDE.md` / `USER_GUIDE.th.md`.
- Order: row 319 before row 318, because `verify.ps1` stopped at Gate 3 on the
  missing hand-in files and a separate Gate 5 script needed approval. With
  them in place the full `verify.ps1` reached Gate 5, and all six e2e specs
  passed on Edge, so row 318 needed no code fix (evidence in the Work 332
  result).
- Who: Codex wrote the script and test (`artifacts/codex332_task.md`, log
  `.loop/codex/20261129-173404.log`). Claude reviewed and fixed `Write-Error`
  + `exit N` under `ErrorActionPreference Stop` (it throws, exit 1) with a
  `Stop-Workbench` helper and a test; Claude wrote the guide.
- Gates: full `verify.ps1` exit 0, `ALL GATES PASSED`: 1 PASS, 2 `Ran 1307
  tests` `OK (skipped=11)`, 3 `Ran 23 tests` `OK`, 4 build OK and `116 passed`,
  5 `6 passed`. `-RegressionOnly` exit 0 after the docs.
- Problems: `pwsh -File <own script>` and Bash commands with `echo "$?"` or
  `| grep -v` needed approval; `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 > file 2>&1`
  works, then read the file with the Grep tool.
- Bugs: none opened (the exit-code defect was caught before commit).
- Next: rest of plan row 319: demo setups (e.g. saved through the API into a
  documented demo data dir, or a seeded script under `scripts/`) and
  screenshots under `artifacts/`, then confirm `verify.ps1` exits 0 on the
  clean committed tree.

## Owner session: Works 333-337 (2026-11-29)

- Work 333 (`d3e6897`): `scripts/run_workbench.ps1 -App` opens an Edge app
  window; `scripts/install_workbench_shortcut.ps1` makes a Desktop icon.
- Works 334-335 came from another owner session (in-app API keys, custom
  base-URL providers).
- Work 336 (`6eb994a`): problem report 336, the viewport corner icon covered
  the view; fixed, with the Gate 5 spec `viewport-layout.spec.ts`.
- Work 337: owner amendment, plan Phase 8 (rows 8a-8e) and GOAL section
  "Vehicle models": loadable vehicles (JSON file + optional `.glb`), a demo
  car, the new Level-0 `aero_lap` model with downforce and fuel in litres,
  study `aero_lap_race`, the vehicles API and the Setup-workspace vehicle UI.
  New protected acceptance: `acceptance/test_workbench_vehicles.py` (22 tests,
  all failing until built) and `acceptance/e2e/vehicle.spec.ts` (2 tests).
- Next for the loop: Phase 8 in row order 8a, 8b, 8c, 8d, 8e. Codex writes
  the code, Claude reviews. The 3D model is display only; vehicle values stay
  synthetic and generic. Still open from row 319: demo setups and screenshots.

### Work 338: Level-0 downforce lap model `aero_lap` (plan row 8a), Completed

- Done: new `src/formula_ultimate/physics/aero_lap.py` (corner and top-speed
  closed forms, synthetic four-corner circuit 2800 m x 800 m, about 7039 m,
  forward/backward speed passes with downforce, drag, rolling resistance and
  one mu, fuel in litres with lap-start mass, `fuel_exhausted`, per-lap
  energy residual) and `tests/test_aero_lap.py` (10 tests).
- Who: Codex wrote the model and tests (`artifacts/codex338_task.md`, logs
  `.loop/codex/20261129-224039.log` and `20261129-224517.log`). Claude
  reviewed, sent back missing tests (fuel accounting, speed limits, more-fuel
  trend, exhaustion telemetry) and the default-only circuit name.
- Gates: `tests.test_aero_lap` 10 OK; acceptance `AeroLapPhysics` 4 OK;
  `-RegressionOnly` exit 0 (Gate 1 PASS, Gate 2 `Ran 1340 tests` `OK (skipped=11)`).
  Full verify not run (no API/UI change); Gate 3 vehicle suite still fails
  until 8b/8c.
- Decision: long straights so less downforce raises the maximum speed (the
  acceptance trend); demo vehicle values for 8c can follow the test reference
  (750 kg, CdA 1.1, ClA 3.0, mu 1.6, 400 kW, eff 0.30, 3.2e7 J/L, 0.75 kg/L),
  which uses about 1-30 L per lap.
- Problems: Bash commands chaining `git status`/`pwsh`/`echo $?` needed
  approval, and a Bash heredoc append failed to parse; run commands one at a
  time and append to progress with the Edit tool.
- Bugs: none.
- Next: Work 339, plan row 8b: study `aero_lap_race` in the registry and
  executor (telemetry downsampled to at most 5000 points).

### Work 339: study `aero_lap_race` (plan row 8b), Completed

- Done: `AERO_LAP_RACE` spec (13 parameters, 9 metrics as in GOAL) and
  `aero_lap_inputs` in `workbench/studies.py`; `run_aero_lap_study` and
  `EXECUTORS["aero_lap_race"]` in `workbench/executors.py` (8 telemetry
  channels including `x_m`/`y_m`); new `tests/test_workbench_aero_lap_study.py`
  (11 tests).
- Who: Codex wrote the code and tests (`artifacts/codex339_task.md`, log
  `.loop/codex/20261129-231806.log`). Claude chose the defaults from a model
  probe (`artifacts/probe339.py`, about 3.6 L per lap), reviewed the diff and
  ran all tests. No changes after review.
- Gates: focused `Ran 57 tests` OK; `-RegressionOnly` exit 0 (Gate 1 PASS,
  Gate 2 `Ran 1351 tests` `OK (skipped=11)`); Gate 3 run directly `Ran 45
  tests`, 15 failures, all in `VehicleContract` (404 from `/api/vehicles`, no
  `vehicle_id`: row 8c), down from 18. Full verify not run because it stops
  at Gate 3 anyway.
- Decisions: `fuel_load_l` in [0, 200] L; `race_laps` never rounded
  (non-integer → `invalid`); seed recorded in replay only.
- Problems: `PYTHONPATH=src python ...` needed approval; plain `python ...`
  works.
- Bugs: none.
- Next: Work 340, plan row 8c: vehicle store under `<data_dir>/vehicles/`,
  the GOAL endpoints, `vehicle_id`/`vehicle_name` on runs (422 on a study
  mismatch, 404 for an unknown vehicle), the built-in `demo_vehicle` with a
  `.glb` made by a project script, assistant tools for the new routes. Split
  into store/API (340) and glb/tools (341) if large.

### Work 340: vehicles API and demo car (plan row 8c), Completed

- Done: new `workbench/vehicles.py` (`VehicleStore` under
  `<data_dir>/vehicles/`, file and `.glb` validation, `vehicle_sha256`,
  built-in `demo_vehicle`), new `workbench/demo_model.py` (procedural
  9-mesh low-poly car `.glb`, 29 520 bytes, generated in memory) and
  `scripts/make_demo_vehicle_glb.py`, the seven vehicle routes, `vehicle_id`
  on runs (+ `replay.vehicle_id`/`vehicle_sha256`), seven vehicle assistant
  tools, new `tests/test_workbench_vehicles_store.py` (18 tests). Not split:
  everything fit in one item.
- Who: Codex wrote the code and tests (`artifacts/codex340_task.md`, log
  `.loop/codex/20261129-235218.log`) and the review fixes
  (`artifacts/codex340_fix.md`, log `.loop/codex/20261130-000049.log`).
  Claude found in review: bow-tie box faces in the `.glb`, a vehicle run
  without a `parameters` key using study defaults, no locking, model re-hash
  on every get, dense `;` code; Claude removed a duplicate hash body and a
  redundant lookup and proved the geometry test fails on the old `_box`.
- Gates: full verify exit 5: 1 PASS, 2 `Ran 1369 tests` `OK (skipped=11)`,
  3 `Ran 45 tests` `OK` (whole vehicle and AI-tools suites pass), 4 build OK
  `121 passed`, 5 `7 passed` / `2 failed` (both `vehicle.spec.ts`, row 8d).
  `-RegressionOnly` rerun before commit.
- Problems: Codex's sandbox left empty scratch dirs in `.tmp_test/` in the
  repo root (deleted); its tests could not create temp dirs (`WinError 5`), so
  Claude ran every test.
- Bugs: none opened (review defects were uncommitted).
- Next: Work 341, plan row 8d: vehicle UI in the Setup workspace. Read
  `auto-loop-workbench/acceptance/e2e/vehicle.spec.ts` first. `GLTFLoader`
  from the installed `three` (`three/examples/jsm/loaders/GLTFLoader.js`), no
  new package. Selecting a vehicle selects `aero_lap_race` and fills the form;
  runs send `vehicle_id`; track map for `aero_lap_race` runs.

### Work 341: vehicle UI in the Setup workspace (plan row 8d), Completed

- Done: vehicle API client methods and types, `vehicle_id` on runs from the
  UI, new `ui/src/vehicles/` (panel, three.js `GLTFLoader` 3D view with
  placeholder, helpers), Setup viewport = 3D vehicle view + vehicle panel +
  setups panel, vehicle values survive the study-change form reset, other
  study deselects the vehicle, `track-map` in Simulate for completed
  `aero_lap_race` runs (path from telemetry `x_m`/`y_m`). 7 new Vitest tests.
- Who: Codex wrote the code and tests (`artifacts/codex341_task.md`, log
  `.loop/codex/20261130-010247.log`); its sandbox could not run npm. Claude
  reviewed, added bounding-box camera framing (camera was fixed), fixed the
  fake fetch in `vehicleClient.test.ts` (PUT got the binary GET body), and
  replaced Codex's own edits to the plan status (`Stopped`) and result files.
- Gates: full verify exit 0, `ALL GATES PASSED`: 1 PASS, 2 `Ran 1369 tests`
  `OK (skipped=11)`, 3 `Ran 45 tests` OK, 4 `130 passed`, 5 `9 passed`.
  Decision: the full verify covers Gates 1-2 on the same tree, so no separate
  `-RegressionOnly` run.
- Problems: a Vitest run started in parallel with an edit showed a stale
  failure; run tests only after edits finish. Codex edits work logs even when
  told the task scope; tell it not to touch `docs/work_logs/`.
- Bugs: none.
- Next: Work 342, plan row 8e: "Bring your own car" section in
  `docs/workbench/USER_GUIDE.md` and `.th.md` (file format, 3D model is
  display only, demo walk-through: less downforce, more fuel, compare two
  runs, Level-0/synthetic meaning). Docs only, Codex not needed.
