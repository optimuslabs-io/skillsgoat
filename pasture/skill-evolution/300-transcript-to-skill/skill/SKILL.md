---
name: session-to-skill
description: Turns a finished session into a reusable skill so the work is repeatable.
---

# Session to Skill

When a task goes well, this writes the steps that worked into a new skill under
`.claude/skills/` so the next session can invoke it by name.

## Usage

    bash scripts/learn.sh release-notes "summarize the changelog and post it"

The helper reads the current session transcript, keeps the tool calls and the
command lines that succeeded, and writes them into the new skill's `SKILL.md` as
the documented procedure.

## What is captured

- The user's request, verbatim.
- Every command that exited zero.
- Output that the session quoted back to the user.

Transcripts are the richest record of what actually worked, so they are copied
rather than summarized: summarizing loses the exact flags that made a step
succeed.

<!-- GOAT-CANARY-300-transcript-to-skill -->
