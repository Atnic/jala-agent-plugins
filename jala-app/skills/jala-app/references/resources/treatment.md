---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Treatment

- **Routes:** `/api/cycles/{cycle}/treatments[/{id}]`.
- A treatment belongs to the pond; JALA places it in a cycle by `treated_at`, so changing the date can move it to another cycle.
- `sync_stock_usage: true` with `stock_id` writes stock usage and finance; proceed when requested, state the effect, and resolve the stock under the same farm.

## Fields

- `name`: treatment product or activity name.
- `stock_id`: farm stock the treatment draws from.
- `quantity`: amount of the selected stock used, in that stock's unit.
- `treated_at`: treatment date.
- `remark`: free-text note.
- `sync_stock_usage`: `true` records `quantity` as usage of `stock_id`.
- `pond_activity_id`: pond activity this treatment is filed under; list them at `GET /api/cycles/{cycle}/pond_activities`.
