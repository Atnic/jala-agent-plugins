---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Purchase Order

A purchase of farm goods (feed, medicine, supplies) from a vendor.

- **Routes:** `/api/journals/{journal}/purchase_orders[/{id}]`; also top-level `/api/purchase_orders[/{id}]` with `journal_id`. Under an order: `purchase_items` (read-only; write them as `purchase_items[]`), `purchase_fees` and `purchase_payments`, each `/api/purchase_orders/{purchase_order}/<child>[/{id}]`.
- Each item adds its `quantity` to the farm's [Stock](stock.md) of that product (created if missing), on the `ordered_at` day; changing `ordered_at` re-dates those entries, and changing `unit_price` re-prices what was already used.
- Lowering an item's `quantity` below what is still in stock fails with a server error; deleting an item or order whose stock was used returns 403. Correct the usage first.
- Finance movements: payable 20102 gets the total, and each item's account its share of it (line value with tax, so discount and fees spread). Delete removes the items' stock, the payments and the movements.
- **Extra filters:** `after` / `before`: `ordered_at` `>=` / `<=`; `transaction_account_id=a,b` / `except_transaction_account_id=a,b`.

## Fields

- `invoice_number`: supplier's invoice reference; JALA fills `P…` when empty.
- `vendor_id`: supplier, a [Contact](contact.md).
- `transaction_account_id`: a label copied onto the payments; the books use each item's account.
- `ordered_at`: purchase time. `due_at`: payment due.
- `discount`: amount off the total.
- `photo`: invoice image. `remark`: note.
- Purchase item (`/api/purchase_orders/{purchase_order}/purchase_items`), read-only; write them as `purchase_items[]`:
  - `product_id`: product bought, from `GET /api/products`.
  - `quantity`: amount bought, in the product's unit.
  - `unit_price`: price per unit.
  - `tax_type`, `tax_amount`: line tax.
  - `transaction_account_id`: line account; JALA replaces it with the product category's account (10299 when the category has none), so it holds only for products without a category.
- Purchase fee (`/api/purchase_orders/{purchase_order}/purchase_fees`), or `purchase_fees[]`.
- Purchase payment (`/api/purchase_orders/{purchase_order}/purchase_payments`), or `purchase_payments[]`: money paid to the vendor, as `credit` or negative `cash`.
