---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Operational Type

A finance category (income, expense, or cash/bank account) used to book a farm's money. Each type has its own transaction account.

- **Routes:** `/api/farms/{farm}/operational_types[/{id}]` (use this one); also `/api/operational_types[/{id}]` with `farm_id` in the body.
- Types with `id` below 1000 are JALA defaults shared by every farm; they can't be deleted. Hide one on a farm with `hidden: true`.
- Send `farm_id` in the body on create and on any update with `name`: an update with `name` but no `farm_id` errors. JALA uses it only to check the name is unique on that farm.
- `flow` is fixed after creation.
- Delete is **confirm**, and works only for a type with no transactions. `POST …/operational_types/{id}/allow_delete` checks first and changes nothing: `allow_delete: true|false`, or 403 when the type is a default or has transactions.
- `DELETE …/operational_types/{id}/transfer_and_delete` moves all the type's transactions, costs and opening balance to `transaction_account_id`, then deletes the type: **confirm**. It requires the requester's JALA password (`password_old`); ask the requester to do it in the JALA app.
- **Extra filters:** `by_farm`: a farm's types plus defaults. `category`: one category; `other` matches types without one.

## Fields

- `name`: display name; `name_translated` is its label in the caller's language; read-only.
- `flow`: `income`, `expense`, or `cash_bank` (a cash or bank account). Defaults to `income`.
- `category`: `capital`, `infrastructure`, `cultivation`, `operational`, or `other`.
- `parent_transaction_account_id`: parent account to nest this type's account under.
- `hidden`: `true` hides the type on this farm.
- `latest_account_initial_balance[]`: opening balance: `cash` and `balanced_date` (or `balanced_at`).
- `transaction_account_id`, `slug`, `is_default`: set by JALA; leave as is.
