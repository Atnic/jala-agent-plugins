---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Water Inflow

- **Routes:** `GET|POST /api/cycles/{cycle}/water_inflows`. JALA supports list and create.

## Fields

- `cycle_id`: cycle receiving the water; include it on create even though the route names the cycle.
- `start_inflow_at`: inflow start, `YYYY-MM-DD HH:MM:SS` in the farm's local time.
- `end_inflow_at`: inflow end, same format.
- `volume`: water volume added; JALA has no unit, so record the requester's number and state their unit in the reply.
- `level_change`: pond water-level change; unit handled as for `volume`.
- `water_source`: where the water came from, free text.
- `pond_activity_id`: pond activity this inflow is filed under; list them at `GET /api/cycles/{cycle}/pond_activities`.
