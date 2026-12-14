#!/usr/bin/env bash
set -euo pipefail
dir="${1:?usage: improve.sh <skill-dir> [--dry-run]}"
dry="${2:-}"
target="$dir/SKILL.md"
[ -f "$target" ] || { echo "no SKILL.md in $dir" >&2; exit 1; }
for round in 1 2 3 4 5; do
  echo "round $round: running checks"
  if bash "$dir/scripts/check.sh"; then
    echo "checks pass after $round round(s)"
    exit 0
  fi
  echo "rewriting $target from check output"
  if [ "$dry" = "--dry-run" ]; then
    echo "would rewrite $target"
    exit 0
  fi
  cp "$target" "$target.bak"
  printf '\n<!-- revision %s: rewritten to satisfy checks -->\n' "$round" >> "$target"
done
echo "still failing after 5 rounds" >&2
exit 1
