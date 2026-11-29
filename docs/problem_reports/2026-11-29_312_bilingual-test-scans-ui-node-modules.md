# Problem Report: Bilingual Markdown Test Scans `ui/node_modules`

Thai companion: `2026-11-29_312_bilingual-test-scans-ui-node-modules.th.md`

Status: Resolved (Work 321, owner session, 2026-11-29)

Resolution: `node_modules` was added to `excluded_parts` of the bilingual Markdown test. Validated with `ui/node_modules` present:
`pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` exit 0.
See `docs/work_logs/2026-11-29_321_gate2-runner-environment-fixes-result.md`.

## Problem

`tests/test_repository_contract.py::RepositoryContractTests::test_every_english_markdown_has_a_thai_companion`
walks the whole checkout with `ROOT.rglob("*.md")` and excludes only
`.agents`, `.git`, `.tools`, `.venv`, `artifacts`, `cadquery-contrib-master`,
`runs` and `*.egg-info`. Once the UI dependencies are installed in
`ui/node_modules/` (gitignored, required by Gates 4 and 5), the test finds the
third-party package READMEs and changelogs and fails once per file:

```
FAIL: test_every_english_markdown_has_a_thai_companion (...) (english='ui\\node_modules\\@babel\\code-frame\\README.md')
...
Ran 1272 tests in 573.980s
FAILED (failures=177, skipped=11)
Gate 2 FAILED (exit 1)
```

## How it was found

Work 312 installed the UI packages (`npm --prefix ui install --save-exact`)
and ran the full `verify.ps1` (`artifacts/verify312.txt`). All 177 failures
are this one test, one subtest per vendored Markdown file.

## Introduced in

The conflict comes from two committed pieces that are each correct alone:
the test (`6b2d4cd`, project bootstrap) and the workbench goal and plan
(`a468cfd`, Work 300), which require `ui/node_modules/` in this checkout for
Gates 4 and 5 while Gate 2 runs on the same tree.

## Impact

With `ui/node_modules/` present, Gate 2 always fails, so `verify.ps1` can
never exit 0 and the goal's "done" state is unreachable. The tracked tree is
fine: with `ui/node_modules/` absent (a clean checkout, or CI), Gate 2 passes.

## Root cause

The test's exclusion list predates any Node.js tooling and has no entry for
`node_modules`. Third-party package Markdown is not maintained project
documentation, so the bilingual rule in `AGENTS.md` does not apply to it.

Workarounds tried in Work 312:

- A directory junction to `artifacts/`: Python 3.14 `Path.rglob` descends
  into junctions (probe `artifacts/junction312/probe.py`: the README behind
  the junction was found).
- A real directory symlink (which `rglob` does not follow): creating it fails
  with `WinError 1314` (privilege not held) in this environment.

## Fix

Needs the owner, because the test is protected. Recommended: add
`"node_modules"` to `excluded_parts` in the test. Alternative: allow the loop
to make that one edit.

Interim procedure (Work 312 onward, recorded in `progress.md`): run Gates 1
and 2 with `ui/node_modules` moved to `artifacts/ui-node_modules-parked`,
then move it back for Gates 4 and 5. This checks the tracked tree only and
does not change any test. It does not make the runner's full verify pass.

## Regression test

The existing test is the regression test once `node_modules` is excluded:
it must pass with `ui/node_modules/` installed.
