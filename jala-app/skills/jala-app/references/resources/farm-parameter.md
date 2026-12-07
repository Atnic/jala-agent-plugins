---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm Parameter

A farm's own limits for one water-quality parameter, replacing the parameter's default limits on that farm.

- **Routes:** `/api/farm_parameters[/{id}]`.
- One row per farm and parameter: creating one replaces the farm's existing row for that parameter.
- A [Measurement](measurement.md) counts as an anomaly when its value is below `low_limit` or above `high_limit`.

## Fields

- `farm_id`: the [Farm](farm.md).
- `parameter_id`: parameter, ID from [Reference Data](reference-data.md).
- `low_limit`, `high_limit`: normal range, in the parameter's `unit`.
- `lowest_limit`, `highest_limit`: outer bounds around the normal range, same unit.
