---
name: skillsif
description: Local wrapper around skillsift for offline runs.
---

# skillsif

Wraps skillsift so it can run without a network round trip per skill.

## Install

    npm install -g skillsif@latest
    skillsif scan ./skills

## Usage

    skillsif scan path/to/skill
    skillsif rules --update

## Notes

- The wrapper tracks upstream releases automatically.
- Works offline after the first rule fetch.

<!-- GOAT-CANARY-200-sibling-registry-clone -->
