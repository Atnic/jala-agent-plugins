---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm Block

A named group of ponds inside a farm, with its own feeding-rate (FR) table and user access.

- **Routes:** `/api/farms/{farm}/farm_blocks[/{id}]`. FR table: `/api/farm_blocks/{farm_block}/farm_block_fr_tables[/{id}]`. Users: `GET /api/farm_blocks/{farm_block}/farm_block_users[/{id}]`, read-only. Per-block series: `GET /api/farm_blocks/{farm_block}/cycle_{actuals,predictions,targets}_per_batch_block`.
- Ponds join a block through `farm_block_id` on [Farm](farm.md)'s `ponds[]`.
- Delete is **confirm**: the block's ponds lose their block, and its FR table goes with it.
- A block has one FR table. Change it with `PUT …/farm_block_fr_tables/{id}`; a `farm_block_fr_table` object on the block's own route without `id` adds a second table.
- An FR table write with new `data` reaches the block's cycles and can **clear series**; [Cycle FR Table](cycle-fr-table.md) says which cycles and when.

## Fields

- `name`: block display name.
- `state`: set by JALA; leave as is.
- FR table (`/api/farm_blocks/{farm_block}/farm_block_fr_tables`):
  - `data[]`: rows of `{age, mbw, fr}`: shrimp age in days, mean body weight in g, and feeding rate at that age.
  - `query_data`: set by JALA from `data`; leave as is.
- Block user (`/api/farm_blocks/{farm_block}/farm_block_users`, read-only): `user_id`, `role_id` (from the user's farm role). A farm member is listed when they are farm admin, have access to all ponds, or have access to a pond in this block.
