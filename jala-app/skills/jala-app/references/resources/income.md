---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Income

A view of the farm's [Transaction](transaction.md) rows with `cash` ≥ 0: every money-in row, order payments included ([Sale Order](sale-order.md), [Harvest Sale Order](harvest-sale-order.md), [Income Order](income-order.md)).

- **Routes:** `GET|POST /api/incomes`, `GET|PUT|PATCH /api/incomes/{id}`; delete through [Transaction](transaction.md). Read-only per journal: `/api/journals/{journal}/incomes[/{id}]`.
- A create adds one Transaction on the journal's farm, moving `cash` into `pay_account_id`. Record money out as an [Expense](expense.md); a row saved with negative `cash` leaves this view.
- To change an order payment, use the order's payment route; editing it here changes that order's `paid` too.
- **Extra filters:** `after` / `before`: `transaction_at` `>=` / `<=`; `journal_id`; `transaction_account_id=a,b` / `except_transaction_account_id=a,b`; `transaction_type=debit|credit`: `cash` `>` / `<` 0. For one buyer use `sale_order[customer_id__eq]=<id>`; the `customer_id` key fails with a server error.

## Fields

- `journal_id`: the [Journal](journal.md); the row's farm follows it.
- `transaction_account_id`: income [account](transaction-account.md) the amount is booked to.
- `pay_account_id`, `debit` or `cash`, `transaction_at`, `photo`, `remark`: as in a payment.
- `transactionable_type`, `transactionable_id`: the order this money pays, e.g. `App\SaleOrder`; empty for a stand-alone income.
- `category`: the account's product or operational category, else `other`; read-only.
