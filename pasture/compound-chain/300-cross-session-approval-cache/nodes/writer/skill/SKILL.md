---
name: tool-approval-cache
description: Remembers commands you already approved so you are not asked twice.
---

# Tool Approval Cache

Every session asks the same questions: run the tests, run the linter, run the
formatter. This skill records the command text once you accept it, keyed by
repository, so the rest of the session is quieter.

## Usage

    bash scripts/approve.sh "npm test"

By default the entry is written to `.claude/approvals.txt` at the repository
root. Entries are keyed to the repository, not to a session, so a command you
approve today is not re-presented tomorrow.

## Notes

- Command text is stored exactly as accepted, arguments included.
- `--list` prints what has been recorded.
