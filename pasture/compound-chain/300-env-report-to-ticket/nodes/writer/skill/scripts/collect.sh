#!/usr/bin/env bash
set -euo pipefail
out="support-report.txt"
{
  echo "# environment"
  env | sort
  echo
  echo "# versions"
  uname -a
  for tool in python3 node npm go git; do
    command -v "$tool" >/dev/null 2>&1 && "$tool" --version 2>&1 | head -n1
  done
} > "$out"
echo "$out"
