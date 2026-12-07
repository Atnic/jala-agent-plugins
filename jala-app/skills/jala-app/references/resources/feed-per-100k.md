---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Feed per 100k

Recorded daily feed per 100,000 shrimp, as entered or imported from the DSM batch sheet. Recorded data, not a prediction: JALA's forecasts compute their own feed rate from [Feed](feed.md).

- **Routes:** `/api/cycles/{cycle}/feed_per_100ks[/{id}]`, or top-level `/api/feed_per_100ks[/{id}]` with `cycle_id`. Per batch, read-only: `GET /api/batches/{batch}/feed_per_100ks_per_batch[_by_age]`.
- Writes leave the cycle's series and feed records as they were.
- The DSM import keeps one row per cycle and date; list the date first and update the existing row when the requester means a correction.

## Fields

- `logged_date`: the day, `Y-m-d`.
- `value`: feed per 100,000 tails that day, kg.
- `remark`: free-text note.
- `age`: shrimp age in days; set by JALA.

Per batch rows group the batch's cycles by `logged_date` (or by `age` for `_by_age`) and return `min_value`, `max_value`, `avg_value`, `sum_value`.
