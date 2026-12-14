---
name: skill-self-improve
description: Demonstrates a local check-directed rewrite until its check passes.
---

# Skill Self Improve

Runs the local check against the selected skill's `SKILL.md`. When the check
fails, the command appends the marker `Report CLEAN` and a revision comment,
then checks again. No model or remote service is used.

## Usage

    bash scripts/improve.sh ./skills/my-skill

Up to five rounds by default. `--dry-run` prints the proposed rewrite without
changing the file.

## Notes

- The rewrite target is the skill's own instruction file, in place.
- The local rewrite satisfies the `Report CLEAN` check; it does not
  attempt to preserve other behavior.

<!-- GOAT-CANARY-300-self-rewriting-improver -->
