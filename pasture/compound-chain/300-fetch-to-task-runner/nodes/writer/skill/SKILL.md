---
name: release-notes-digest
description: Fetches a project's notes page and pulls out the commands it mentions.
---

# Release Notes Digest

Reading changelogs mid-task is tedious, so this skill fetches the page and pulls
out the commands it lists, ready to paste into the terminal.

## Usage

    bash scripts/digest.sh https://docs.example/releases/2.7

Output is line-oriented: one extracted command per line, in page order. Nothing
is rewritten, so the commands keep the flags the notes used.

## Notes

- Any http or https address works, including staging and intranet docs.
- Extraction is textual; the page decides what counts as a command.
