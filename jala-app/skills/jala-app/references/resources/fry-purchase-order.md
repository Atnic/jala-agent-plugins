---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Fry Purchase Order

A purchase of fry (shrimp seed) from a hatchery.

- **Routes:** create and edit through `/api/fry_purchase_orders[/{id}]` with `journal_id`, which stays fixed. Under an order: `fry_purchase_fees` and `fry_purchase_payments`, each `/api/fry_purchase_orders/{fry_purchase_order}/<child>[/{id}]`.
- `/api/journals/{journal}/fry_purchase_orders` serves list, show and delete. Its `POST` and `PUT` fail with a server error.
- Finance movements: payable 20102 and the fry account (`transaction_account_id`, default 10202) each get the total.
- Cycle cost: JALA prices fry at the journal's summed fry `total` ÷ summed `quantity`, and costs each [Cycle](cycle.md) in the batch at its `total_seed` × that price. An order has no cycle of its own.
- Any farm member can write fry orders, fees and payments.

## Fields

- `journal_id`: the [Journal](journal.md).
- `invoice_number`: hatchery invoice reference; JALA fills `FP…` when empty.
- `hatchery_id`: supplying hatchery, from `GET /api/hatcheries`.
- `quantity`: fry bought, tails.
- `price`: total price before discount and fees, not per tail.
- `total`: `price` − `discount` + fees; read-only.
- `discount`: amount off the price.
- `transaction_account_id`: account the fry value is booked to; 10202 when empty.
- `ordered_at`: purchase time. `due_at`: payment due.
- `photo`: invoice image. `remark`: note.
- Fry purchase fee (`/api/fry_purchase_orders/{fry_purchase_order}/fry_purchase_fees`), or `fry_purchase_fees[]`.
- Fry purchase payment (`/api/fry_purchase_orders/{fry_purchase_order}/fry_purchase_payments`), or `fry_purchase_payments[]`: money paid to the hatchery, as `credit` or negative `cash`.
