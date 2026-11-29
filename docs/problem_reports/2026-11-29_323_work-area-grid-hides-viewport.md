# Problem Report: Work-Area Grid Has Three Columns for Five Children, So the Viewport Is Hidden

Thai companion: `2026-11-29_323_work-area-grid-hides-viewport.th.md`

Status: Resolved (Work 323)

## Problem

Gate 5 test `CAD-style shell is complete` fails:

```
Error: viewport
expect(locator).toBeVisible() failed
Locator:  getByTestId('viewport')
Expected: visible
Received: hidden
```

Measured in Edge at 1280×800 (diagnostic script under `artifacts/diag/`):
`.fu-work-area` has `grid-template-columns: 220px 780px 280px` and
`grid-template-rows: 24px 597px`; `.fu-center-column` is 280 px wide and
24 px high, and the viewport inside it is 280 × 0 px.

## How it was found

Last runner verify (`auto-loop-workbench/.loop/last-verify.txt`, Gate 5),
reproduced in Work 323 with a local server and a layout probe.

## Introduced in

`d385b34` (Work 313), the CAD shell. `ui/src/shell/Shell.tsx` sets
`gridTemplateColumns: ${browserWidth}px 1fr ${propertyWidth}px` on
`.fu-work-area`, but the area has five children: browser tree, vertical
splitter, centre column, vertical splitter, property panel.

## Impact

Grid auto-placement wraps the five children into two rows: the splitter takes
the 1fr column and the centre column (viewport, bottom panel, timeline) lands
in the 280 px third column with a squeezed row. The viewport is invisible and
the property panel moves to a second row. Every user sees a broken layout at
1280×800. Vitest (jsdom, no layout) could not catch it.

## Root cause

The column template lists three tracks; the splitters were added as grid
children without their own tracks.

## Fix

Work 323: one track per child,
`${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px`. Edge probe
after the fix: work area one row (`621px`), columns
`220px 5px 770px 5px 280px`, viewport 770×377. Gate 5
`CAD-style shell is complete` passes.

## Regression test

`ui/src/shell/WorkAreaGrid.test.tsx` (2 tests): the track count equals the
element-child count, and the centre column is the only `fr` track
(`minmax(0, 1fr)`). On the old template both fail
(`expected [ '220px', '1fr', '280px' ] to have a length of 5 but got 3`);
on the fix both pass.
