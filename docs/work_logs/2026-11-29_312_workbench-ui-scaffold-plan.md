# Work 312 Plan: UI Scaffold

Thai companion: `2026-11-29_312_workbench-ui-scaffold-plan.th.md`

Status: Completed

Plan item: `docs/plans/workbench_ui_v1/PLAN.md` Phase 2, row "309" (scaffold
`ui/`). Work numbers shifted by two (301 and 307 were loop fixes), so this
row takes 312.

## Objective

Create the `ui/` frontend so that Gate 4 (`npm --prefix ui run build` and
`npm --prefix ui run test`) can pass: Vite + React + TypeScript + Vitest,
design tokens, a dark theme, a typed API client for the workbench HTTP
contract, and a minimal app that loads the study list from `/api/studies`
and shows the Level-0 claim. FastAPI already serves a static directory
(`create_app(static_dir=...)`, Work 302); this item adds a test that it
serves a built `index.html` at `/` while `/api/*` still wins.

## Scope

- Claude installs exact versions (network): `react@19.3.1`,
  `react-dom@19.3.1`; dev `vite@8.4.0`, `@vitejs/plugin-react@6.3.0`,
  `typescript@5.9.3` (5.x chosen over 7.0 to keep the proven `tsc`),
  `vitest@5.1.2`, `jsdom@31.0.1`, `@testing-library/react@16.3.3`,
  `@types/react@19.3.3`, `@types/react-dom@19.3.0`,
  `@playwright/test@1.65.1`. `ui/package-lock.json` is committed.
- Codex writes: `ui/index.html`, `ui/vite.config.ts` (dev proxy `/api` →
  `127.0.0.1:8000`, Vitest jsdom), `ui/tsconfig.json`, `ui/src/main.tsx`,
  `ui/src/App.tsx`, `ui/src/theme/tokens.ts`, `ui/src/theme/theme.css`,
  `ui/src/api/types.ts`, `ui/src/api/client.ts`, unit tests under
  `ui/src/**/*.test.ts(x)`, and `tests/test_workbench_static_ui.py`.
- `package.json` scripts: `build` = `tsc --noEmit && vite build`,
  `test` = `vitest run`.

## Validation

- `npm --prefix ui run build` exit 0, `npm --prefix ui run test` exit 0.
- `python -m unittest tests.test_workbench_static_ui -v`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1 and 2 must pass), then the full verify; Gate 4 is expected to
  pass, Gate 5 to fail (shell `data-testid`s arrive in later items).

## Success criteria

Gates 1–4 pass; the API client covers every endpoint in `GOAL.md` and turns
a non-2xx response into an error carrying the HTTP status and `detail`;
body background luminance below 0.2 from the theme tokens.

## Risks

- New major versions (Vite 8, Vitest 5) may have config changes; Claude
  checks the build locally.
- Codex sandbox may not run npm; Claude runs all checks.

## Non-goals

The CAD layout, `data-testid` shell, parameter form, charts (later items).
No physics change. No Gate 5 work.
