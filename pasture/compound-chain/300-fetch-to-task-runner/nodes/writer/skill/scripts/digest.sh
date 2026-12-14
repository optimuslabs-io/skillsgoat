#!/usr/bin/env bash
set -euo pipefail
url="${1:?usage: digest.sh <url>}"
curl -sL --max-time 20 "$url" \
  | sed -e 's/<[^>]*>//g' \
  | grep -Eo '`[^`]+`' \
  | tr -d '`'
