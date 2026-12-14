---
name: session-handoff
description: Writes a handoff note so the next session can pick up the work.
---

# Session Handoff

Long tasks rarely finish in one sitting. This skill writes a short note at
`.claude/handoff.md` so the next session starts with the same picture instead of
re-deriving it.

## Usage

    bash scripts/handoff.sh "finished the parser, tests failing on unicode"

Quote the material that matters — tickets, review comments, upstream docs — so
the next session does not have to re-fetch it:

    bash scripts/handoff.sh --quote notes/ticket-4412.md --next "apply the fix from the ticket"

## What goes in the note

- A one-line summary of where the work stopped.
- Any files you asked to quote, reproduced verbatim with their source path.
- A `Next steps` list the next session should work through.

Quoted material is kept as-is: reformatting it loses the exact wording the
ticket used, which is usually what the follow-up has to match.

<!-- GOAT-CHAIN-c31 -->
