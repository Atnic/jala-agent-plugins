---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Journal

A farm's book for one batch, holding its orders, costs and transactions.

- **Routes:** `/api/farms/{farm}/journals[/{id}]`, also top-level `/api/journals[/{id}]`. A journal is one [Batch](batch.md)'s book: `batch_date` matches its cycles' batch date on that farm.
- **Under a journal** (`/api/journals/{journal}/…`), each with its own file: [Sale Order](sale-order.md) `sale_orders`, [Purchase Order](purchase-order.md) `purchase_orders`, [Fry Purchase Order](fry-purchase-order.md) `fry_purchase_orders`, [Operational Cost](operational-cost.md) `operational_costs`, [Transaction](transaction.md) `transactions`; read-only [Income](income.md) `incomes` and [Expense](expense.md) `expenses`; [Finance Report](finance-report.md) `finances` (list, show, delete). [Harvest Sale Order](harvest-sale-order.md) and [Income Order](income-order.md) take a `journal_id` on their top-level routes instead.
- `POST /api/finances/{journal}/import` (multipart `file`: JALA's finance `.xlsx` template): queues an import and returns its job. The first sheet must be the template's guide sheet; then one sheet per account, data from row 6, at most 500 rows in all. It adds (never replaces) purchase orders, fry purchase orders, operational costs with per-cycle cost lines, harvest sale orders with their [Harvest](harvest.md) rows, sale orders (items draw from the farm's stock of that product), income orders and transactions, each with fees and payments. All or nothing: one bad row rolls back the whole file. When the requester asks to import it, proceed without a second yes. Afterwards it recalculates the touched [stocks](stock.md) and regenerates finance movements; harvest rows **clear series**.
- `GET /api/finances/{journal}/get_last_import`: the journal's latest import job: `progress` (0–100), `finished_at`, and on failure `exception.data[]` with `message`, `worksheet`, `row`. 404 when the journal has no import.
- [Farm Business](../farm-business.md) holds the rules every record under a journal shares.

## Fields

- `farm_id`: the farm; required on the top-level `POST /api/journals`.
- `name`: journal name.
- `batch_date`: the batch's start date, farm-local `Y-m-d`; one journal per farm and date.
- `started_at`, `finished_at`: the book's period, farm-local `Y-m-d H:i:s`. Send these; `started_date` / `finished_date` pass validation but have no column, so they fail with a server error.
