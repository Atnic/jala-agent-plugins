---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Harvest

- **Routes:** `/api/cycles/{cycle}/harvests[/{id}]`.
- **Extra filters:** `harvested_at`: on that date.
- Create and edit when requested; they create or regenerate finance movements, which should be stated in the reply. Delete removes them; **confirm**.
- Harvest writes **clear series**.
- `POST /api/harvests/costs?keys=<id>,<id>` is read-only: returns those harvests, each with `cost`, the production cost (biological-asset value) JALA assigns to it, in farm currency. `cost` is non-zero only for harvests in a sale order whose cycle's batch has a [Journal](journal.md); without `keys` it returns `[]`.

## Fields

- `weight`: shrimp harvested, kg.
- `size`: harvest count, tails/kg.
- `harvested_at`: harvest date, `Y-m-d`.
- `selling_price`: sale price, farm currency; JALA is ambiguous between per kg and total, so ask which the requester means.
- `status`: `Full` (whole pond), `Partial`, or `Failed` (crop failure); JALA treats `Full` and `Failed` as the cycle's final harvest.
- `buyer`: buyer's name.
- `harvest_sale_order_id`: sale order this harvest belongs to; set it only inside a sale-order workflow.
- `remark`: free-text note.
