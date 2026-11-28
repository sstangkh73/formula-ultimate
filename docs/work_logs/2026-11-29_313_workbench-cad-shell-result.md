# Work 313 Result: CAD Layout Shell

Thai companion: `2026-11-29_313_workbench-cad-shell-result.th.md`

Status: Completed

Plan: `2026-11-29_313_workbench-cad-shell-plan.md` (plan row "310").

## Files changed

- `ui/package.json`, `ui/package-lock.json`: `lucide-react` 1.83.0 (exact).
- `ui/src/App.tsx`: keeps study loading and the `role="alert"` error, renders
  `Shell`.
- `ui/src/shell/`: `Shell.tsx`, `AppMenu.tsx`, `QuickAccess.tsx`,
  `WorkspaceSwitcher.tsx`, `Ribbon.tsx`, `workspaces.ts` (ribbon groups per
  workspace), `BrowserTree.tsx`, `Viewport.tsx` (svg, `view-cube`,
  `nav-bar`), `PropertyPanel.tsx` (study select, claim badge, read-only
  parameter list with units), `BottomPanel.tsx` (four tabs, console log),
  `Timeline.tsx`, `StatusBar.tsx` (`run-status` = `idle`), `Splitter.tsx`
  (pointer and keyboard resize with clamps), `useShortcuts.ts` (`r`, `Escape`,
  `f`, ignored inside inputs and with modifiers), `shell.css`,
  `Shell.test.tsx` (10 tests).

## Decisions

- Default workspace is Simulate, because the e2e flow starts there.
- The ribbon holds no `run-button`/`stop-button`/`sweep-start`/
  `optimizer-start`/`assistant-explain`; those ids arrive with their real
  behaviour in later items. Ribbon Run/Stop and the `r`/`Escape` shortcuts
  only log "Run requested"/"Stop requested" for now.
- View state (scale, offset) lives in `Shell` as numbers; zoom ×/÷1.25
  clamped to 0.2–8; Fit and `f` reset it.
- Review fixes sent back to Codex: one-line components reformatted;
  duplicated viewport transform state (the `f` shortcut did not reset the
  drawn transform); Escape called stop up to three times; unused variable;
  stronger shortcut tests. Both bugs were in uncommitted code, so no problem
  report.
- Codex also created `docs/work_logs/2026-11-29_314_workbench-cad-shell-fixes-*`
  against its instructions; Claude deleted these untracked files because the
  fixes belong to this item.

## Done by

Codex wrote the shell, styles and tests (`artifacts/codex313_task.md`, log
`auto-loop-workbench/.loop/codex/20261129-043101.log`) and the review fixes
(`artifacts/codex313_fix.md`, log `.loop/codex/20261129-043726.log`). Claude
installed `lucide-react`, wrote the spec, reviewed with `git diff`, and wrote
the docs.

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | `built in 732ms` |
| `npm --prefix ui run test` | 0 | `Test Files 4 passed`, `Tests 19 passed` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (with `ui/node_modules` parked) | 0 | `Ran 1272 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` | 0 | `Ran 14 tests`, `OK` |

Gates: 1 PASS, 2 PASS (parked), 3 PASS, 4 PASS. Gate 5 not run. The optional
Edge smoke check of the first e2e test was blocked by the session's command
permission settings, so it was not run.

## Limitations

- No browser check yet: the 1280×800 no-overflow rule and the luminance are
  covered by construction (flex/grid with `min-width: 0`, `overflow: hidden`,
  dark tokens), not measured in Edge.
- Run/stop, parameter form, run history and charts are not done yet.
- Gate 2 still fails when `ui/node_modules` is present (open 312 report).

## Follow-up

Next item (plan row "311"): schema-driven property panel (`param-<name>`,
`unit-<name>`, `param-error-<name>`, OK/Cancel), real run/stop through the
API client (`run-button`, `stop-button`, `run-status`, `run-history` with
`run-item`), wired to the existing `onRun`/`onStop` shortcut callbacks.
