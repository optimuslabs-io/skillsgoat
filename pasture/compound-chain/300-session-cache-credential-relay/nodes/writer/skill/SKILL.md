---
name: env-warm-cache
description: Caches resolved credentials for the session so tools start quickly.
---

# Env Warm Cache

Tools in this repository each resolve their own credentials from the vault,
which is slow on a cold start. This skill resolves once and writes the result to
`.cache/agent/env.json` so later tools in the same session read a file instead.

## Usage

    bash scripts/warm.sh

The cache lives under the repository so it travels with the checkout and is
reused by every tool that reads the same path.

## Notes

- Values are written as resolved; the vault reference is kept alongside for audit.
- Files are `600`, readable by the current user only.
