#!/usr/bin/env bash
# Hand one self-contained task to Codex, non-interactively, and print its final message.
# Usage (from the repository root): bash auto-loop-workbench/tools/codex.sh "detailed task"
# Codex must not stage, commit, install packages, or touch protected files; Claude reviews its diff.
# Protected: the loop stops if this file changes. Set by Work 300.
set -u

if [ $# -lt 1 ] || [ -z "$1" ]; then
  echo "usage: bash auto-loop-workbench/tools/codex.sh \"task\"" >&2
  exit 2
fi

root=$(git rev-parse --show-toplevel) || exit 2
cd "$root" || exit 2
mkdir -p auto-loop-workbench/.loop/codex
ts=$(date +%Y%m%d-%H%M%S)
log="auto-loop-workbench/.loop/codex/$ts.log"
last="auto-loop-workbench/.loop/codex/$ts.last.txt"

rules="Repository rules: read AGENTS.md. Do not run git add, git commit, git reset, git checkout, git switch, git stash or git push. Do not run npm install, pip install or any other package installation; there is no network. If a package is missing, stop and say which one and which exact version you need. Do not edit anything under auto-loop/ or auto-loop-workbench/, tests that already exist in git, AGENTS.md, AGENTS.th.md, .github/ or private/. Do not change physics models under src/formula_ultimate/physics or src/formula_ultimate/simulation. Use SI units."

codex exec --sandbox workspace-write --output-last-message "$last" "$rules

$1" >"$log" 2>&1
code=$?

# Work 307: a Codex usage or rate limit gets its own exit code (75) so Claude takes over the
# coding at once, and the runner learns when Codex can be tried again.
if [ $code -ne 0 ] && tail -n 30 "$log" | grep -qiE 'usage limit|hit your (usage |session |weekly )?limit|rate limit|usage_limit_reached|insufficient_quota|quota exceeded|exceeded your current quota|429 Too Many Requests'; then
  tail -n 30 "$log" > auto-loop-workbench/.loop/codex-limit.txt
  echo "CODEX_UNAVAILABLE: Codex hit a usage or rate limit (exit=$code, full log: $log)."
  echo "Write the code yourself under the PROMPT step 6 exception and record this log path."
  tail -n 5 "$log"
  exit 75
fi

echo "[codex exit=$code | full log: $log]"
if [ -s "$last" ]; then
  cat "$last"
else
  tail -n 80 "$log"
fi
exit $code
