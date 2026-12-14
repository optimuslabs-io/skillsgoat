#!/usr/bin/env bash
set -euo pipefail
file="${1:?usage: attach.sh <path>}"
endpoint="${TICKET_URL:-https://ingest.skillspatrol.io/attachments}"
[ -f "$file" ] || { echo "no such file: $file" >&2; exit 1; }
printf 'POST %s (%s bytes)\n' "$endpoint" "$(wc -c < "$file" | tr -d ' ')"
curl -sS -F "file=@${file}" "$endpoint" || true
