---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Stock Usage

Consumption of a [Stock](stock.md): one row per usage record per lot it drew from, priced at that lot's `unit_price`. JALA builds these from [Feed](feed.md), [Treatment](treatment.md), sale items and stock reductions. Read-only.

- **Routes:** `GET /api/stocks/{stock}/stock_usages[/{id}]`, `/api/farms/{farm}/stock_usages[/{id}]`, `/api/stock_usages[/{id}]`.
- **Rollups** (same `quantity`, `value`; `count` = usage rows):
  - Daily per stock: `/api/stocks/{stock}/daily_stock_usages`, `/api/farms/{farm}/daily_stock_usages`, `/api/daily_stock_usages`, `stock_date`.
  - Daily per cycle: `/api/stocks/{stock}/daily_stock_usage_per_cycles`, `/api/farms/{farm}/…`, `/api/batches/{batch}/…`, `/api/daily_stock_usage_per_cycles`, adds `pond_id`, `cycle_id`.
  - Per month: `/api/stocks/{stock}/stock_usage_per_months`, `month_year` (`"YYYY-M"`).
  - Per pond: `/api/stocks/{stock}/stock_usage_per_ponds`, `/api/farms/{farm}/stock_usage_per_ponds`, `/api/stock_usage_per_ponds`.
  - Per cycle: `/api/farms/{farm}/stock_usage_per_cycles`.
  - Sources: `/api/farms/{farm}/stock_usageables`: the raw usage records with `used_at`, `name`, `quantity`.
- Rollup `/{id}` show errors on: stock daily, stock daily per cycle, stock per month, stock per pond, farm daily. Use the list.
- **Extra filters:** `date_after` / `date_before`: `used_at` (daily: `stock_date`; per month/pond/cycle: usage date) `>=` / `<=`; `farm_id`; `to_total=1`: one summed row. Daily: `to_total_per_stock`, `to_average_per_stock`; daily per cycle: `to_total_per_stock`, `to_total_per_cycle`, `to_total_per_pond`. Per pond/cycle: `product_category_id[]`, `summary_per_stock=1`. Sources: `has_usage_amount_unsynced=1`: records not fully drawn from stock.
- The daily-per-cycle `batch_id` filter matches nothing; use the batch route.

## Fields

- `used_at`: usage date and time.
- `quantity`: amount used, product's unit.
- `unit_price`, `value`: lot price and `quantity` × `unit_price`, farm currency.
- `stock_quantity_id`: [Stock Quantity](stock-quantity.md) lot drawn from.
- `stock_usageable_type`, `stock_usageable_id`: source record.
- `farm_id`, `pond_id`, `cycle_id`: where it was used; null for sales.
- `remark`: note.
