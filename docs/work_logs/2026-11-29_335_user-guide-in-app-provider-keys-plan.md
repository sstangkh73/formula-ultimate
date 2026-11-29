# Work 335 Plan: user guide points to in-app provider keys

Thai companion: `2026-11-29_335_user-guide-in-app-provider-keys-plan.th.md`

Status: Completed

## Objective

Follow-up of Work 334 after Work 333 was committed (`d3e6897`): make
`docs/workbench/USER_GUIDE.md` / `.th.md` match the code. Section 6 still says
keys are read from environment variables only and never written to files; Work
334 added in-app key entry saved to `<DataDir>/.env` and named custom URL
providers. The desktop-shortcut paragraph (Work 333) only offers a Windows user
environment variable for keys.

## Scope

- `USER_GUIDE.md` and `USER_GUIDE.th.md`:
  - desktop-shortcut paragraph: say the simplest way is to enter the key in the
    app (works from the shortcut); keep the environment-variable option;
  - section 4 AI chat bullet: mention **Providers & API keys**;
  - section 6: in-app entry first, where the `.env` file is, plain-text
    warning, app values override environment, custom providers and the
    `FU_CUSTOM_*` variables in short, link to `ASSISTANT_PROVIDERS.md`; keep the
    existing variable table;
  - section 7: the 503 row mentions the in-app option.
- No code change.

## Validation

1. `python -m unittest auto-loop-workbench.acceptance.test_workbench_handin -v`
   (guide contract still holds).
2. `git diff --cached --check`.

## Success criteria

Both commands exit 0; no guide sentence contradicts Work 334 behaviour.

## Risks

Guide drifting from code: wording taken from `settings.py`, `providers.py` and
`ASSISTANT_PROVIDERS.md`.

## Non-goals

No code, script or test change.
