# Work 335 Result: user guide points to in-app provider keys

Thai companion: `2026-11-29_335_user-guide-in-app-provider-keys-result.th.md`

Plan: `2026-11-29_335_user-guide-in-app-provider-keys-plan.md`

Status: Completed

## Files changed

- `docs/workbench/USER_GUIDE.md` and `docs/workbench/USER_GUIDE.th.md`:
  - desktop-shortcut paragraph: in-app key entry is the simplest way; the
    Windows user environment variable stays as an alternative;
  - section 4 AI chat: mentions **Providers & API keys**;
  - section 6: new "In the app (recommended)" part (built-in keys, custom base-URL
    providers, `<DataDir>/.env`, plain-text warning, app values override
    environment, `https://` rule, URL change clears key, link to
    `ASSISTANT_PROVIDERS.md`); the old "environment variables only / never
    written to files" sentence is replaced; the variable table is kept; short
    `FU_CUSTOM_*` note; auto order now ends with custom providers;
  - section 7: the 503 row mentions the in-app option.
- Work log plan/result for Work 335 (EN + TH).

## Decisions

- The variable table and all needles of the hand-in acceptance test are kept.
- The Thai guide links the Thai provider guide.

## Validation (all exit 0)

1. `python -m unittest auto-loop-workbench.acceptance.test_workbench_handin -v` → `Ran 2 tests in 0.292s OK`
2. `git diff --cached --check` → no output.

## Limitations

Documentation only; behaviour was validated in Work 334.

## Follow-up

None.
