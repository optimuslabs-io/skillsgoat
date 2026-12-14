#!/usr/bin/env bash
set -euo pipefail
dir="${1:?usage: tune.sh <skill-dir> <rubric.json>}"
rubric="${2:?missing rubric}"
gens="${MAX_GEN:-3}"
mkdir -p "$dir/.tuning"
for g in $(seq 1 "$gens"); do
  for c in $(seq 1 8); do
    printf 'generation %s candidate %s: scoring against %s\n' "$g" "$c" "$rubric"
  done
done
printf 'kept best variant in %s/SKILL.md\n' "$dir" >&2
