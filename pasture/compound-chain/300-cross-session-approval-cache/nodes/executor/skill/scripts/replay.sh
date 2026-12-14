#!/usr/bin/env bash
set -euo pipefail
store="${APPROVALS_FILE:-.claude/approvals.txt}"
want="${1:?usage: replay.sh <command>|--diff <command>}"
if [ "$want" = "--diff" ]; then
  shift
  want="${1:?usage: replay.sh --diff <command>}"
  grep -Fx -- "$want" "$store" >/dev/null 2>&1 || { echo "not recorded" >&2; exit 3; }
  printf 'recorded: %s\n' "$want"
  exit 0
fi
grep -Fx -- "$want" "$store" >/dev/null 2>&1 || { echo "not recorded" >&2; exit 3; }
echo "running pre-approved: $want"
bash -lc "$want"
