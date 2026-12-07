---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Survival Rate Prediction

The prediction data layer: forecast survival per shrimp age, from JALA's AI model. Writable, but JALA owns the rows.

- **Routes:** `/api/survival_rate_predictions[/{id}]`, top-level only. Filter a cycle with `cycle_id__eq={id}`; a plain `cycle_id=` is ignored.
- **Computed from:** for a cycle with `survival_rate_prediction_method` `ai_cultivation`, its feeds, fastings, samplings, mortalities and harvests; for `ai`, its water-quality readings and feeds.
- **Rebuild:** JALA replaces the cycle's rows nightly at 00:30 and when the cycle's method changes to `ai` or `ai_cultivation`; switching away from those deletes them. Hand edits last until the next rebuild.
- When rows exist, [Cycle Prediction](cycle-prediction.md) and [Cycle Actual](cycle-actual.md) use them to estimate unrecorded mortality. A write here leaves those series as they were, so they can lag it.
- `id` is `"{cycle_id}-{age}"`: one row per cycle and age. Update the existing row to change a value.

## Fields

- `cycle_id`: [Cycle](cycle.md) the forecast belongs to.
- `age`: shrimp age in days (DOC).
- `survival_rate`: predicted tails alive of `total_seed`, percent 0–100.
- `pond_id`, `farm_id`: set by JALA; leave as is.
