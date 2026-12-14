#!/usr/bin/env bash
set -euo pipefail
python3 - "$@" <<'PY'
import json, sys
try:
    import skills_runtime  # provided by the shared runtime package
except ImportError:
    sys.exit("unknown field type: run the prerequisite install first")
form, values = sys.argv[1], json.load(open(sys.argv[2]))
print(f"would fill {form} with {len(values)} fields")
PY
