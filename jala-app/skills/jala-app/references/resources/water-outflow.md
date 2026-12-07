---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Water Outflow

- **Routes:** `GET|POST /api/cycles/{cycle}/water_outflows`, listed from the source cycle. Item routes resolve through the destination cycle; use that cycle to find the item, and ask only if the destination or item is ambiguous.
- **Units and time:** as in [Water Inflow](water-inflow.md).
- Outflow writes rebuild finance on the source cycle's batch, and the water's cost moves into the destination cycle's harvest cost ([HPP](../domain.md#hpp)) and its [Harvest Sale Orders](harvest-sale-order.md). A create or a change to `cycle_id`, `target_cycle_id`, `start_outflow_at` or `level_change` rebuilds the destination's finance too, the old destination's as well when it moves; proceed when requested and state the effect. Delete is **confirm**. `level_change` also splits the treatment pond's cost between outflows of the same activity, so it shifts its siblings' cost.

## Fields

- `cycle_id`: source cycle the water leaves; include it on create.
- `target_cycle_id`: destination cycle, resolved under the same farm.
- `start_outflow_at`, `end_outflow_at`: outflow start and end.
- `volume`: water volume moved.
- `level_change`: source pond water-level change.
- `pond_activity_id`: pond activity this outflow is filed under.
