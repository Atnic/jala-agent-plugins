---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Transaction Account

The chart of accounts every money record is booked to.

- **Routes:** `/api/transaction_accounts[/{id}]`; per farm `/api/farms/{farm}/transaction_accounts[/{id}]` lists JALA's shared accounts plus the farm's own. Create a farm account on the top-level route with `farm_transaction_accounts: [{farm_id}]`; the farm route serves list, show and delete, and its `POST` and `PUT` fail with a server error.
- **Shared vs farm:** IDs below 100000 are JALA's default chart, shared by every farm (`is_default: true`); keep them as they are, since an edit changes every farm's books. A farm's own accounts start at 100000.
- Delete returns 403 while any record uses the account. **Confirm**.
- **Extra filters:** `by_farm=<farm id>`: shared accounts plus that farm's; `cash_bank_account=1`: the accounts money moves through (Cash & Bank, without 10004 and 10005).
- **Which ID to send:**
  - `pay_account_id`: a Cash & Bank account: 10001 Cash, 10002 Bank Account, 10003 Giro, or a farm sub-account under them.
  - `transaction_account_id`: what the money is for: Income (category 3) or Other Income (4) for money in; Expenses (5), Other Expense (6) or Cost of Sales (10) for money out. 10005 Capital is owner capital; JALA leaves it out of profit.
  - Product categories and operational types carry their own account: `GET /api/transaction_categories` lists both with `transaction_account_id` (see [Category](category.md)).
- **Accounts JALA posts to itself:** 10100 Account Receivable, 20102 Debt (payable), 70099 Other Income, 80999 Other Miscellaneous Expense, 40100 Sales Discount, 40202 harvest revenue, 10202 Fry, 10210 Raw Material, 10211 Semi Finished Goods, 10212 Finished Goods, 50000 Cost of Sales, 50500 Cost of Production, 20800 / 20900 short / long-term loans, 30100 Retained Earnings, 10005 Capital.

## Fields

- `name`: account name; `name_translated` in the requester's language, read-only.
- `transaction_account_category_id`: account type, from `GET /api/transaction_account_categories`: 1 Cash & Bank, 2 Equity, 3 Income, 4 Other Income, 5 Expenses, 6 Other Expense, 7 Accounts Payable, 8 Accounts Receivable, 9 Inventory, 10 Cost of Sales, 11 Other Current Assets, 12 Fixed Assets, 13 Other Assets, 14 Other Current Liabilities, 15 Long Term Liabilities, 16 Depreciation & Amortization, 17 Biological Assets.
- `parent_id`: parent account, making this a sub-account (e.g. one bank under 10002).
- `account_number`: set by JALA from the category's number range; `full_account_number` adds the parent's number.
- Farm link (`farm_transaction_accounts[]` on the account): `farm_id`.
- Opening balance (`/api/farms/{farm}/account_opening_balances`): an account's starting balance, visible to the farm's Owner and Admin. List and create work; show, update and delete fail with a server error. A saved balance adds no finance movement, so tell the requester it won't show in [Finance Movement](finance-movement.md) balances.
  - `farm_id`: the farm, in the body as well.
  - `transaction_account_id`: account the balance is for, usually Cash & Bank.
  - `cash`: balance held, positive.
  - `balanced_at`: as-of time.
  - `is_initial_balance`: `true` for the account's first balance.
  - `journal_id`: [Journal](journal.md); optional.
