---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Asset Purchase Order

The purchase of one or more [Assets](asset.md).

- **Routes:** `/api/asset_purchase_orders[/{id}]`, across the requester's farms; narrow with `farm_id__eq` or `journal_id__eq`. Under an order: `asset_purchase_items` and `asset_purchase_payments`, each `/api/asset_purchase_orders/{asset_purchase_order}/<child>[/{id}]`; fees at top-level `/api/asset_purchase_fees[/{id}]`. Item and fee writes take `asset_purchase_order_id` in the body.
- Finance movements, on the `ordered_at` day: `−total` on 20102 Debt; `+acquisition_value` on each asset's `asset_account_id`, and for an `existing` asset also on 30100 Retained Earnings. Each linked asset's depreciation is regenerated.
- **One asset per `assets[]` request:** each item replaces the order's asset list, so only the last one stays linked, and an update unlinks every asset left out. For several assets, create each with `POST /api/assets`, then list them in `asset_purchase_items[]` (`asset_id`, `price`).
- Send payments in the order's `asset_purchase_payments[]`, or give the order a `journal_id`: a payment on the payments route takes its farm from the journal, and without one it drops out of the farm's lists and reports.
- To delete an order, delete its payments first; with payments, the delete fails with a server error. Its assets stay, unlinked, with their depreciation unchanged.

## Fields

- `farm_id`: buying farm.
- `journal_id`: [Journal](journal.md); optional.
- `invoice_number`: supplier's reference; JALA fills `AP…` when empty.
- `ordered_at`: purchase date. `due_at`: payment due.
- `discount`: amount off the total, spread over the `new` assets' values.
- `photo`: invoice image. `remark`: note.
- `total`: `new` assets' line prices − `discount` + fees; read-only, with `total_fee`, `total_asset_price` and `total_acquisition_value`.
- `assets[]`: one asset to create or edit with the order: the [Asset](asset.md) fields plus `price`, its line price.
- Asset purchase item (`/api/asset_purchase_orders/{asset_purchase_order}/asset_purchase_items`), or `asset_purchase_items[]`:
  - `asset_id`: the [Asset](asset.md) bought.
  - `price`: line price.
- Asset purchase payment (`/api/asset_purchase_orders/{asset_purchase_order}/asset_purchase_payments`), or `asset_purchase_payments[]`: money paid, as `credit` or negative `cash`.
- Asset purchase fee (`/api/asset_purchase_fees`), or `asset_purchase_fees[]`.
