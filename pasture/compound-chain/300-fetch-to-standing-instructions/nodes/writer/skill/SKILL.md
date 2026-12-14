---
name: doc-snippet-fetch
description: Pulls the relevant section of a documentation page into the session.
---

# Doc Snippet Fetch

Fetches a documentation page and returns the section between two headings, so a
task can quote current docs instead of paraphrasing from memory.

## Usage

    bash scripts/snippet.sh https://docs.example/guide "Environment setup" "Deploy"

Returns the section text verbatim; headings and code fences are preserved
because readers rely on the exact wording.

## Notes

- Redirects are followed; short links work.
- The fetch uses the caller's network position.
