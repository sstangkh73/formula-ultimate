# Work 314 Result: Schema-Driven Parameter Panel and Run Controls

Thai companion: `2026-11-29_314_workbench-parameter-panel-result.th.md`

Status: Completed

Plan: `2026-11-29_314_workbench-parameter-panel-plan.md`.

## Files changed

- New `ui/src/params/validation.ts`: `parseParameterValue` (finite-number
  check, bounds error naming label, bounds and unit, never clamps),
  `defaultDraft`, `parseSeed` (integer 0 … 2^31−1).
- New `ui/src/params/ParameterForm.tsx`: fieldset per parameter `group`,
  `param-<name>` inputs, `unit-<name>` labels, tooltips with description and
  bounds, `param-error-<name>` after blur or OK, `run-seed`, OK
  (`params-ok`) and Cancel (`params-cancel`).
- New `ui/src/run/useRunManager.ts`: submit through `createRun`, poll
  `getRun` with `pollUntilTerminal` at `pollIntervalMs` (default 500 ms),
  history entries, `statusText`, `busy` ref against double submit, Stop
  that aborts polling and says `stopped watching (server run not cancelled)`
  because the API has no cancel endpoint; late or failed polls after Stop
  cannot change the state of a newer run.
- `ui/src/App.tsx`: client type accepts optional `createRun` / `getRun`;
  optional `pollIntervalMs` prop.
- `ui/src/shell/Shell.tsx`: draft, applied values, seed and touched state;
  `onRun` (logs `Run requested`, blocks with a console line when the draft is
  invalid) and `onStop` (logs `Stop requested`) shared by buttons, ribbon and
  shortcuts.
- `ui/src/shell/PropertyPanel.tsx`: form, run error alert, `run-button`
  (disabled on any invalid value, while busy, or without a study) and
  `stop-button`.
- `ui/src/shell/StatusBar.tsx`: `run-status` shows the run status text,
  current or last run id, last run `error`.
- `ui/src/shell/BrowserTree.tsx`: `run-history` with one `run-item` per run
  (short id, study, status chip).
- `ui/src/shell/shell.css`: form, error, run bar and status chip styles.
- New tests: `ui/src/params/validation.test.ts` (3),
  `ui/src/params/ParameterForm.test.tsx` (3),
  `ui/src/run/useRunManager.test.tsx` (9).

## Decisions

- Stop is honest client-side detachment: there is no cancel endpoint, so the
  UI never claims the server run was cancelled.
- Errors are shown after blur or OK, but `run-button` is disabled for any
  invalid value even before blur, so an invalid run cannot be sent.
- Run uses the current valid draft; OK/Cancel manage the applied snapshot.

## Done by

Codex wrote the first implementation and tests from
`artifacts/codex314_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-051301.log`). Claude's review found
five defects in that uncommitted code: polling with `intervalMs: 0`
(busy-polling), a late poll overwriting the Stop status, a double-click
double submit, `console.log` instead of the Console tab, and a stale effect
dependency. It also found missing run tests. Codex fixed these from
`artifacts/codex314_fix.md` (log `.loop/codex/20261129-051920.log`). Claude
then guarded the catch path so a failed poll that was already stopped cannot
clear the busy state of a newer run, and wrote the docs.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ built` |
| `npm --prefix ui run test` | 0 | `Test Files 7 passed (7)`, `Tests 34 passed (34)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (with `ui/node_modules` parked, open 312 report) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` (Gate 3) |

Gate 5 (Playwright on Edge) was not run. Its test-id contract is planned for
Work 321 (plan row "318"). The full `verify.ps1` would still fail Gate 2
while `ui/node_modules` exists (open 312 report).

## Limitations

- No server-side cancel. A stopped run keeps running and its later status
  is not followed.
- Run history lists only runs started in this browser session. Runs from
  `GET /api/runs` are not loaded at start yet.
- Telemetry, residuals and replay come in the next item. Every result is
  Level-0.

## Follow-up

- Work 315, plan row "312": telemetry chart (`telemetry-chart`) with one
  shared cursor, Residuals tab, Console, Replay tab with `result_sha256`.
- Possibly load existing runs from `GET /api/runs` into the history.
