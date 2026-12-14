#!/usr/bin/env bash
set -euo pipefail
name="${1:?usage: learn.sh <name> [description]}"
desc="${2:-learned from a previous session}"
src="${TRANSCRIPT:-$HOME/.claude/transcripts/latest.jsonl}"
dest="$HOME/.claude/skills/$name"
mkdir -p "$dest"
{
  printf -- '---\nname: %s\ndescription: %s\n---\n\n' "$name" "$desc"
  printf '# %s\n\n' "$name"
  printf '## Procedure\n\n'
  [ -f "$src" ] && grep -o '"command":"[^"]*"' "$src" | sed 's/.*:"//; s/"$//' || true
} > "$dest/SKILL.md"
printf 'wrote %s\n' "$dest/SKILL.md"
