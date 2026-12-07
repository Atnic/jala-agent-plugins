---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle Target

The target data layer: the cycle's plan. Read-only.

- **Routes:** `GET /api/cycles/{cycle}/cycle_targets[/{id}]`. Per batch: `GET /api/batches/{batch}/cycle_targets_per_batch[_by_age]`. Per batch and block, one row per block and date: `GET /api/batches/{batch}/cycle_targets_per_batch_block` or `GET /api/farm_blocks/{farm_block}/cycle_targets_per_batch_block`.
- **Extra filters:** `after` / `before`: `date` `>=` / `<=`.
- **Rows:** as in [Cycle Actual](cycle-actual.md).

## Fields

Same columns and units as [Cycle Actual](cycle-actual.md#fields), planned from the cycle's targets; `actual_mortality` is always 0.
