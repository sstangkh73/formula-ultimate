# Work 320 Result: Fix the Parameter Form Reset Race Behind the Flaky Test

Thai companion: `2026-11-29_320_parameterform-reset-race-result.th.md`

Status: Completed

Plan: `2026-11-29_320_parameterform-reset-race-plan.md`.
Bug report: `docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md`
(now `Status: Resolved (Work 320)`).

## Files changed

- `ui/src/shell/Shell.tsx`: the passive `useEffect([study])` that reset
  `draft`, `applied`, `touched`, `seed` and `appliedSeed` is replaced by a
  render-phase reset guarded by a stored `formStudyKey` and keyed on
  `study?.study_id`.
- `ui/src/params/ParameterFormReset.test.tsx` (new, 3 tests): a
  `useLayoutEffect` probe records every committed `param-mass` value while
  the studies load; a refreshed `studies` array with the same id keeps a
  typed `1e30` and its error; switching study id still resets to defaults.
- Problem report 320 and its Thai companion: root cause, fix, regression
  test, status Resolved.
- `auto-loop-workbench/progress.md` and `progress.th.md`.

## Decisions

- Root cause (confirmed, not a test-timing problem): the first commit with a
  study showed an empty draft; the delayed effect then overwrote the user's
  first change and cleared `touched`. Fixed in UI code; the protected test is
  unchanged.
- The reset keys on `study_id`, not object identity, so a refetch of the
  same study no longer wipes edits. Switching to another study still resets.

## Commands and results

| Command | Exit | Output |
| --- | --- | --- |
| old `Shell.tsx` (from `git show HEAD:`) + `npm --prefix ui run test -- src/params/ParameterFormReset.test.tsx` | 1 | `Tests 2 failed \| 1 passed (3)`: `expected false to be true`, `expected '800' to be '1e30'` |
| `rm -rf ui/node_modules/.vite ui/node_modules/.vitest` then `npm --prefix ui run build` | 0 | `built in 677ms`, chunk-size warning as before |
| `npm --prefix ui run test` × 4 (first with cleared caches) | 0 | `Tests 95 passed (95)` each |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` with `ui/node_modules` parked | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm --prefix ui run test` right after moving `ui/node_modules` back | 0 | `Tests 95 passed (95)` |

Gate 4 = the build and test runs above: PASS. Gate 5 (e2e) not run; its
phase (plan row "318") is not reached.

## Done by

Codex wrote the `Shell.tsx` change and the regression test from
`artifacts/codex320_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-085731.log`; Codex could not run
the full Vitest suite in its sandbox, `spawn EPERM`). Claude found the root
cause, wrote the spec, reviewed the diff, proved the test fails on the old
code, ran all validation and wrote the docs.

## Limitations

- Flakiness cannot be proven absent by reruns; the evidence is the
  deterministic regression test plus 5 of 5 passing full runs.
- Gate 2 in the full verify still fails while `ui/node_modules` exists
  (open 312 report) and in the runner on the Codex bridge test (open 308
  report); both need the owner.

## Follow-up

- Work 321: plan row "317", the AI Tune workspace.
