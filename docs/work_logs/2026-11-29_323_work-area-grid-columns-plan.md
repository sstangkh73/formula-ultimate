# Work 323 Plan: Give Every Work-Area Child Its Own Grid Column So the Viewport Shows

Thai companion: `2026-11-29_323_work-area-grid-columns-plan.th.md`

Status: Completed

Bug fix (bugs first). Problem report:
`docs/problem_reports/2026-11-29_323_work-area-grid-hides-viewport.md`.

## Objective

Make the viewport visible at 1280×800. `.fu-work-area` in
`ui/src/shell/Shell.tsx` has a three-track column template
(`browser 1fr property`) but five children (browser, splitter, centre column,
splitter, property panel), so the centre column wraps into a 280 px column
with zero viewport height (Gate 5 `CAD-style shell is complete` fails).

## Scope and planned files

- Codex writes: `ui/src/shell/Shell.tsx` (template
  `${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px`) and a new
  regression test `ui/src/shell/WorkAreaGrid.test.tsx`.
- Claude: report, spec, review, layout probe in Edge, docs, progress, commit.
- No dependency, API, physics or existing-test change.

## Validation

- New test fails on the old `Shell.tsx`, passes on the new one.
- `npm --prefix ui run build` and `npm --prefix ui run test` exit 0.
- Edge layout probe (`artifacts/diag/viewport.mjs`): viewport height > 0 and
  the work area has one row.
- `verify.ps1 -RegressionOnly`, then the full `verify.ps1` (Gate 5 test 1
  must pass; test 5 still fails until plan row 317, the AI Tune workspace).

## Success criteria

Gates 1–4 pass; Gate 5 `CAD-style shell is complete` passes.

## Risks

- Splitter drag maths may assume the old track list; the widths stay in
  `browserWidth`/`propertyWidth`, so dragging is unchanged.

## Non-goals

AI Tune workspace (next item), other layout restyling.
