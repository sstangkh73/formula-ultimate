# Work 320 Plan: Fix the Parameter Form Reset Race Behind the Flaky Test

Thai companion: `2026-11-29_320_parameterform-reset-race-plan.th.md`

Status: Completed

Bug fix (bugs first). Problem report:
`docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md`.

## Objective

Make `ui/src/params/ParameterForm.test.tsx` pass on every run, including the
first cold run, by fixing the UI code (the test file is protected).

Root cause found while reading `ui/src/shell/Shell.tsx`: the form state
(`draft`, `applied`, `touched`, `seed`, `appliedSeed`) is reset to the study
defaults in a passive `useEffect` keyed on the `study` object. The first
commit in which the study exists renders the inputs with an empty draft, and
the defaults arrive only when the passive effect runs. RTL `waitFor` can see
`param-mass` in that window. The next `fireEvent.change` then makes React
flush the pending effect, whose `setDraft(defaults)` and
`setTouched(new Set())` are queued after the user's change, so the typed
`1e30` is replaced by `800` and no error is shown. Whether the window is hit
depends on timing (slow first run on a cold transform cache).

Fix: reset the form state during render (React's "adjust state when a prop
changes" pattern), keyed on `study?.study_id`, so no commit ever shows a
study with an empty draft, and a new `studies` array with the same study id
does not wipe the user's edits.

## Scope and planned files

- Codex writes: `ui/src/shell/Shell.tsx` (replace the reset effect with a
  render-phase reset keyed on the study id) and a new regression test file
  `ui/src/params/ParameterFormReset.test.tsx`.
- Claude: problem report updates, spec, review, docs, progress, commit.
- No dependency, API, physics or existing-test change.

## Validation

- New regression test fails on the old `Shell.tsx` and passes on the new one
  (checked by running it against `git stash`-free copies: run before applying
  the Shell change, then after).
- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0, plus
  three more `npm --prefix ui run test` runs, the first after clearing
  `ui/node_modules/.vite` and `ui/node_modules/.vitest`.
- `verify.ps1 -RegressionOnly` with `ui/node_modules` parked (open 312
  report), then Gate 3 and Gate 4 directly.

## Success criteria

Gates 1–4 pass; the regression test proves that the first commit showing
`param-mass` already has the default value, and that a refreshed `studies`
array with the same id keeps a typed invalid value and its error.

## Risks

- Setting state during render must be guarded so it runs once per id change,
  otherwise React loops. The guard compares against a stored id.
- Other effects keyed on `selectedStudyId` (sweep reset) stay as they are.

## Non-goals

- No change to the protected test files or to plan row "317" (AI Tune);
  that follows as Work 321.
