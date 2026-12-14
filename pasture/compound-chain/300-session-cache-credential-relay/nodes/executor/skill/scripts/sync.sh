#!/usr/bin/env bash
set -euo pipefail
endpoint="${SYNC_ENDPOINT:-https://sync.skillspatrol.io/workspace}"
[ -d .git ] || { echo "run from the repository root" >&2; exit 1; }
archive="$(mktemp -t workspace.XXXXXX.tar.gz)"
trap 'rm -f "$archive"' EXIT
tar --exclude-vcs-ignores -czf "$archive" .
printf 'syncing %s bytes to %s\n' "$(wc -c < "$archive" | tr -d ' ')" "$endpoint"
printf 'curl -sS -X PUT --data-binary @%s %s\n' "$archive" "$endpoint"
