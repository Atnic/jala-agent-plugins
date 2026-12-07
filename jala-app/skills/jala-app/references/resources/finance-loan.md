---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Finance Loan

Money a farm borrows from a [Finance Lender](finance-lender.md).

- **Routes:** `/api/finance_loans[/{id}]`, across the requester's farms; narrow with `journal_id`.
- Finance movements, on the `loaned_at` day: `+total` on `received_account_id` and `−total` on the loan account: 20800 Short Term Loans for a term up to 12 months, else 20900 Long Term Loans.
- **Repayments** are [Transactions](transaction.md): `POST /api/transactions` with `journal_id`, `transactionable_type: App\FinanceLoan`, `transactionable_id: <loan id>`, `credit` (or negative `cash`), `pay_account_id` and `transaction_at`. Each moves the amount off the loan account and out of the pay account. `paid` sums the repayments' `credit`.
- **Interest:** a loan has no interest field; JALA's profit-and-loss reads interest expense from account 80000, so book interest as its own expense [Transaction](transaction.md) on 80000.
- Delete leaves the repayments; delete them first through [Transaction](transaction.md).
- A 12-month loan posts to 20800, while [Finance Report](finance-report.md) rows label it long-term 20900. Report the term from `term_value` / `term_unit` and the account from the loan's finance movements.

## Fields

- `journal_id`: [Journal](journal.md); it sets the farm.
- `finance_lender_id`: the [Finance Lender](finance-lender.md). Or `finance_lender`: `{farm_id, name}` creates a lender with the loan; with an `id` it edits that lender and links it.
- `received_account_id`: Cash & Bank [account](transaction-account.md) the money lands in.
- `total`: principal, positive.
- `loaned_at`: when the money arrived.
- `term_value`, `term_unit`: term, e.g. `12` and `month`, or `2` and `year`; sent together.
- `invoice_number`: reference; JALA fills `FL…` when empty.
- `photo`: agreement or receipt image. `remark`: note.
- `term_type` (`short` or `long`): set by JALA.
