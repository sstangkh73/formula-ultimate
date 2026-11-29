# Problem report 328: the `r` shortcut can call a stale run handler

Thai companion: `2026-11-29_328_stale-run-shortcut-handler.th.md`

Status: Resolved (fixed in Work 328)

## Problem

Pressing `r` right after the study list loads can be ignored. In 1 of 5 full
Vitest runs during Work 325,
`src/run/useRunManager.test.tsx > starts from the r shortcut` failed with
`createRun` called 0 times, although `run-button` was already enabled.

## How it was found

Flaky unit test noted in the Work 325 progress entry; root cause found by
reading `ui/src/shell/useShortcuts.ts` in Work 328.

## Introduced in

`d385b34` (Work 313), which added `ui/src/shell/useShortcuts.ts`.

## Impact

A user who presses `r` (or `Escape`, `f`) in the short window after a state
change runs the previous render's callback: a run may not start, or Stop may
act on old state. No physics result is changed.

## Root cause

The hook binds the `keydown` listener inside `useEffect` (a passive effect)
with the callbacks in its dependency list. After a commit that enables
`run-button`, the DOM is updated before the passive effect re-binds the
listener, so a key event in that window reaches the old `onRun` closure,
which still sees no loaded study.

## Fix

Keep the latest callbacks in a ref updated in `useLayoutEffect` (runs in the
same commit, before any event can be handled) and register the listener once.

## Regression test

New `ui/src/shell/useShortcuts.test.tsx`: a component dispatches a `keydown`
for `r` from a layout effect right after its `onRun` callback changes. The
old hook calls the stale callback; the fixed hook calls the new one.
