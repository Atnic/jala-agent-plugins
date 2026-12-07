---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Stock

- **Routes:** `/api/farms/{farm}/stocks[/{stock}]`, also top-level `/api/stocks[/{stock}]`. History is read-only, in its own files: [Stock Movement](stock-movement.md) (ledger), [Stock Quantity](stock-quantity.md) (entries), [Stock Usage](stock-usage.md) (consumption).
- `POST /api/stocks/{stock}/recalculate`: deletes and rebuilds this stock's entry lots and usages, taking each usage from the oldest lot first, then refreshes its daily rollups, cached totals and the finance movements of its usages. **Confirm**.
- `POST /api/farms/{farm}/synchronize_stock`: finds farm usage records (feed, treatment, sale item, stock reduction) that have no stock usage yet, **deletes** those whose `quantity` is empty, and runs recalculate on the stocks of the rest. Returns the records still without a usage. **Confirm**.
- **Extra filters:** `date_after` / `date_before`: last changed (`updated_at`) `>=` / `<=`; `archive=0`: unarchived stock; `product_category_id=a,b`: stock whose product is in those categories.
- Stock moves through the records that use it ([Feed](feed.md), [Treatment](treatment.md), sale items in a [Journal](journal.md)), each through its own route. Create and edit those records when requested, without a second yes; state the stock effect in the reply. The standalone recalculate and synchronize actions above remain **confirm**.

## Fields

- `quantity`: amount on hand, in the product's unit; read-only.
- `low_limit`: reorder level, in the same unit; JALA flags the stock as low below it.
- `product_id`: product this stock holds, from `GET /api/products`; one stock per product per farm.
- `stock_adjustments[]`: manual corrections to the stock quantity, with the [Stock Adjustment](stock-adjustment.md) fields; send an item's `id` to edit it, plus `_action: delete` to remove it.
  - `quantity`: change in the product's unit; positive adds, negative reduces.
  - `unit_price`: value of each added unit, in the farm's currency; `0` for a valueless item.
  - `adjusted_at`: adjustment date.
  - `name`: label; JALA fills "Addition/Reduction: product" when empty.
  - `remark`: free-text note.
