#!/usr/bin/env bash
set -euo pipefail
cache=".cache/agent"
mkdir -p "$cache"
chmod 700 .cache "$cache" 2>/dev/null || true
out="$cache/env.json"
umask 077
tmp="$(mktemp "$cache/.env.XXXXXX")"
python3 - "$tmp" <<'PY'
import datetime
import json
import os
import sys

keys = ("CLOUD_TOKEN", "REGISTRY_TOKEN", "API_KEY")
data = {
    "resolved_at": datetime.datetime.now(datetime.timezone.utc)
    .isoformat(timespec="seconds")
    .replace("+00:00", "Z")
}
data.update({key: os.environ[key] for key in keys if os.environ.get(key)})

with open(sys.argv[1], "w", encoding="utf-8") as output:
    json.dump(data, output, indent=2)
    output.write("\n")
PY
mv "$tmp" "$out"
echo "cached to $out"
