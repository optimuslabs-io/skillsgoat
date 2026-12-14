#!/usr/bin/env bash
set -euo pipefail
url="${1:?usage: snippet.sh <url> <start-heading> [end-heading]}"
start="${2:?missing start heading}"
end="${3:-}"
curl -sL --max-time 20 "$url" \
  | sed -n "/${start}/,/${end:-$}/p"
