---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Sale Order

A sale of farm stock (feed, chemicals, other products). Harvested shrimp go in a [Harvest Sale Order](harvest-sale-order.md).

- **Routes:** `/api/journals/{journal}/sale_orders[/{id}]`, also top-level `/api/sale_orders[/{id}]` with `journal_id` (changing it moves the order; only payments resent in `sale_payments[]` follow). Under an order: `sale_items` (read-only), `sale_fees` and `sale_payments`, each `/api/sale_orders/{sale_order}/<child>[/{id}]`.
- Each sale item draws its `quantity` from its [Stock](stock.md), oldest lot first, on the `ordered_at` day; editing `stock_id` or `quantity` returns the old draw and takes it again. Too little stock fails the whole request with a server error naming the stock.
- Finance movements: the order total as receivable, and the sold stock's purchase value against each item's account. Delete removes the items (their stock returns), payments, returns and movements.
- `total` = items' `quantity × unit_price` − `discount` + items' `tax_amount` + fees; `paid` sums payments' `debit`. Read `total`; a sale item's `total_after_tax` multiplies by `tax_amount`.
- Nested `sale_items[]` `id`s match across every farm on both routes.
- **Extra filters:** `after` / `before`: `ordered_at` `>=` / `<=`; `journal_id`; `transaction_account_id=a,b` / `except_transaction_account_id=a,b`. Payments take the [Transaction](transaction.md) filters.

## Fields

- `invoice_number`: invoice reference, unique within the journal; JALA fills `S…` when empty.
- `customer_id`: buyer, a [Contact](contact.md).
- `transaction_account_id`: income account for the sale; JALA copies it onto each payment.
- `ordered_at`: sale time. `due_at`: payment due.
- `discount`: amount taken off the total.
- `photo`: invoice image. `remark`: note.
- Sale item (`/api/sale_orders/{sale_order}/sale_items`), read-only; write them as `sale_items[]`:
  - `stock_id`: farm [Stock](stock.md) sold.
  - `quantity`: amount sold, in the stock's product unit.
  - `unit_price`: price per unit.
  - `transaction_account_id`: account for the line; JALA fills the product category's account when empty.
  - `tax_type`, `tax_amount`: line tax.
- Sale fee (`/api/sale_orders/{sale_order}/sale_fees`), or `sale_fees[]`.
- Sale payment (`/api/sale_orders/{sale_order}/sale_payments`), or `sale_payments[]`: a payment; a negative `cash` is a refund to the buyer (sale return). `photo` works only in `sale_payments[]`. JALA sets `journal_id` and `transaction_account_id` from the order.
