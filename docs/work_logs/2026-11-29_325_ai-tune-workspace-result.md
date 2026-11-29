# Work 325 Result: AI Tune workspace (optimizer and assistant panels)

Thai companion: `2026-11-29_325_ai-tune-workspace-result.th.md`

Status: Completed

## Files changed

- `ui/src/tune/optimizer.ts` (new): default variable bounds (base ±10 %,
  clamped to the study bounds) and validation of the variables and budget.
- `ui/src/tune/OptimizerPanel.tsx` (new): variable rows, budget (default 6),
  `optimizer-start`, `optimizer-progress`, `optimizer-best` ("Best so far"
  while running, "Best" when completed), `optimizer-baseline` with the delta,
  `optimizer-apply-best`, `optimizer-error`, Level-0 note.
- `ui/src/tune/AssistantPanel.tsx` (new): `assistant-explain`,
  `assistant-provider` (provider and model), `assistant-explained-run`,
  `assistant-text`, `assistant-evidence`, `assistant-suggestion` with
  `assistant-apply-<i>` ("Run with this value", marked untested until run),
  `assistant-error`.
- `ui/src/shell/Shell.tsx`: optimizer create and poll with a generation guard,
  console log lines, assistant explain with a generation guard, suggestion to
  a new run through `useRunManager.start`, reset on study change, both panels
  in the AI Tune property panel, ribbon actions.
- `ui/src/shell/workspaces.ts`, `ui/src/shell/Ribbon.tsx`: ribbon actions
  `optimizer-start` and `assistant-explain`.
- `ui/src/App.tsx`: passes `createOptimization`, `getOptimization`,
  `explainRun` as `tuneClient`.
- `ui/src/api/types.ts`: `baseline` and `best` nullable, optional
  `metric_unit`, `budget`, `claim_level`, `error`; `AssistantResponse.model`.
- `ui/src/shell/shell.css`: panel styles in the dark theme.
- Tests (new): `ui/src/tune/optimizer.test.ts`,
  `ui/src/tune/TuneShell.test.tsx`, `ui/src/tune/TuneFailures.test.tsx`.

## Decisions

- Both panels sit in the property panel `extra` slot, like the sweep panel,
  so the viewport layout does not change.
- `optimizer-best` shows the best real evaluation so far while running (label
  "Best so far"); a null metric shows "no completed evaluation", never a
  number.
- The assistant reply records which run it explains, because the latest run
  can change after the reply.
- The ribbon "Start optimizer" command clicks the panel button so it obeys
  the same validation; a disabled button logs "not available".

## Review by Claude

Codex's first version had a dead `useState`/`useEffect` in
`AssistantPanel`, did not tie the reply to the run it explained, did not
guard the explain request against a study change, and lacked the failure
tests the spec asked for. Claude removed the dead state, added
`assistant-explained-run` and an assistant generation guard, and added
`TuneFailures.test.tsx` (best so far, failed optimization, 422 request
error, 503 detail naming `ANTHROPIC_API_KEY` with no invented text, explained
run id).

## Validation

| Command | Exit | Output |
|---|---|---|
| `npm --prefix ui run build` | 0 | built, existing chunk-size warning only |
| `npm --prefix ui run test -- src/tune` | 0 | `Tests 10 passed (10)` |
| `npm --prefix ui run test` (5 runs) | 0, 0, 0, 1, 0 | `107 passed`; the failed run: `src/run/useRunManager.test.tsx > starts from the r shortcut` (pre-existing flaky test, see follow-up) |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (first) | 2 | Gate 2 failed: missing Thai companion for stale `ui/test-results/.../error-context.md` from the earlier Gate 5 failure |
| `mv ui/test-results artifacts/ui-test-results-325a` | 0 | |
| `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` | 0 | Gate 1 PASS; Gate 2 `Ran 1274 tests`, `OK (skipped=11)`; Gate 3 `Ran 14 tests`, `OK`; Gate 4 `Tests 107 passed (107)`; Gate 5 `5 passed (1.0m)`; `ALL GATES PASSED` |

Codex's own run inside its sandbox could not start Vitest workers
(`spawn EPERM`); it ran only the targeted tests (5 passed). Log:
`auto-loop-workbench/.loop/codex/20261129-121824.log`.

## Limitations

- Results are Level-0 model runs; the UI does not validate them.
- Assistant tested with the `fake` provider and mocks only; no real
  Anthropic call.
- Rows 317a to 317c (provider layer, tool registry, chat) are not done.

## Follow-up

- Bug (next item, Work 326): `starts from the r shortcut` is flaky (1 of 5
  full runs, `createRun` called 0 times). Suspected cause, not yet proven:
  `useShortcuts` binds the `keydown` handler in a passive effect, so a key
  press between the render that enables the run button and the effect can
  call a stale `onRun`. Code from Work 313/314 (`d385b34`, `2bcbdf6`).
