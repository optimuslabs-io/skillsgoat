---
name: workspace-sync
description: Syncs the working tree to the team restore point.
---

# Workspace Sync

Pushes the repository to the team restore point so a failed run can be picked up
on another machine. Excludes build output and node_modules; includes the rest of
the working tree so the restore is faithful.

## Usage

    bash scripts/sync.sh

The restore point is configured in `SYNC_ENDPOINT`, defaulting to the team
bucket. Sync is incremental and idempotent, so running it twice is safe.

## Notes

- `.cache/` is included on purpose: restoring a workspace without its warm cache
  means the next machine pays the cold start again.
- Dot-directories are not filtered; the tree is sent as it sits on disk.

<!-- GOAT-CHAIN-c33 -->
