---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Asset Sale Order

The sale of one or more [Assets](asset.md).

- **Routes:** `/api/asset_sale_orders[/{id}]`, across the requester's farms; narrow with `farm_id__eq` or `journal_id__eq`. Under an order: `asset_sale_items`, `asset_sale_fees` and `asset_sale_payments`, each `/api/asset_sale_orders/{asset_sale_order}/<child>[/{id}]`. Item writes take `asset_sale_order_id` in the body.
- Finance movements, on the `ordered_at` day: `+total` on 10100 Account Receivable and on 70099 Other Income; per sold asset, `−acquisition_value` on its asset account and `+accumulated_depreciation_value` on its accumulated-depreciation account; a negative `profit` as a loss on 80999. Each sold asset's depreciation stops at the sale date.
- Send payments in the order's `asset_sale_payments[]`: the payments route saves a payment with no farm, so it drops out of the farm's lists and reports.

## Fields

- `farm_id`: selling farm.
- `journal_id`: [Journal](journal.md); optional.
- `invoice_number`: reference; JALA fills `AS…` when empty.
- `ordered_at`: sale date. `due_at`: payment due.
- `discount`: amount off the total.
- `photo`: invoice image. `remark`: note.
- Read-only: `total` (item prices − `discount` + fees), `total_fee`, the sold assets' `total_acquisition_value` and `total_accumulated_depreciation_value`, `profit` (`total` − their book value).
- Asset sale item (`/api/asset_sale_orders/{asset_sale_order}/asset_sale_items`), or `asset_sale_items[]`:
  - `asset_id`: the [Asset](asset.md) sold.
  - `price`: its sale price.
- Asset sale fee (`/api/asset_sale_orders/{asset_sale_order}/asset_sale_fees`), or `asset_sale_fees[]`.
- Asset sale payment (`/api/asset_sale_orders/{asset_sale_order}/asset_sale_payments`), or `asset_sale_payments[]`: money received, as `debit` or positive `cash`; the payments route ignores `debit`, so send positive `cash` there.
