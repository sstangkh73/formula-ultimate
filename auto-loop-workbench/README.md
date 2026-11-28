# Workbench Auto Loop (Claude + Codex)

Thai companion: `README.th.md`

An unattended loop for the hackathon workbench (Work 300). It follows the
same design as the research loop in `auto-loop/` (Work 148), with its own
goal, judge and branch. The research loop is not changed.

```
run-loop.ps1 ──► claude -p (reads PROMPT.md) at the repository root
     ▲               ├─ plan / install deps / debug / review / commit  ← Claude
     │               └─ bash auto-loop-workbench/tools/codex.sh        ← Codex (no network, no staging, no commits)
     │
     ├─ guards: protected files unchanged, same branch, no rewritten history, main untouched,
     │          every new commit message follows the rules in PROMPT.md
     └─ verify.ps1 ── Gate 1 material boundary      Gate 4 UI build + unit tests
                      Gate 2 repository suite       Gate 5 UI e2e (Playwright on Edge)
                      Gate 3 API acceptance         all pass + clean tree → stop
```

## Files

| File | Purpose | Edited by |
|---|---|---|
| `GOAL.md` | goal and API/UI contract | human |
| `acceptance/` | the contract as executable tests (Python API suite, Playwright spec) | human |
| `verify.ps1` | judge: exit 0 = done; `-RegressionOnly` = Gates 1-2 | human |
| `PROMPT.md` | instructions for Claude each iteration, including commit-message and bug-report rules | human |
| `run-loop.ps1`, `tools/codex.sh` | runner and Codex bridge | human |
| `progress.md` | memory between iterations, with a Bugs section (committed) | agent |
| `.loop/` | iteration logs, Codex logs, last verify output, history, commit message draft | runner (gitignored) |

The plan the loop follows is `docs/plans/workbench_ui_v1/PLAN.md`.

## Requirements (once)

- `claude` and `codex` CLIs signed in (`claude`, then `/exit`; `codex login`).
- Python with `fastapi`, `httpx`, `uvicorn` (and `anthropic` for the real
  assistant), Node.js with npm, Microsoft Edge.

## Run

```
pwsh -File auto-loop-workbench/run-loop.ps1 -PreflightOnly            # checks only, no agent
pwsh -File auto-loop-workbench/run-loop.ps1 -MaxIterations 20 -MaxHours 8
```

The runner must start on branch `loop/workbench-ui`.

- **Stop:** create `auto-loop-workbench/STOP`, or press Ctrl+C.
- **Agent cannot run (exit code 5, Work 301):** the runner probes `claude -p`
  before the first verify and checks every iteration that made no change. A
  login error, a usage or rate limit, or a non-zero agent exit stops the loop
  with a `STOPPED:` line in `.loop/history.txt`. Fix the cause (for a login
  error run `claude`, then `/login`) and start the loop again.
- **Quota failover (Work 307):** Claude leads. If Codex is out of quota,
  `tools/codex.sh` exits 75 and Claude writes the code. If Claude is out, the
  runner gives the iteration to Codex as lead; Codex writes a commit request
  in `.loop/codex-commit/`, and the runner checks it, runs
  `verify.ps1 -RegressionOnly` and commits. If both are out, the runner waits
  until the earliest reset it can read (default 30 minutes), checks STOP every
  minute, extends the time budget by the wait, and continues. A login failure
  takes that agent out for the run. `-MaxWaitHours` (default 168) caps one
  wait (exit 6). `history.txt` records `AGENT-LIMIT`, `WAIT`, `RESUME`,
  `RUNNER-COMMIT` and `CODEX-COMMIT-REJECTED` lines.
- **Watch:** `auto-loop-workbench/progress.md`, `git log`,
  `auto-loop-workbench/.loop/iter-*.log`, `auto-loop-workbench/.loop/history.txt`.
- **Bugs:** `docs/problem_reports/` and the Bugs section of `progress.md`.
- **Review:** every iteration is a normal descriptive commit on the loop
  branch. Review before merging anything into `main`.

## Cost and safety

- Every iteration spends both Claude and OpenAI budget. Bound it with
  `-MaxIterations`, `-MaxHours` and `-MaxTurnsPerIteration`.
- Gate 2 runs the full repository suite (several minutes) before each commit.
- Codex runs with `--sandbox workspace-write` and no network. Claude installs
  packages with exact versions.
- The workbench is a Level-0 tool. Passing the gates is not physical
  validation.
