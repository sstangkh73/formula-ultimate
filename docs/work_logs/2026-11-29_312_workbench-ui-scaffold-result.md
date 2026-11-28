# Work 312 Result: UI Scaffold

Thai companion: `2026-11-29_312_workbench-ui-scaffold-result.th.md`

Plan: `2026-11-29_312_workbench-ui-scaffold-plan.md`. Status: Completed.

## Files changed

- `ui/package.json`, `ui/package-lock.json`: scripts `build`
  (`tsc --noEmit && vite build`), `test` (`vitest run`), `dev`; exact
  versions react 19.3.1, react-dom 19.3.1; dev vite 8.4.0,
  @vitejs/plugin-react 6.3.0, typescript 5.9.3, vitest 5.1.2, jsdom 31.0.1,
  @testing-library/react 16.3.3, @testing-library/dom 10.4.2 (pinned
  explicitly, it is a peer of the React library), @types/react 19.3.3,
  @types/react-dom 19.3.0, @playwright/test 1.65.1.
- `ui/index.html`, `ui/vite.config.ts` (dev proxy `/api` →
  `127.0.0.1:8000`, Vitest jsdom, `e2e-acceptance/**` excluded),
  `ui/tsconfig.json` (strict).
- `ui/src/theme/tokens.ts` (dark colour, font, spacing and radius tokens;
  `relativeLuminance` (WCAG); `applyTokens` → `--fu-*` CSS variables),
  `ui/src/theme/theme.css` (literal dark fallback before the variable,
  `overflow-x: hidden`, `.fu-num` tabular monospace).
- `ui/src/api/types.ts` (contract types, `isTerminal`),
  `ui/src/api/client.ts` (`createApiClient` for every `GOAL.md` endpoint,
  `ApiError` with `status` and `detail`, `pollUntilTerminal` with timeout and
  abort).
- `ui/src/App.tsx`, `ui/src/main.tsx`: placeholder app that loads studies,
  shows `claim-badge` from the selected study and shows API errors in a
  `role="alert"` element.
- Tests: `ui/src/theme/tokens.test.ts`, `ui/src/api/client.test.ts`,
  `ui/src/App.test.tsx` (9 Vitest tests), `tests/test_workbench_static_ui.py`
  (2 tests, skip without FastAPI).
- `docs/problem_reports/2026-11-29_312_bilingual-test-scans-ui-node-modules.md`
  and `.th.md` (Open).

## Decisions

- TypeScript 5.9.3 instead of 7.0.2: 7.x is the new native compiler; 5.9
  keeps the long-proven `tsc --noEmit`.
- Review fix (Claude): Codex's study `<select>` had a disabled empty
  placeholder option, so not every option value was a study id as `GOAL.md`
  requires. The select is now controlled and starts on the first study; the
  claim badge follows the selected study. The test now expects 2 options and
  the value `full_race`. `App.tsx` was reformatted from dense one-liners.
- `app.py` unchanged: the static mount from Work 302 already serves
  `index.html` at `/` and does not shadow `/api/*` (new test proves it).

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | `✓ 19 modules transformed`, `dist/assets/index-AXhlvHSO.js 221.78 kB` |
| `npm --prefix ui run test` | 0 | `Test Files 3 passed (3)`, `Tests 9 passed (9)` |
| `python -m unittest tests.test_workbench_static_ui -v` | 0 | `Ran 2 tests`, `OK` |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (with `ui/node_modules`) | 2 | Gate 1 PASS; Gate 2 `FAILED (failures=177, skipped=11)`, all in `test_every_english_markdown_has_a_thai_companion` on `ui/node_modules/**.md` (`artifacts/verify312.txt`) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` (with `ui/node_modules` moved to `artifacts/ui-node_modules-parked`) | 0 | Gate 1 PASS; Gate 2 `Ran 1272 tests`, `OK (skipped=11)`; `REGRESSION GATES PASSED (1-2)` |
| `python -m unittest discover -s auto-loop-workbench/acceptance` (Gate 3) | 0 | `Ran 14 tests`, `OK` |
| `npm --prefix ui run build && npm --prefix ui run test` (Gate 4) | 0 | as above |

Gate 5 not run: the shell `data-testid`s arrive in Work 313 onward, so it is
expected to fail.

## Limitations

- The full `verify.ps1` cannot pass while `ui/node_modules` exists, because
  the protected bilingual test scans it (problem report 312, needs the owner).
  Gates 1–2 were checked on the tracked tree with dependencies parked.
- Codex's sandbox could not run `vitest` (`spawn EPERM`) or the Python test
  (`WinError 5`); Claude ran every check.
- The app is a placeholder; no CAD shell yet. Nothing here is a physics
  result.

## Follow-up

- Owner: add `"node_modules"` to `excluded_parts` in
  `tests/test_repository_contract.py` (problem report 312).
- Work 313: CAD layout (plan row "310").

Done by: Codex wrote all UI files and the Python test from
`artifacts/codex312_task.md` (log
`auto-loop-workbench/.loop/codex/20261129-035014.log`). Claude installed the
packages, reviewed the diff, fixed the select, ran all checks and wrote the
docs.
