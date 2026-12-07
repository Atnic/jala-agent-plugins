---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Finance Report

The journal's bills: one row per order or stand-alone transaction, with its total, what is paid and what remains. JALA rebuilds the rows after every finance write, so every field is read-only; change a bill through its order or transaction.

- **Routes:** `/api/journals/{journal}/finances[/{id}]` and top-level `/api/finances[/{id}]` (narrow with `journal_id=`): list, show and delete. `id` is `<table>-<id>`, e.g. `purchase_orders-12`.
- A list adds `meta`: `total_finance`, `total_paid`, `total_remaining`, `undue_debt` / `due_debt` (unpaid expenses before / past `due_at`), `undue_credit` / `due_credit` (the same for income).
- `DELETE` on a row deletes the record behind it (`financeable_*`), with that record's stock and finance side effects. **Confirm**.
- **Extra filters:** `after` / `before`: `ordered_at` `>=` / `<=`; `journal_id`; `transaction_account_id=a,b` / `except_transaction_account_id=a,b`; `only_income=1` / `only_expense=1`; `without_loan=1`, `only_income_without_loan=1`; `by_pay_accounts=a,b`: rows paid through those accounts; `operational_for_farm=1`, `operational_for_blocks=a,b`, `operational_for_ponds=a,b`: operational costs charged to the whole farm, those blocks or those ponds' cycles. `recreate_finance` rebuilds every farm's rows; keep it out of queries.
- **Totals**, read-only (the filters above apply; `finances_total` and the per-account routes leave out [Finance Loan](finance-loan.md) rows):
  - `GET /api/finances_total`: a list holding one row (`data[0]`): `total`, `paid`, `remaining`, `income` / `expense` (paid so far), `income_total` / `expense_total` (billed), `profit` (paid income − paid expense, without 10005 Capital), `debt` / `credit` (unpaid payables / receivables), due and undue splits, counts.
  - `GET /api/finances_total_per_month[/{YYYY-MM}]`, `…_per_year[/{YYYY}]`: `total`, `income_total`, `expense_total`, `paid`, `remaining` per `ordered_year_month` or `ordered_year`.
  - `GET /api/finance_months`: per month, adding `income`, `expense` and `profit`.
  - `GET /api/finance_transaction_accounts[/{id}]`: rows split per order line (purchase item, sale item, cost line), each with its line account and signed `total`.
  - `GET /api/finances_total_per_transaction_account`: those lines summed per account: billed `income_total`, `expense_total` and discounts.
- `GET /api/journal_months?journal_id=<id>`: the journal's months from `started_at` to today (`date`, `name`).
- `GET /api/finance_reports?journal_id=<id>`: emails JALA support a finance-report request for that journal in the requester's name; it sends a message, so **confirm**.
- Cash balances per account are in [Finance Movement](finance-movement.md); cash in and out in [Transaction](transaction.md) totals.

## Fields

- `flow`: `income` or `expense`.
- `total`: signed bill total, positive income; `sub_total` before discount.
- `paid`: payments, same sign; a stand-alone transaction counts as paid. `remaining`: `0` when settled.
- `income_total` / `expense_total`, `income_discount` / `expense_discount`: `total` and `discount` split by sign.
- `ordered_at`: bill date from the source (order, operational or transaction date); the filters and monthly totals use it.
- `due_at`: payment due; `last_paid_at`: latest payment.
- `transaction_account_id`, `invoice_number`, `discount`, `photo`, `remark`, `journal_id`: from the source.
- `financeable_type`, `financeable_id`: source record.
