---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Income Order

An amount owed to the farm, booked to an income account, with the payments received against it.

- **Routes:** `/api/income_orders[/{id}]` only; filter by journal with `journal_id__eq`. `journal_id` is set on create and stays fixed.
- Finance movements: `total` as receivable and on `transaction_account_id`, on the `ordered_at` day. Delete removes the order, its payments and their movements.
- `paid` sums payments' `cash`, so a negative payment lowers it.
- JALA saves `transactions[]` items without checking them: send `transaction_at`, `debit` and `pay_account_id` on each new one.
- Send `due_at`; `due_date` fails with a server error here.

## Fields

- `journal_id`: the [Journal](journal.md) the income belongs to.
- `invoice_number`: reference, unique within the journal; JALA fills `IO…` when empty.
- `transaction_account_id`: income [account](transaction-account.md) the amount is booked to.
- `vendor_id`: the [Contact](contact.md) paying.
- `total`: amount owed.
- `ordered_at`: when the income arose. `due_at`: payment due.
- `photo`: proof image. `remark`: note.
- `transactions[]`: payments received; JALA sets each one's `journal_id` and `transaction_account_id` from the order.
