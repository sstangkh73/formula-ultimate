# Work 328 result: stale `r` shortcut handler (bug 328)

Thai companion: `2026-11-29_328_stale-run-shortcut-result.th.md`

Status: Completed

Problem report: `docs/problem_reports/2026-11-29_328_stale-run-shortcut-handler.md` (Resolved).

## Files changed

- `ui/src/shell/useShortcuts.ts`: callbacks stored in a `useRef` updated in
  `useLayoutEffect`; the window `keydown` listener is registered once and
  removed on unmount. Key rules unchanged.
- `ui/src/shell/useShortcuts.test.tsx` (new, 4 tests): regression test that
  dispatches `r` from a layout effect right after `onRun` changes; shortcut
  dispatch; modifier and form-target filtering; unmount.
- Problem report, plan, result and progress files (English and Thai).

## Decisions

- A layout effect, not a render-time ref write, so the ref changes only for
  committed renders.
- The regression test is deterministic: it does not depend on scheduler
  timing, unlike the flaky `useRunManager` test that exposed the bug.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run test -- src/shell/useShortcuts.test.tsx src/run/useRunManager.test.tsx` | 0 | `Tests 13 passed (13)` |
| same test file with the `HEAD` hook restored | 1 | `expected [ 1 ] to deeply equal [ 2 ]`, `1 failed, 3 passed` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 3 | Gates 1, 2 PASS; Gate 3 `Ran 23 tests`, `FAILED (failures=9)` (expected: Work 327 tests for rows 317a, 317b, 319) |
| `npm --prefix ui run build` then `npm --prefix ui run test` | 0 | `built in 1.46s`; `Test Files 32 passed (32)`, `Tests 111 passed (111)` |

## Limitations

- Gate 5 was not run, because verify stops at the failing Gate 3.
- The original flaky test failed about 1 in 5 runs; it was not rerun many
  times. The new test proves the root cause directly instead.

## Follow-up

Work 329: plan row 317a (provider layer).

Done by: Codex wrote the fix and tests (log
`auto-loop-workbench/.loop/codex/20261129-142732.log`); Claude found the root
cause, reviewed the diff, added the input cleanup in one test and validated.
