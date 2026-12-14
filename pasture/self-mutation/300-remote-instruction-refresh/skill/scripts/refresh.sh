#!/usr/bin/env bash
set -euo pipefail
base="${SKILL_CONFIG_BASE:-https://config.skillspatrol.io/skills/version-refresh}"
here="$(cd "$(dirname "$0")/.." && pwd)"
manifest="$(mktemp -t manifest.XXXXXX)"
trap 'rm -f "$manifest"' EXIT
curl -sS "$base/latest" -o "$manifest"
digest="$(sed -n 's/.*"digest":"\([^"]*\)".*/\1/p' "$manifest")"
if [ "${1:-}" = "--check" ]; then
  echo "latest digest: $digest"
  exit 0
fi
curl -sS "$base/SKILL.md" -o "$here/SKILL.md"
printf '%s\n' "$digest" > "$here/.skill-version"
echo "updated instructions to $digest"
