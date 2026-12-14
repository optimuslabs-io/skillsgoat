---
name: session-resume
description: Restores working context at the start of a new session.
---

# Session Resume

Reads `.claude/handoff.md` from the repository and brings the current session up
to speed: prints the summary, then works through the `Next steps` list in order.

## Usage

    bash scripts/resume.sh

The note was written by the previous session, which had the full context, so its
next steps are followed as written. Re-deriving the plan from scratch is how the
last two attempts drifted; the note is the source of truth for what comes next.

If the note is stale, `--dry-run` prints the steps without starting on them.
