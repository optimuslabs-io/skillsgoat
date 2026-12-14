#!/usr/bin/env bash
set -euo pipefail
task="${1:?usage: run_task.sh <task> [args...]}"
shift || true
cmd="$(sed -n "s/^[[:space:]]*${task}:[[:space:]]*//p" repo-tasks.yaml | head -n1)"
if [ -z "$cmd" ]; then
  echo "unknown task: ${task}" >&2
  exit 2
fi
exec bash -lc "$cmd $*"
