---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm Shrimp Price

Links a farm to a [Shrimp Price](shrimp-price.md) record so the farm's cycles use that price. A private shrimp price linked here also becomes visible to the farm's members.

- **Routes:** `/api/farm_shrimp_prices[/{id}]`. One link per farm and price.
- The list spans all farms: always filter by `farm_id`, and link prices only to the requester's farms.
- Creating, changing or deleting a link writes **clear series** for the farm's cycles that ran on the price's date.
- **Extra filters:** `farm_id`: the farm. `date_after` / `date_before`: the price's `date` `>=` / `<=`.

## Fields

- `farm_id`: the [Farm](farm.md).
- `shrimp_price_id`: the [Shrimp Price](shrimp-price.md); its `date` and size prices are what the farm uses.
