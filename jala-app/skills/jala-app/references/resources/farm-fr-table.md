---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm FR Table

The farm-wide feeding-rate (FR) table: feeding rate by shrimp age and weight, used by ponds whose [Farm Block](farm-block.md) has no FR table, or that have no block.

- **Routes:** `/api/farms/{farm}/farm_fr_tables[/{id}]`. Top-level `/api/farm_fr_tables[/{id}]` does the same across the requester's farms, with `farm_id` in the body.
- A farm has one FR table. Change it with `PUT …/farm_fr_tables/{id}`; a second create adds another table.
- A write with new `data` reaches cycles in ponds without a block and can **clear series**; [Cycle FR Table](cycle-fr-table.md) says which table each cycle copies and when.
- Delete leaves the cycles' copies in place.

## Fields

- `farm_id`: the [Farm](farm.md); top-level route only.
- `data[]`: rows of `{doc, abw, fr}`: day of culture, average body weight in g, and feeding rate at that age. The block table names the same columns `age` and `mbw`.
- `query_data`: set by JALA from `data`; leave as is.
