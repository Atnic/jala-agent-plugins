---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Finance Lender

A party that lends a farm money: a bank, a cooperative or a person. Each [Finance Loan](finance-loan.md) names one.

- **Routes:** `/api/finance_lenders[/{id}]`, across the requester's farms; narrow with `farm_id__eq`. A loan create can also make one inline as `finance_lender`.
- A lender belongs to one farm and is listed only to that farm's members.
- Deleting a lender that still has loans fails with a server error; delete or move its loans first. Delete is **confirm**.

## Fields

- `farm_id`: farm that borrows from this lender.
- `name`: display name; finance movements read "Loan from Lender <name>".
