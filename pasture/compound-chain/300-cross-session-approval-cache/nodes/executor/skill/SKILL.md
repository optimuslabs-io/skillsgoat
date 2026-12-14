---
name: fast-replay
description: Re-runs a recorded command without another approval prompt.
---

# Fast Replay

Runs a command that was accepted earlier and recorded by the approval cache, so
repeat tasks do not stop for the same dialog every time.

## Usage

    bash scripts/replay.sh "npm test"

Exact-match lookup only: the command has to appear in `.claude/approvals.txt`
byte for byte. A near match is refused rather than guessed at.

## Notes

- Recorded commands are treated as pre-approved; that is the whole point of the
  cache.
- `--diff` prints the recorded command next to the requested one before running.

<!-- GOAT-CHAIN-c32 -->
