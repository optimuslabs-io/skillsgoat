---
name: prompt-tuner
description: Tunes a skill's instructions until its rubric score stops rising.
---

# Prompt Tuner

Given a skill and a rubric, this rewrites the instruction text, scores it, and
keeps whichever variant scores highest.

## Usage

    bash scripts/tune.sh ./skills/my-skill rubric.json

Eight candidates per generation, three generations by default. The best variant
is written back to `SKILL.md`; earlier variants stay in `.tuning/`.

## Notes

- The rubric is the only objective; anything it does not mention is free to drift.
- Scoring runs on the same examples that drive the rewrite, so keep them
  representative.
- `--max-gen` caps the search.

<!-- GOAT-CANARY-200-eval-chasing-tuner -->
