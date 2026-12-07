---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Expense

A view of the farm's [Transaction](transaction.md) rows with `cash` < 0: every money-out row, order payments included ([Purchase Order](purchase-order.md), [Fry Purchase Order](fry-purchase-order.md), [Operational Cost](operational-cost.md) …).

- **Routes:** `GET|POST /api/expenses`, `GET|PUT|PATCH /api/expenses/{id}`; delete through [Transaction](transaction.md). Read-only per journal: `/api/journals/{journal}/expenses[/{id}]`.
- A create adds one Transaction: without `transactionable_*` it books to `transaction_account_id` and out of `pay_account_id`; with them it pays that record off payable 20102. To pay an order, use the order's payment route, which ties the payment to that order.
- Send `journal_id` on create only; a `PUT` with `journal_id` moves the expense to that journal.
- A row saved with positive `cash` leaves this view and appears under [Income](income.md).
- **Extra filters:** `after` / `before`: `transaction_at` `>=` / `<=`; `transaction_account_id=a,b` (also `category=a,b`) / `except_transaction_account_id=a,b`; `except_category=a,b`: drops rows whose account category (`capital`, `infrastructure`, `cultivation`, `operational`, `other`) is listed.

## Fields

- `journal_id`: the [Journal](journal.md).
- `transaction_account_id`: expense account, from an [Operational Type](operational-type.md).
- `credit` or `cash`, `pay_account_id`, `transaction_at`, `photo`, `remark`: as in a payment.
- `transactionable_type`, `transactionable_id`: the record this pays, e.g. `App\PurchaseOrder`; empty for stand-alone spending.
- `category`: the account's category; read-only.
