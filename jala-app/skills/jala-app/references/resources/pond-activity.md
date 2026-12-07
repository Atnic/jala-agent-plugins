---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Pond Activity

A named piece of pond work on a cycle (e.g. a water change) that files the water inflows, water outflows, treatments and measurements done for it.

- **Routes:** `/api/cycles/{cycle}/pond_activities[/{id}]` for writes; `GET /api/pond_activities[/{id}]` lists across farms. `GET /api/ponds/{pond}/pond_activities` lists a pond's; its other verbs fail with a server error.
- **Extra filters:** `inflow_after` / `inflow_before`, `outflow_after` / `outflow_before`: has a filed inflow or outflow on or after / before a date.
- Delete is **confirm**: it deletes every filed inflow, outflow, treatment and measurement, each with its own side effects.
- Nested arrays `water_inflows[]`, `water_outflows[]`, `treatments[]`, `measurements[]` create records with the fields of [Water Inflow](water-inflow.md), [Water Outflow](water-outflow.md), [Treatment](treatment.md), [Measurement](measurement.md), less `pond_activity_id` and `sync_stock_usage` (JALA ignores them here); new `treatments[]` and `measurements[]` items also need `pond_id`, the cycle's pond. Items without `id` add new records. An item's `id` matches any record by ID, not only this activity's (inflows and outflows on any farm; treatments and measurements on any farm the user reaches), then updates it and refiles it here, or deletes it with `_action: delete`; change existing records through their own routes.

## Fields

- `name`: activity name.
- `remark`: free-text note.
- `cycle_id`: the [Cycle](cycle.md) it belongs to; on the cycle route, JALA uses the route's cycle.
- `pond_id`: set by JALA from the cycle; leave as is.
