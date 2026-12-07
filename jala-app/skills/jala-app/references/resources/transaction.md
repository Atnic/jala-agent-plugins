---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Transaction

One money movement through a Cash & Bank account: an order payment, a loan repayment, or a stand-alone income or expense. [Income](income.md) and [Expense](expense.md) are its money-in and money-out views.

- **Routes:** `/api/journals/{journal}/transactions[/{id}]`; top-level `/api/transactions[/{id}]`, where a create takes `journal_id` or `farm_id` (with a journal, the farm follows it).
- `DELETE /api/transactions/{transaction}/transactionable`: deletes the record this transaction pays, e.g. the whole sale order; for a stand-alone transaction, the transaction. **Confirm**.
- Finance movements: `cash` on `pay_account_id`, and the opposite amount on 10100 Account Receivable (money in) or 20102 Debt (money out), or on the loan account for a [Finance Loan](finance-loan.md) repayment. A stand-alone transaction also posts to 10100 / 20102; its `transaction_account_id` shows only in [Finance Report](finance-report.md) rows and the totals below. A `cash` of 0 posts nothing.
- **Extra filters:** `after` / `before`: `transaction_at` `>=` / `<=`; `journal_id`; `transaction_type=debit|credit`; `transaction_account_id=a,b` (also `category=a,b`) / `except_transaction_account_id=a,b`; `except_category=a,b`: operational-type categories to skip. For one buyer use `sale_order[customer_id__eq]=<id>`; the `customer_id` key fails with a server error.
- **Totals**, read-only, summing `cash`, `debit`, `credit` over the matched rows (the filters above apply):
  - `GET /api/transactions_total`: a list holding one row (`data[0]`), with `debit_count` and `credit_count`.
  - `GET /api/transactions_total_per_transaction_account[/{account id}]`: per `transaction_account_id`.
  - `GET /api/transactions_total_per_month[/{YYYY-MM}]`: per `transaction_year_month`.
  - `GET /api/transactions_total_per_year[/{YYYY}]`: per `transaction_year`.

## Fields

- `cash`, `debit`, `credit`, `pay_account_id`, `transaction_at`, `photo`, `remark`: as in a payment. With both `debit` and `credit`, `debit` wins; a `0` in either is ignored.
- `transaction_account_id`: income or expense account the entry is for; optional on payments.
- `transactionable_type`, `transactionable_id`: the record this pays, e.g. `App\SaleOrder`; usually set through that order's payment list.
