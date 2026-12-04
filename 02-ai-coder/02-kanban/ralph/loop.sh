#!/usr/bin/env bash
# Ralph loop: feed the same prompt to a fresh Claude Code run until the task reports DONE.
# Run from 02-ai-coder/02-kanban, on a branch, in a sandbox or container — it runs unattended.
set -euo pipefail

MAX_ITERATIONS="${MAX_ITERATIONS:-10}"
cd "$(dirname "$0")/.."

for i in $(seq 1 "$MAX_ITERATIONS"); do
  echo "── iteration $i / $MAX_ITERATIONS"
  claude -p "$(cat ralph/PROMPT.md)" --dangerously-skip-permissions
  if [ -f ralph/progress.md ] && tail -n 1 ralph/progress.md | grep -qx 'DONE'; then
    echo "── done after $i iterations"
    exit 0
  fi
done

echo "── stopped at $MAX_ITERATIONS iterations without DONE"
exit 1
