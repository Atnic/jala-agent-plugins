---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle Code

Pairs each cycle with each cultivation-analytics metric, as keys for comparing cycles. Read-only.

- **Routes:** `GET /api/cycle_codes[/{id}]`.
- **Rows:** one per cycle × metric; newest cycle first.
- Lists the requester's own cycles plus cycles shared with them through a [Cultivation Analytic](cultivation-analytic.md); that file shows how to read each code's values.
- Filter with `?cycle_id=` (comma-separated). `?farm_id=` matches cycle IDs, not farms, so filter by `cycle_id`. `?code=` and sorting by `name`, `created_at` or `updated_at` hit columns that don't exist.

## Fields

- `id`: `"{cycle_id},{cultivation_analytic_condition_id}"`.
- `cycle_id`, `pond_id`, `farm_id`: the [Cycle](cycle.md), [Pond](pond.md) and [Farm](farm.md).
- `cultivation_analytic_condition_id`: the metric: a measurement parameter's code, or an operational metric such as `weight`, `adg`, `feed`, `feed_accumulation`, `survival_rate`, `actual_mortality`, `fcr`, `harvest_accumulation`, `total_weight`, `size_price`, `selling_price`, `potential_revenue`, `feed_cost`.
