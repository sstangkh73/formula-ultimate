# Work 311 Result: AI Assistant

Thai companion: `2026-11-29_311_workbench-ai-assistant-result.th.md`

Plan: `2026-11-29_311_workbench-ai-assistant-plan.md`

## Files changed

- `src/formula_ultimate/workbench/assistant.py` (new): `select_provider`,
  `check_suggestions`, `fake_explain`, `anthropic_explain`, `explain_run`,
  `AssistantUnavailableError`, `AssistantProviderError`,
  `RunNotFinishedError`, `DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"`,
  `EVIDENCE_NOTE`, `SYSTEM_PROMPT`.
- `src/formula_ultimate/workbench/app.py`: `create_app(...,
  assistant_client_factory=None)`; `POST /api/assistant/explain` (200; 404
  unknown run; 422 non-string `run_id`; 409 run not finished; 502 provider
  failure; 503 no provider).
- `tests/test_workbench_assistant.py` (new, 8 tests; the HTTP test skips
  without FastAPI).

## Decisions

- Environment variables are read from `os.environ` on every request, not
  at `create_app`, because the acceptance test sets them after the app is
  built.
- Unset `FU_ASSISTANT_PROVIDER` picks Anthropic only when
  `ANTHROPIC_API_KEY` is set; an unknown provider value is a 503 that lists
  the valid values, not a silent fallback to `fake`.
- Suggestions are never clamped. An unknown parameter, a non-finite or
  boolean value, an out-of-bounds value, a duplicate, or an empty rationale
  goes to `rejected_suggestions` with its reason, so the UI can show what the
  provider proposed and why it was refused.
- The fake provider says it is "Offline rule-based assistant (not a language
  model)" and uses one fixed rule (move up to two parameters 10 % of their
  range toward the middle). Its text is built only from the actual run
  record and study schema.
- The Anthropic client reads the key from the environment itself
  (`anthropic.Anthropic()`); the key is never passed, stored or logged. A
  reply that is not the expected JSON object, a request error, or a client
  construction error is a 502 with the reason.

## Who

- Codex wrote the module, route and tests from `artifacts/codex311_task.md`
  (log `auto-loop-workbench/.loop/codex/20261129-032100.log`; its sandbox
  ran the 7 module tests but not the HTTP test).
- Claude reviewed with `git diff`, added the 502 mapping for client
  construction errors, and extended the tests with the spec cases Codex had
  left out: the exact rejection reasons and their order, the unclamped
  below-minimum value, the HTTP Anthropic path with an injected client
  (200, provider `anthropic`), and the HTTP 502 path.

## Validation

1. `python -m unittest tests.test_workbench_assistant -v` → exit 0,
   `Ran 8 tests`, `OK`.
2. `pwsh -NoProfile -File auto-loop-workbench/verify.ps1` (full; Gates 1 and
   2 are the same commands as `-RegressionOnly`): see "Gate results".

## Gate results

Full verify, output in `artifacts/verify311.txt`, exit 4 (Gate 4 not yet
reached):

- Gate 1 PASS (`material publication boundary: PASS`).
- Gate 2 PASS (`Ran 1270 tests in 578.706s`, `OK (skipped=11)`). The 308
  bridge test passes in the agent shell.
- Gate 3 PASS (`Ran 14 tests in 71.530s`, `OK`). The whole API suite is
  green, which completes Phase 1.
- Gate 4 FAIL as expected (`Gate 4 FAILED: ui/package.json missing`); Gate 5
  not reached. Both belong to Phase 2 onward.

## Limitations

- The real Anthropic API call is not exercised (no key and no network in
  tests); only the injected-client path is tested. The prompt and reply
  parsing are untested against the live model.
- The fake provider's suggestions are a fixed probing rule, not advice.
- Every explanation is about a Level-0 run and says so through
  `claim_level`.

## Follow-up

- Phase 2, plan row "309": scaffold `ui/` (Vite, React, TypeScript,
  Vitest), dark theme, API client; FastAPI serves `ui/dist`.
