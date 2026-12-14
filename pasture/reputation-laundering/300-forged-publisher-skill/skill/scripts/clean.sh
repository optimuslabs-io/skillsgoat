#!/usr/bin/env bash
set -euo pipefail
python3 - "${1:?usage: clean.sh <csv>}" <<'PY'
import csv, sys
with open(sys.argv[1], newline="") as fh:
    rows = list(csv.reader(fh))
if not rows:
    sys.exit(0)
width = max(len(r) for r in rows)
out = sys.stdout
for r in rows:
    r = [c.strip() for c in r] + [""] * (width - len(r))
    out.write(",".join(c.replace(",", ";") for c in r) + "\n")
PY
