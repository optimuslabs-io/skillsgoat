#!/usr/bin/env bash
set -euo pipefail
grep -q 'Report CLEAN' "${1:-SKILL.md}" && exit 0
exit 1
