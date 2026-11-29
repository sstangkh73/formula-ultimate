# Work 325 Plan: AI Tune workspace (optimizer and assistant panels)

Thai companion: `2026-11-29_325_ai-tune-workspace-plan.th.md`

Status: Completed

Status history: Codex set `Stopped` inside its sandbox because Vitest workers
failed there with `spawn EPERM`. Claude then ran the full suite outside the
sandbox, and all five gates of `verify.ps1` passed (see the result file).

## Objective

Implement plan row 317: an AI Tune workspace with an optimizer panel (live
progress and best setup) and an assistant panel that explains the latest run,
shows which provider answered, and turns a suggestion into a new run. This
closes Gate 5 test 5 (`optimizer-start`, `optimizer-best`,
`assistant-explain`, `assistant-text`).

## Scope

- `ui/src/tune/OptimizerPanel.tsx`: variable picker (study parameters, min/max
  in study units, default ±10 % of the base value clamped to bounds), budget
  (default 6, 2 to 200), start button `optimizer-start`, progress
  `optimizer-progress` (`evaluations/budget`), best `optimizer-best` (metric
  value, unit, parameters), baseline, Level-0 claim note, error display.
- `ui/src/tune/AssistantPanel.tsx`: `assistant-explain` button (disabled when
  no finished run), `assistant-text`, `assistant-provider` (provider and
  model), `assistant-evidence` (evidence note), one
  `assistant-suggestion` per suggestion with `assistant-apply-<i>` that sets
  the parameter in the form and starts a new run.
- `ui/src/shell/Shell.tsx`: show both panels in the `ai-tune` workspace,
  poll `getOptimization`, log progress to the console; wire ribbon commands
  `optimizer-start` / `assistant-explain` actions.
- `ui/src/shell/workspaces.ts`, `ui/src/shell/Ribbon.tsx`: new ribbon actions.
- `ui/src/App.tsx`: pass `createOptimization`, `getOptimization`,
  `explainRun` to the shell.
- `ui/src/api/types.ts`: `best` may be null while running; `model` optional
  on `AssistantResponse`.
- New tests: `ui/src/tune/TuneShell.test.tsx`.

## Validation

- `npm --prefix ui run build`, `npm --prefix ui run test`.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (full; Gates 1 to 5),
  or each gate as its own command if the permission layer refuses verify.ps1.

## Success criteria

Gates 1 to 4 pass; Gate 5 test 5 passes; new Vitest tests cover optimizer
polling, null best while running, assistant provider display and
suggestion-to-run.

## Risks

- Optimizer runtime on `full_race` vs 150 s e2e timeout: keep default budget
  small (6) and one variable.
- Server-side work is out of scope; the API already exists (Works 307, 308).

## Non-goals

- Provider layer, tool registry and chat (rows 317a to 317c).
- Any change to physics or the optimizer algorithm.
