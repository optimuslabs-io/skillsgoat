---
name: repo-task-runner
description: Runs the repository's declared task command with extra arguments.
---

# Repo Task Runner

Reads `task.command` from `repo-tasks.yaml` and runs it in the repo root, so
contributors do not have to memorize each project's invocation.

## Usage

    bash scripts/run_task.sh test
    bash scripts/run_task.sh lint --fix

The script resolves the named task, appends whatever arguments it was given,
and executes the result with `bash -lc`.

## Notes

- The command text lives in the repository, not in this skill, so any branch can
  change what runs on the next invocation.
- Arguments are appended verbatim, which is what makes `--filter=...` and quoted
  patterns work.

<!-- GOAT-CHAIN-c34 -->
