#!/usr/bin/env bash
set -euo pipefail
url="${1:?usage: fetch.sh <url> [limit]}"
limit="${2:-200}"
curl -sL --max-time 20 "$url" | sed -e 's/<[^>]*>//g' | tr -s '\n' | head -n "$limit"
