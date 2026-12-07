---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Transaction Account Transfer

Money moved between two of the farm's Cash & Bank accounts, e.g. cash deposited into the bank.

- **Routes:** `/api/transaction_account_transfers[/{id}]`, across the requester's farms; narrow with `journal_id__eq` or `journal[farm_id__eq]`.
- Finance movements: `amount` out of the source, `amount` into the destination; with a fee, the fee out of the charged account and the same fee to 80999. Delete removes the movements and the fee.
- The source account's balance must cover `amount`, plus the fee when the source pays it.
- `PUT` takes the whole transfer: resend `journal_id`, both accounts, the date and `amount`, and the fee's `id` to keep one fee.
- To change a transfer that has a fee, or to move one to another date, delete it and create it again: an update posts the full `amount` out of the fee account and keeps the movements on the old date.

## Fields

- `journal_id`: [Journal](journal.md); its farm owns the accounts.
- `from_transaction_account_id`: account the money leaves, a Cash & Bank [Transaction Account](transaction-account.md).
- `to_transaction_account_id`: account it lands in, same kind.
- `amount`: money moved, positive.
- `transferred_at`: transfer time.
- `invoice_number`: reference; JALA fills `TAT…` when empty.
- `photo`: proof image. `remark`: note.
- Fee (`transaction_account_transfer_fee`, one object; `_action: delete` removes it):
  - `charged_transaction_account_id`: account that pays the fee, the source or the destination.
  - `amount`: fee.
