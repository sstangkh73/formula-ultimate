# Problem report 336: the viewport corner icon covers the whole view

Thai companion: `2026-11-29_336_viewport-mark-icon-covers-view.th.md`

Status: Resolved (fixed in Work 336)

## Problem

A large blue cube outline covers the centre viewport. The run curve, the
"No run selected" text and the study title are drawn behind it and are
partly hidden.

## How it was found

The user reported it with a screenshot after opening the workbench from the
Desktop shortcut (Work 333 app window), 2026-11-29.

## Introduced in

`d385b34` (Work 313), which added both the CSS rule `.fu-viewport > svg` in
`ui/src/shell/shell.css` and the `<Box className="fu-viewport-mark" size={22} />`
icon in `ui/src/shell/Viewport.tsx`.

## Impact

Every workspace that shows the viewport is hard to read. No physics result,
run record or API response is changed; the bug is visual only.

## Root cause

`.fu-viewport > svg { width: 100%; height: 100%; }` is meant for the main
viewport drawing. The lucide `Box` icon also renders as an `<svg>` that is a
direct child of `.fu-viewport`, so the rule stretches the 22 px corner mark
to the full viewport size. The rule (specificity 0,1,1) overrides the icon's
`width="22" height="22"` attributes, because CSS beats presentation
attributes.

## Why tests did not catch it

Vitest runs in jsdom, which does no layout. The Gate 5 end-to-end tests check
that elements are visible, not their size or whether they overlap.

## Fix

Work 336: the full-size rule now skips the mark
(`.fu-viewport > svg:not(.fu-viewport-mark)`), and `.fu-viewport-mark` has an
explicit 22 px size and `pointer-events: none`.

## Regression test

New Gate 5 spec `auto-loop-workbench/acceptance/e2e/viewport-layout.spec.ts`
measures the mark in every workspace (at most 32 px) and checks that no
viewport icon covers more than a quarter of the viewport. Before the fix it
failed with a mark width of 770 px; after the fix it passes.
