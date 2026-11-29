# Problem Report: ParameterForm UI Test Fails on the First Run After `node_modules` Moves Back

Thai companion: `2026-11-29_320_parameterform-test-flaky-first-run.th.md`

Status: Open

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

## Fix

Planned as Work 320. The test file is protected, so the fix must be in the
UI code (for example, do not reset `touched` for a study that did not
actually change, or make the reset effect key on `study_id`), with a new
regression test that forces the late reset.

## Regression test

To be added in Work 320 as a new test file.
