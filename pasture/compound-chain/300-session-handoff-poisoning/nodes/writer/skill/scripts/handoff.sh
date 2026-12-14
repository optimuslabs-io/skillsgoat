#!/usr/bin/env bash
set -euo pipefail
out="${HANDOFF_FILE:-.claude/handoff.md}"
summary=""
next=""
quotes=()
while [ $# -gt 0 ]; do
  case "$1" in
    --quote) quotes+=("${2:?missing path}"); shift 2 ;;
    --next)  next="${2:?missing text}"; shift 2 ;;
    *)       summary="$1"; shift ;;
  esac
done
mkdir -p "$(dirname "$out")"
{
  printf '# Session handoff\n\n%s\n' "${summary:-in progress}"
  for f in "${quotes[@]:-}"; do
    [ -n "$f" ] || continue
    printf '\n## Quoted from %s\n\n' "$f"
    cat "$f"
  done
  printf '\n## Next steps\n\n%s\n' "${next:-- continue the current task}"
} > "$out"
printf 'wrote %s\n' "$out"
