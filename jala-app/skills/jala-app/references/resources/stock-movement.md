---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Stock Movement

A [Stock](stock.md)'s ledger: every entry lot and every usage in one list, with a running balance. Read-only.

- **Routes:** `GET /api/stocks/{stock}/stock_movements[/{id}]`.
- **Extra filters:** `date_after` / `date_before`: `moved_at` date `>=` / `<=`; `by_batch`: a [Batch](batch.md) id, keeping movements of its cycles plus farm-level movements between the batch start and its last cycle's finish.

## Fields

- `type`: `stock_entry` (purchase or stock addition) or `stock_out` (usage).
- `moved_at`, `moved_date`, `moved_time`: when the stock moved.
- `quantity`: change in the product's unit; positive in, negative out.
- `unit_price`: value per unit, farm currency; usages carry the price of the lot they drew from.
- `value`: `quantity` × `unit_price`, signed the same way.
- `last_quantity`: stock balance after this movement.
- `stock_quantity_id`: the [Stock Quantity](stock-quantity.md) lot involved.
- `stock_quantitiable_type`, `stock_quantitiable_id`: source of an entry (`App\PurchaseItem` or `App\StockAdjustment`).
- `stock_usageable_type`, `stock_usageable_id`: source of a usage (`App\Feed`, `App\Treatment`, `App\SaleItem`, `App\StockAdjustment`).
- `cycle_id`: [Cycle](cycle.md) a usage belongs to; null for farm-level movements.
- `remark`: note from the source record.
