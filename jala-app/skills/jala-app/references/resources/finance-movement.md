---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Finance Movement

The farm's ledger: one signed row per account per business event, written by JALA. Read it for account balances and cash flow.

- **Routes:** `/api/farms/{farm}/finance_movements[/{id}]`; top-level `/api/finance_movements[/{id}]` lists and shows across the requester's farms.
- **Sources:** [Transaction](transaction.md) payments, [Transaction Account Transfer](transaction-account-transfer.md), [Stock Adjustment](stock-adjustment.md), the orders in a [Journal](journal.md), [Asset](asset.md) records and asset orders, [Finance Loan](finance-loan.md), and cycle records whose batch has a journal ([Feed](feed.md), [Treatment](treatment.md), [Water Outflow](water-outflow.md), [Harvest](harvest.md)), which carry production cost through raw material, finished goods and cost of sales.
- **Sign:** `cash` is positive when it adds to the farm (money into a cash or bank account, income, a payable paid off) and negative when it takes away; `debit` and `credit` are its positive and negative parts.
- **Writes** on the farm route (with `journal_id`) post a row by hand. JALA rewrites or deletes generated rows when their source changes, so record business events through their own resource. Requested creates and edits proceed without a second yes; state the finance effect in the reply.
- **Balance per account:** `GET /api/farms/{farm}/finance_movement_per_accounts` returns one row per `transaction_account_id` with summed `cash`, `debit`, `credit`; `/api/finance_movements_total_per_transaction_account` does the same across farms (add `farm_id__eq`). Closing balance: `finance_at__lte=<date> 23:59:59`; a period: `finance_at__between=<from> 00:00:00,<to> 23:59:59`. Add `with=transaction_account` for names.
- **Extra filters:** `by_transaction_account_or_parent=<id>`: that account and its sub-accounts; `to_total_per_transaction_account=1` / `to_total_per_parent_transaction_account=1`: sums per account or parent account; `for_overview=1`: only rows from sale, harvest sale, income, fry purchase and operational-cost orders, without 10100, 70099, 80999 and 20102.

## Fields

- `transaction_account_id`: account moved, a [Transaction Account](transaction-account.md); `transaction_account_category_id` and `parent_transaction_account_id` are read-only.
- `cash`: signed amount.
- `finance_at`: when it happened, copied from the source record; `finance_date` is its day.
- `journal_id`: [Journal](journal.md) of the source.
- `financeable_type`, `financeable_id`: source record, e.g. `App\Transaction`.
- `state`: `description` (per language), `remark` from the source, and `stock_movement_id` on stock rows.

## Statements

"Profit" means the profit-and-loss net profit below (booked income and costs). [Finance Report](finance-report.md) `profit` is cash: paid income minus paid expense; name it as cash profit when you give it.

JALA's reports (Laba Rugi, Neraca, Arus Kas) are built from per-account totals of finance movements: `GET /api/finance_movements?to_total_per_transaction_account=1&with=transaction_account.parent` with `farm_id__eq` for the farm over any period, or `journal_id__eq` for one book, and `finance_date__gte` / `__lte` for the period. A line sums `cash` of the accounts below; "flip" negates it. Account categories are in [Transaction Account](transaction-account.md); figures show negatives in parentheses.

- **Profit and loss:**
  - Sales: accounts 40000, 40201, 40202. Discount: 40100, 40200. Revenue = sales + discount.
  - Cost of goods sold: category 10, flip. Gross profit = revenue − COGS.
  - Operating expenses: category 5 except 60500–60504, 60507, 60508, 60599, flip. EBITDA = gross profit − opex.
  - Depreciation: those 605xx accounts, flip. Interest: 80000, flip.
  - Other income: categories 3 and 4 except the sales and discount accounts. Other expense: category 6 except 80000, 90000, 90001, flip.
  - Profit before tax = EBITDA − depreciation − interest + other income − other expense. Tax: 90000, 90001, flip. Net profit = before tax − tax.
- **Balance sheet** (totals up to the period end): cash & bank = category 1 except 10005; receivables 8; inventory 9; shrimp inventory 17; other current assets 11; fixed assets 12; depreciation 16; other assets 13. Liabilities: categories 7 and 14 (current), 15 (long-term), flip. Equity: category 2 and 10005, plus profit to date.
- **Cash flow** (the period): operating = net profit + movements in categories 16, 7, 14, 8, 9, 17, 11 (flip); investing = 12 and 13; funding = 15, 2 and 10005. Opening cash = category 1 (except 10005) before the period.
- **Ledger** for one account: `GET /api/finance_movements?by_transaction_account_or_parent=<id>&sort=finance_at,asc|updated_at,asc`; opening balance = the sum before the period, then a running sum of `cash`.
- **Cost per pond or block** is built from operations, not the ledger, so it won't equal the profit and loss: income = the cycles' [Harvest](harvest.md) `selling_price`; fry = the journal's average fry price (Σ `total` ÷ Σ `quantity` of [Fry Purchase Orders](fry-purchase-order.md)) × `total_seed`; feed and treatment = their [Stock Usage](stock-usage.md) value; operational costs shared by each cycle's line value.
