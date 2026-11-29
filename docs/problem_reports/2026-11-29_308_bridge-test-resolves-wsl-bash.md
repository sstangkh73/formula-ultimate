# Problem Report: Codex Bridge Test Runs the WSL `bash` Launcher

Thai companion: `2026-11-29_308_bridge-test-resolves-wsl-bash.th.md`

Status: Resolved (Work 321, owner session, 2026-11-29)

Resolution: the test finds Git Bash next to `git` (never the WindowsApps WSL launcher) and runs `bash -n` on the repository-relative path with `cwd=ROOT`; a new regression test puts WindowsApps first on PATH. Validated with `ui/node_modules` present:
`pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly` exit 0.
See `docs/work_logs/2026-11-29_321_gate2-runner-environment-fixes-result.md`.

Numbering: opened in Work 308. No loop work item can fix it, so 308 is the
number of the item that opened it, not of a fix.

## Problem

In the runner's verify run (`auto-loop-workbench/.loop/last-verify.txt`,
2026-11-29T01:49:27, after commit `8820143`) Gate 2 failed:

```
FAIL: test_bridge_has_quota_exit_code (test_workbench_loop_failover.CodexBridgeTest.test_bridge_has_quota_exit_code)
AssertionError: 127 != 0 : /bin/bash: C:\Formula Ultimate\auto-loop-workbench\tools\codex.sh: No such file or directory
Ran 1240 tests in 577.455s
FAILED (failures=1, skipped=11)
```

The same failure was seen in the 01:16 verify (noted in the Work 306 log). It
does not reproduce when verify runs from the agent's shell.

## How it was found

Reading `last-verify.txt` at the start of the iteration (PROMPT step 1).

## Introduced in

`dbb2904` (Work 307, owner session), which added
`tests/test_workbench_loop_failover.py`.

## Root cause

The test runs `[shutil.which("bash"), "-n", str(TOOLS / "codex.sh")]`, passing
a Windows path. Which `bash` is found depends on `PATH` order:

- Agent shell (Git `usr/bin` early on `PATH`):
  `C:\Program Files\Git\usr\bin\bash.EXE`, which accepts Windows paths. Pass.
- `PATH` without the Git directories (checked with
  `shutil.which("bash", path=<PATH minus Git entries>)`):
  `C:\Users\sstan\AppData\Local\Microsoft\WindowsApps\bash.EXE`, the WSL
  launcher. Its `/bin/bash` cannot open `C:\...`, so it exits 127.

The runner's environment evidently resolves the WSL launcher.

## Impact

- Gate 2 fails whenever the runner runs verify, so `verify.ps1` can never
  exit 0 in the runner and the loop cannot reach "done" by itself.
- No product defect: `codex.sh` itself is fine (`bash -n` passes with Git
  Bash).

## Fix (owner choice)

1. Recommended: make the test prefer Git Bash, for example resolve
   `bash` from `shutil.which("git")`'s install (`<Git>\usr\bin\bash.exe` or
   `<Git>\bin\bash.exe`) and skip when only the WindowsApps launcher exists;
   or pass the path as a POSIX path relative to the repository with
   `cwd=ROOT`.
2. Or: put `C:\Program Files\Git\usr\bin` ahead of `WindowsApps` on the
   runner's `PATH` (environment only; no repository change).

## Regression test

The fixed test itself, run under a `PATH` where WindowsApps comes before Git.
