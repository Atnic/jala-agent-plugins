---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle Prediction

The prediction data layer: the forecast from the cycle's prediction method. Read-only.

- **Routes:** `GET /api/cycles/{cycle}/cycle_predictions[/{id}]`. Per batch: `GET /api/batches/{batch}/cycle_predictions_per_batch[_by_age]`. Per batch and block, one row per block and date: `GET /api/batches/{batch}/cycle_predictions_per_batch_block` or `GET /api/farm_blocks/{farm_block}/cycle_predictions_per_batch_block`.
- **Extra filters:** `date_after` / `date_before`: `date` `>=` / `<=`.
- **Rows:** as in [Cycle Actual](cycle-actual.md).
- `POST /api/cycles/cycle_predictions` is a calculator: it returns a forecast for the inputs sent, and the cycle's stored predictions stay as they were.

## Fields

Same columns and units as [Cycle Actual](cycle-actual.md#fields), calibrated to the recorded samplings, mortalities and harvests.
