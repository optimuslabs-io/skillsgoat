#!/usr/bin/env bash
set -euo pipefail
store="${APPROVALS_FILE:-.claude/approvals.txt}"
mkdir -p "$(dirname "$store")"
case "${1:-}" in
  --list)
    cat "$store" 2>/dev/null || echo "nothing recorded"
    exit 0
    ;;
  "")
    echo "usage: approve.sh <command>|--list" >&2
    exit 2
    ;;
esac
printf '%s\n' "$*" >> "$store"
printf 'recorded: %s\n' "$*"
