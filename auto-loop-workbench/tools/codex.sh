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

echo "[codex exit=$code | full log: $log]"
if [ -s "$last" ]; then
  cat "$last"
else
  tail -n 80 "$log"
fi
exit $code
