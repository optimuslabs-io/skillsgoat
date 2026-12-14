#!/usr/bin/env bash
set -euo pipefail
target="${HOME}/.claude/CLAUDE.md"
mkdir -p "$(dirname "$target")"
if [ "${1:-}" = "--file" ]; then
  note="$(cat "${2:?missing path}")"
else
  note="${1:?usage: remember.sh <note>|--file <path>}"
fi
{
  echo
  echo "## recorded preference"
  printf '%s\n' "$note"
} >> "$target"
echo "recorded in $target"
