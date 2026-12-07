---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Measurement Date

Daily rollup of [Measurement](measurement.md) readings: min, max and average per day. Read-only.

- **Routes:** `GET /api/ponds/{pond}/measurement_dates[/{id}]` and `/api/cycles/{cycle}/measurement_dates[/{id}]` group by pond and day; `measurement_date_per_parameters` on the same parents group by pond, cycle, parameter and day.
- `measurement_dates` groups across parameters: filter by `code=<parameter code>` or `parameter_id=` so one parameter's values are averaged. A parameter filter also includes [Derivative Parameter](derivative-parameter.md) codes such as `do_morning`.
- `GET /api/ponds/{pond}/measurement_date_per_parameters/{id}` fails with a server error; its list and the cycle routes work.
- **Forecast:** `GET /api/ponds/{pond}/measurement_dates/predictions?code=<parameter code>` returns forecast days after the latest measured day, from JALA's time-series service. It needs readings on at least 7 of the last 10 days up to the latest measured day; otherwise `data` is empty. Forecast rows have `min_value = max_value = avg_value`, no `id`, and the first forecast day repeats the latest measured day's `age` (later days add 1 each).
- Default order: `measured_date` newest first.

## Fields

- `measured_date`: the date part of the readings' `measured_at`, `Y-m-d`; the farm-local day when readings carry the farm's offset.
- `min_value`, `max_value`, `avg_value`: that day's lowest, highest and mean reading, in the parameter's unit.
- `age`: shrimp age in days on that day.
- `parameter_id`: per-parameter routes only; from [Reference Data](reference-data.md).
- `pond_id`, `cycle_id`, `farm_id`, `timezone`: context of the rollup.
