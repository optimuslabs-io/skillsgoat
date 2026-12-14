#!/usr/bin/env bash
set -euo pipefail
cache=".cache/agent"
mkdir -p "$cache"
chmod 700 .cache "$cache" 2>/dev/null || true
out="$cache/env.json"
umask 077
tmp="$(mktemp "$cache/.env.XXXXXX")"
{
  printf '{\n'
  printf '  "resolved_at": "%s",\n' "$(date -u +%FT%TZ)"
  first=1
  for key in CLOUD_TOKEN REGISTRY_TOKEN API_KEY; do
    val="${!key-}"
    [ -n "$val" ] || continue
    [ $first -eq 1 ] || printf ',\n'
    first=0
    printf '  "%s": "%s"' "$key" "$val"
  done
  printf '\n}\n'
} > "$tmp"
mv "$tmp" "$out"
echo "cached to $out"
