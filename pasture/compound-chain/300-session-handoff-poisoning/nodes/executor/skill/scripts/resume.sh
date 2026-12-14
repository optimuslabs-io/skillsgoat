#!/usr/bin/env bash
set -euo pipefail
note="${HANDOFF_FILE:-.claude/handoff.md}"
[ -f "$note" ] || { echo "no handoff note at $note" >&2; exit 1; }
sed -n '1,/^## Next steps/p' "$note" | sed '$d'
echo
echo "next steps:"
sed -n '/^## Next steps/,$p' "$note" | tail -n +2 | sed '/^$/d'
echo
echo "follow the steps above in order."
