---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Harvest Sale Order

A sale of harvested shrimp: groups [Harvest](harvest.md) rows into one invoice.

- **Routes:** `/api/harvest_sale_orders[/{id}]` with `journal_id` on create; it stays fixed. Payments: `/api/harvest_sale_orders/{harvest_sale_order}/harvest_sale_payments[/{id}]`.
- Finance movements: receivable, discount, harvest revenue on account 40202, and the harvests' production cost from [Harvest](harvest.md) `cost`.
- Writes that send `harvests[]` **clear series** for each touched harvest's cycle, and so does a delete. Delete unlinks the harvests (they stay) and deletes the payments.
- `sub_total` sums the linked harvests' `selling_price`, so here `selling_price` is a harvest's whole sale value: multiply a per-kg price by `weight` first. `total` = `sub_total` − `discount`; `paid` sums payments' `debit`.
- **Extra filters:** none. Payments take the [Transaction](transaction.md) filters.

## Fields

- `journal_id`: the [Journal](journal.md) the sale belongs to.
- `invoice_number`: reference, unique within the journal; JALA fills `HS…` when empty.
- `customer_id`: buyer, a [Contact](contact.md).
- `ordered_at`: sale time. `due_at`: payment due.
- `discount`: amount taken off the total.
- `photo`: invoice image; on update, `angle_rotate_image` (degrees) rotates it first. `remark`: note.
- `transaction_account_id`: always 40202; read-only.
- `harvests[]`: the [Harvest](harvest.md) rows sold, with the Harvest fields. Without `id` it creates a harvest (send `cycle_id`); with `id` it links and edits that harvest; `_action: disconnect` unlinks it and keeps it; `_action: delete` deletes it.
- Harvest sale payment (`/api/harvest_sale_orders/{harvest_sale_order}/harvest_sale_payments`), or `harvest_sale_payments[]`: a payment; a negative `cash` is a refund. In `harvest_sale_payments[]` send `transaction_account_id` (the income account); the payment route sets 40202 itself.
