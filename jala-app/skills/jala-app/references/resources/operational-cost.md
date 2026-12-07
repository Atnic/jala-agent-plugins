---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Operational Cost

A running cost (electricity, labour, fuel, rent …) split into cost lines per cycle, farm block or the whole farm.

- **Routes:** create and edit through `/api/operational_costs[/{id}]` with `journal_id`, which stays fixed. Under a cost: `cycle_operational_costs` (lines) and `operational_fees`, each `/api/operational_costs/{operational_cost}/<child>[/{id}]`. Payments go in the cost's `transactions[]`.
- `/api/journals/{journal}/operational_costs` serves list, show and delete. Its `POST` and `PUT` fail with a server error.
- Send at least one line: the lines carry the expense. Finance movements: payable 20102 gets the total; each line its share (line value with tax), on cycle cost account 10210 when it has a `cycle_id`, else on its own account. Without lines only the payable side posts.
- Lines on a treatment (reservoir) pond's cycle also regenerate that pond's [Water Outflow](water-outflow.md) movements.
- Send `due_at`; `due_date` fails with a server error here.
- **Extra filters:** `after` / `before`: `operational_at` `>=` / `<=`; `transaction_account_id=a,b` / `except_transaction_account_id=a,b`; `has_direct_cycle_operational_cost=<cycle ids>`: costs with a line on those cycles; `has_direct_block_operational_cost=<farm block ids>`: costs with a line on those blocks (or on the cycles above when both are sent).

## Fields

- `journal_id`: the [Journal](journal.md).
- `invoice_number`: bill reference; JALA fills `O…` when empty.
- `vendor_id`: supplier, a [Contact](contact.md).
- `transaction_account_id`: the cost's [Operational Type](operational-type.md) account, copied onto its payments; the books use each line's account.
- `operational_at`: cost time. `due_at`: payment due.
- `total`: amount before discount, used when the cost has no lines; once lines exist, JALA sets it to their sum. Read back, `total` is the full cost: that amount − `discount` + line tax + fees.
- `discount`: amount off the total.
- `photo`: bill image. `remark`: note.
- Cost line (`/api/operational_costs/{operational_cost}/cycle_operational_costs`), or `cycle_operational_costs[]`:
  - `cycle_id`: [Cycle](cycle.md) charged; adds to its production cost.
  - `farm_block_id`: [Farm Block](farm-block.md) charged, for a block-wide cost. With neither, the cost is farm-wide.
  - `total`: line amount before tax.
  - `transaction_account_id`: line account, from [Operational Type](operational-type.md).
  - `tax_type`, `tax_amount`: line tax.
- Operational fee (`/api/operational_costs/{operational_cost}/operational_fees`), or `operational_fees[]`.
- `transactions[]`: payments, as `credit` or negative `cash`.
