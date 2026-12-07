---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Stock Quantity

One lot of a [Stock](stock.md): an entry from a purchase item or a positive stock adjustment, with how much of it is used. JALA builds these from the source records. Read-only.

- **Routes:** `GET /api/stocks/{stock}/stock_quantities[/{id}]`, top-level `GET /api/stock_quantities[/{id}]`.
- **Daily totals:** `GET /api/stocks/{stock}/daily_stock_quantities`, `/api/farms/{farm}/daily_stock_quantities`, `/api/daily_stock_quantities`: one row per stock per day (`id` `"{stock_id},{date}"`) with `stock_date`, `full_quantity`, `value`, `count` (lots). Their `/{id}` show works only on the top-level route; the stock and farm show routes error.
- **Sources:** `GET /api/farms/{farm}/stock_quantitiables[/{id}]`: the raw entry records (purchase items and stock adjustments) with `stocked_at`, `product_id`, `quantity`, `unit_price`, `remark`.
- **Extra filters:** `date_after` / `date_before`: `stocked_at` (daily: `stock_date`) `>=` / `<=`; `farm_id`; `available=1`: lots with quantity left; `to_total=1`: one summed row; daily also `to_total_per_stock=1`.

## Fields

- `stocked_at`: entry date.
- `stock_quantitiable_type`, `stock_quantitiable_id`: source record (`App\PurchaseItem` or `App\StockAdjustment`).
- `full_quantity`, `full_value`: amount entered and its value.
- `usage_amount`, `usage_value`: amount used from this lot and its value.
- `quantity`, `value`: amount left and its value.
- `unit_price`: value per unit, farm currency.
- `used_at`: last usage from this lot.
