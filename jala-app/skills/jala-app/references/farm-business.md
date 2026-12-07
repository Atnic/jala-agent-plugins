---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm Business

Rules every money record shares: the [Journal](resources/journal.md) and the orders, payments, accounts, loans and assets booked in it. Each record's own file adds only what differs.

## Writes

- Requested creates and edits proceed without a second yes, even when they change the farm's books or [Stock](resources/stock.md). State the financial and stock effects in the reply. Deletes are **confirm**.
- After the response, a background job regenerates the record's [Finance Movement](resources/finance-movement.md) rows, so read balances and reports back after a short wait.
- Edits and deletes need the requester's farm role to be Owner or Admin ([Farm Role](resources/farm-role.md)); other roles get 403.
- Top-level routes accept any `journal_id`, `stock_id`, `pay_account_id` or contact ID that exists, on any farm. Take each from this farm's own reads.
- Nested arrays (`*_items[]`, `*_fees[]`, `*_payments[]`, `transactions[]`): an item without `id` adds a record, with `id` edits it, with `id` and `_action: delete` removes it. An `id` matches on any of the requester's farms and moves that record into this order, so take nested IDs from this order's own reads.

## Money and time

- Amounts are in the farm's currency (`currency_id` on the [Farm](resources/farm.md)); name it in the reply.
- `*_at` times (`ordered_at`, `due_at`, `transaction_at`, …) are farm-local clock time, `Y-m-d H:i:s`. JALA drops any offset sent, and books and reports use the day.
- `X_date` / `X_time` set the date or time part of `X_at`; sent alone on create, the other part is the current UTC date or time. Send the full `X_at`. A record's file names any `X_date` that fails.
- `total`, `paid` and `remaining` on an order are computed by JALA; `remaining` is `total − paid`.

## Shared shapes

- **Payment**: a [Transaction](resources/transaction.md) linked to its order.
  - `transaction_at`: when the money moved.
  - `debit`: money in; `credit`: money out; both positive. Or a signed `cash`: positive in, negative out. A purchase's `paid` counts only money out, a sale's only money in.
  - `pay_account_id`: the Cash & Bank account the money moves through; JALA sets `payment_method` from it (`Transfer` for bank and giro, else `Cash`).
  - `photo`: proof image. `remark`: note.
  - A record's file names any payments route that takes fewer of these fields.
- **Fee**: `name`; `type` `fee` or `tax`, a label only, since both add `amount` to the order total; `amount`.
- **Line tax**: `tax_type` `vat_11` is a label; `tax_amount` is the amount added to the order total.
- **Accounts**: [Transaction Account](resources/transaction-account.md) says which ID goes in `transaction_account_id` (what the money is for) and `pay_account_id` (where it moves), and which accounts JALA posts to itself, such as payable 20102 and receivable 10100.
- **Statements**: how JALA builds profit and loss, balance sheet, cash flow and ledger from account totals is in [Finance Movement](resources/finance-movement.md#statements).
