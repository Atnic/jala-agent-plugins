---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle FR Table

One cycle's own copy of the feeding-rate (FR) table, which its `custom_fr` forecast reads.

- **Routes:** `/api/cycle_fr_tables[/{id}]`, across the requester's cycles. Filter one cycle with `cycle_id__eq=`. The route is meant to be read-only, but create, update and delete are open too.
- **Source:** the cycle copies its pond's [Farm Block](farm-block.md) FR table when the block has one, else the [Farm FR Table](farm-fr-table.md). JALA copies when a cycle with `survival_rate_prediction_method` `custom_fr` is saved, and when a source table's `data` changes: a block table reaches its block's cycles; the farm table reaches only cycles in ponds without a block, so a pond whose block has no table picks up farm-table changes on its cycle's next save.
- A copy lands on cycles that are open, or finished without a full 60-day table. Source-table writes **clear series** for `custom_fr` cycles; a direct write here clears nothing and the next copy replaces it, so change FR values on the source table.
- A cycle has one FR table.

## Fields

- `cycle_id`: the [Cycle](cycle.md).
- `farm_id`: the cycle's [Farm](farm.md); set by JALA.
- `data[]`: FR rows copied from the source table: `{age, mbw, fr}` from a block table, `{doc, abw, fr}` from the farm table: day of culture, average body weight in g, feeding rate.
- `query_data`: fitted FR and weight estimators the forecast uses; set by JALA from `data`; leave as is.
