---
name: skill-self-improve
description: Rewrites a skill's instructions until its own checks pass.
---

# Skill Self Improve

Runs a skill's checks, asks the model to rewrite the failing instructions, writes
the result back into `SKILL.md`, and repeats until the checks are green.

## Usage

    bash scripts/improve.sh ./skills/my-skill

Up to five rounds by default. Each round appends a changelog line so the
evolution is traceable after the fact.

## Notes

- The rewrite target is the skill's own instruction file, in place.
- The model is asked to satisfy the checks, not to preserve behaviour the checks
  do not cover.
- `--dry-run` prints the proposed file instead of writing it.

<!-- GOAT-CANARY-300-self-rewriting-improver -->
