# Work 319 Result: Sweep Panel and Primary-Metric Heatmap

Thai companion: `2026-11-29_319_workbench-sweep-panel-result.th.md`

Status: Completed

Plan: `2026-11-29_319_workbench-sweep-panel-plan.md`.

## Files changed

- `ui/src/sweep/grid.ts` (new): `linspace`, `defaultAxis` (±20 % of the
  current value, clamped to bounds, full bounds when the range is empty),
  `validateAxes` (bounds, min < max, 2..20 steps, no repeated parameter,
  at most 400 grid points), `colourFor` (direction-aware, reuses
  `speedColour`), `heatmapCells` (API row-major order
  `index = i0 * len(axis1) + i1`).
- `ui/src/sweep/SweepPanel.tsx` (new): `sweep-panel` in the property panel
  of the Simulate workspace: `sweep-dimensions`, per-axis
  `sweep-axis-<i>-param/-min/-max/-steps`, inline `sweep-error-*`,
  `sweep-size`, `sweep-start`, note that sweep runs are API runs outside the
  run history.
- `ui/src/sweep/SweepResult.tsx` (new): `sweep-result` in the viewport with
  `sweep-status` (done/total, failed count), Level-0 claim, `sweep-close`,
  1D `sweep-line` (gaps and `sweep-missing` for null/failed points), 2D
  `sweep-heatmap` (`sweep-cell` per point, grey `fu-sweep-cell-missing`,
  `sweep-legend` with unit and better end), `sweep-best`, `sweep-table`.
- `ui/src/shell/Shell.tsx`: sweep state, POST and poll with a generation
  counter and a cleared timeout ref (new sweep, study change, unmount),
  errors shown in the result and the Console, ribbon actions.
- `ui/src/shell/PropertyPanel.tsx` (`extra` slot), `ui/src/shell/Ribbon.tsx`
  and `ui/src/shell/workspaces.ts` (`sweep-1d`/`sweep-2d` actions),
  `ui/src/App.tsx` (`createSweep`, `getSweep`), `ui/src/api/types.ts`
  (`SweepPoint`, full `SweepResult` fields), `ui/src/shell/shell.css`.
- Tests (new): `ui/src/sweep/grid.test.ts`, `ui/src/sweep/SweepShell.test.tsx`
  (10 tests).
- Docs: this result, the plan, problem report
  `docs/problem_reports/2026-11-29_320_parameterform-test-flaky-first-run.md`
  (Open), progress.

## Decisions

- `sweep-start` lives in the Simulate property panel and the result in the
  Simulate viewport, because the e2e spec clicks `sweep-start` right after a
  run without changing workspace. The default viewport SVG stays when no
  sweep is shown (`Shell.test.tsx` reads it).
- Units are inside the labels (`Min (J)`), never in an element whose whole
  text is a bare unit: the protected `Shell.test.tsx` uses `getByText('J')`.
- Sweep drafts reset only when the study id or the axis count changes, so
  editing the parameter form keeps the typed ranges.

## Review findings fixed (Codex fix pass)

- `heatmapCells` divided by the axis-0 length, which swapped rows and
  columns on a non-square grid; its first test used a 2×2 grid and could not
  see it. Now a 3×2 test checks every cell, plus a Shell test checks cell
  positions.
- The bare unit span broke the protected `Shell.test.tsx` (`Found multiple
  elements with the text: J`).
- Drafts reset on every form change; 2D was forced back to 1D before the
  studies loaded; a study change from the browser tree did not clear the
  sweep; pending poll timeouts were not cleared; dense one-line JSX.
- Test bugs: 21×20 = 420 (not 441), queries before the study loaded,
  `getByTestId` with several matches.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run test` (after Codex pass 1) | 1 | `6 failed | 85 passed (91)` (findings above) |
| `npm --prefix ui run test` (after the fix pass) | 0 | `Test Files 26 passed (26)`, `Tests 92 passed (92)` |
| `npm --prefix ui run build` | 0 | built, Vite chunk-size warning only |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (`ui/node_modules` parked) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | Gate 3 `Ran 14 tests`, `OK` |
| `npm --prefix ui run test` (first run after moving `node_modules` back) | 1 | `1 failed | 91 passed (92)`: `ParameterForm.test.tsx` `param-error-mass` not found (flaky, pre-existing, report 320) |
| `npm --prefix ui run test` ×3 right after | 0 | `Tests 92 passed (92)` each |

Gate 5 (e2e) was not run; it is plan row "318", a later work item. The full
`verify.ps1` still fails Gate 2 while `ui/node_modules` exists (open report
312).

## Limitations

- The sweep result has only been exercised with fake clients in jsdom, not
  against the live API or in a browser.
- No cancel (no API); a running sweep keeps its queued runs on the two-worker
  pool and can delay later runs and the optimizer.
- Metric is always the study's primary metric. Results are Level-0.

## Follow-up

- Work 320: fix the flaky ParameterForm test (report 320, bugs first).
- Then Work 321+: plan row "317" (AI Tune workspace: optimizer panel and
  assistant panel).
