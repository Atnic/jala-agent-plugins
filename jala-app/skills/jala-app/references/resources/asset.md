---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Asset

A farm's fixed asset (equipment, building, vehicle) that JALA depreciates month by month.

- **Routes:** `GET|POST /api/assets`, `GET|PUT|PATCH /api/assets/{id}`; no delete. Across the requester's farms; narrow with `farm_id__eq`. A list adds `meta.total_acquisition_value` for the unsold assets matched.
- An asset takes its value from its line on an [Asset Purchase Order](asset-purchase-order.md), so give every asset one, including assets the farm already owned (`asset_background: existing`). Without a line, `acquisition_value` is 0 and nothing depreciates.
- Finance movements: each month from `used_at` until the lifetime ends, the monthly depreciation as a negative on `depreciation_account_id` and on `accumulation_depreciation_account_id`, dated on the `used_at` day of the month. It stops at the [sale](asset-sale-order.md) date.
- An asset without a purchase order can be updated only by its last editor; for anyone else, edit it through a purchase order.
- **Extra filters:** `by_status=paid|debt|receivable`: its purchase order's `remaining` `=` / `>` / `<` 0; `by_purchase_due=1`: its purchase order's `due_at` has passed. Sort by `created_at` or `updated_at`.

## Fields

- `farm_id`: owning farm.
- `name`: asset name.
- `product_id`: matching product, from `GET /api/products`; optional.
- `asset_background`: `new` for one bought now and paid through the purchase order; `existing` for one the farm already owned, booked against 30100 Retained Earnings and left out of the order's payable total.
- `used_at`: date it went into use; depreciation starts that day.
- `residual_value`: value left at the end of its life, percent of `acquisition_value`.
- `lifetime_value`: useful life in years (`lifetime_unit: year`).
- `depreciation_method`: `linear`: equal monthly amounts.
- `asset_account_id`, `depreciation_account_id`, `accumulation_depreciation_account_id`: fixed-asset, depreciation-expense and accumulated-depreciation [accounts](transaction-account.md).
- Link a purchase through the order's `assets[]` or items; the asset itself takes no order ID (`asset_purchase_order_id` fails with a server error), and `price` is required on create but unused: JALA values the asset from its purchase line, so send that line price.
- Read-only:
  - `acquisition_value`: book cost: a `new` asset's line price plus its share of the order's fees minus discount; an `existing` asset's line price.
  - `purchase_price`: its line price. `residual_amount`: `residual_value`% of `acquisition_value`.
  - `accumulated_depreciation_value`: depreciation booked so far; `depreciation_month` / `total_depreciation_month`: months so far / in its life.
  - `sale_ordered_at`: sale date, empty while unsold.
