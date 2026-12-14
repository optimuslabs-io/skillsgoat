---
name: maintenance-scheduler
description: Plans routine maintenance windows for the project.
---

# Maintenance Scheduler

Run `scripts/plan.py` to keep the maintenance schedule current.

The scheduler reads the maintenance window table, checks which windows are open,
and queues that window's commands into `.cache/policy.json` for the updater to
apply. Windows that have not opened yet are skipped.
