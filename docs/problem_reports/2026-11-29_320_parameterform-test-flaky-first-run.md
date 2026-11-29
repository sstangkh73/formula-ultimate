# Problem Report: ParameterForm UI Test Fails on the First Run After `node_modules` Moves Back

Thai companion: `2026-11-29_320_parameterform-test-flaky-first-run.th.md`

Status: Resolved (Work 320)

## Problem

`ui/src/params/ParameterForm.test.tsx` > "renders units, validates drafts,
cancels, applies, and resets on study switch" sometimes fails with:

```
TestingLibraryElementError: Unable to find an element by: [data-testid="param-error-mass"]
 ❯ src/params/ParameterForm.test.tsx:20:19
```

Line 20 runs right after `fireEvent.change(input, '1e30')` and
`fireEvent.blur(input)`, so the error message for the out-of-bounds value was
not rendered at that moment. Result: `Tests 1 failed | 91 passed (92)`.

## How it was found

Work 319 validation: the first `npm --prefix ui run test` after moving
`artifacts/ui-node_modules-parked` back to `ui/node_modules` failed this test
(output in the gitignored `artifacts/w319_vitest3.txt`). Three reruns right
after passed `92 passed (92)`. Work 315 recorded one unnamed failure in the
same situation (`1 failed | 44 passed` right after moving `ui/node_modules`
back). This is the second time.

## Introduced in

The test was added in `2bcbdf6` (Work 314). The failure does not depend on
the Work 319 sweep change: it also happened in Work 315, before the sweep
panel existed.

## Impact

Gate 4 (`npm --prefix ui run test`) can fail at random, which would block a
commit or let a runner verify fail without a code defect. No user-facing
behaviour is known to be wrong.

## Root cause

Not yet confirmed. Hypothesis: on a cold Vite/Vitest transform cache the
first test file runs slowly, and a state update from the `App` study load
(`setStudies` then the Shell effect that resets `draft` and `touched` when
`study` changes) lands after `waitFor` saw `param-mass` but before or after
the synchronous change/blur, so `touched` is cleared and the error stays
hidden. To check: reproduce with a cleared cache
(`ui/node_modules/.vite` / Vitest cache) and log the render order.

Confirmed in Work 320: `Shell.tsx` reset `draft`, `applied`, `touched`,
`seed` and `appliedSeed` in a passive `useEffect` keyed on the `study`
object. The first commit in which the study existed rendered `param-mass`
with an empty draft; the defaults came only when the passive effect ran.
`waitFor` could see the input in that window. The following
`fireEvent.change` made React flush the pending effect, whose
`setDraft(defaults)` and `setTouched(new Set())` were queued after the typed
`1e30`, so the value became `800` and no error was shown. A layout-effect
probe showed the first committed `param-mass` value was `''`. The effect
also reset the form whenever a new `studies` array with the same id arrived.

## Fix

Work 320: `Shell.tsx` resets the form state during render when
`study?.study_id` differs from a stored `formStudyKey` (React's adjust-state-
on-prop-change pattern), and the passive effect is removed. No commit shows a
study with an empty draft, and a refreshed `studies` array with the same id
keeps the user's edits and errors.

## Regression test

`ui/src/params/ParameterFormReset.test.tsx` (3 tests). On the old
`Shell.tsx` two fail: "first commit with a study already shows its defaults"
(`expected false to be true`) and "a refreshed studies array with the same
id keeps edits and errors" (`expected '800' to be '1e30'`). On the fix all 3
pass; the full suite passed 5 of 5 runs (`95 passed (95)`), the first with
the Vite/Vitest caches cleared and the last right after `ui/node_modules`
moved back.
