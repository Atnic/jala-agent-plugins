---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Measurement Prediction

The prediction data layer: forecast daily water-chemistry readings for a cycle. Read-only.

- **Routes:** `GET /api/cycles/{cycle}/measurement_predictions[/{id}]`, or top-level `GET /api/measurement_predictions[/{id}]` filtered by `cycle_id`, `pond_id`, `parameter_id` or `code`. `predicted_dates=Y-m-d[,Y-m-d]` limits to a date or range.
- The cycle route's `POST`/`PUT` fail with a server error; treat the resource as read-only.
- **Computed from:** the cycle's feeds plus morning and evening temperature, DO, salinity and pH [Measurements](measurement.md) over the 4 days up to each date, sent to JALA's water-chemistry model. A date with more than one gap per input in that window gets no row.
- **Rebuild:** any [Feed](feed.md) or [Measurement](measurement.md) write deletes the cycle's rows; the next read on the cycle route rebuilds them. The top-level route reads what is stored. `POST /api/farms/{farm}/regenerate_measurement_predictions` rebuilds every cycle on the farm.

## Fields

- `parameter_id`, `code`: predicted parameter, from [Reference Data](reference-data.md): `ammonia`, `nitrit`, `nitrat`, `alkalinity`, `hardness`, `calcium`, `magnesium`, `carbonat`, `bicarbonat`, `tom`.
- `value`: predicted reading in that parameter's unit (ppm for all of these).
- `logged_at`: end of the predicted day, UTC; `logged_date_tz` is that day in the farm's timezone.
- `age`: shrimp age in days on that date.
- `anomaly`: `1` when `value` is outside the parameter's low/high limit for the farm.
- `low_limit`, `high_limit`: the limits used for `anomaly`.
