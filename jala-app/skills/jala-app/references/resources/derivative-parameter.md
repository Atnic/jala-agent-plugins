---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Derivative Parameter

A parameter whose readings are a time-of-day slice of a base parameter's [Measurements](measurement.md). JALA stores no rows for it; it selects them on read. Read-only.

- **Routes:** `GET /api/derivative_parameters[/{id}]`. `/api/parameters` lists only base parameters.
- JALA's slices, by the `measured_time` part of `measured_at` (farm-local when readings carry the farm's offset), for base codes `ph`, `salinity`, `temperature`, `do`, `orp`:
  - `<base>_morning`: 03:00 to before 09:00.
  - `<base>_afternoon`: 15:00 to before 21:00.
  - `<base>_am`: 00:00 to before 12:00.
  - `<base>_pm`: 12:00 to midnight.
- Read derivative values by filtering [Measurement](measurement.md) with `with_derivative=1` plus `code=` or `parameter_id=`, or through [Measurement Date](measurement-date.md). A derivative row's `id` is the source reading's id plus 100000000 × the derivative's id; write to the source reading.

## Fields

- `id`, `code`, `name`: the derivative, e.g. `do_morning`.
- `query.wheres`: the slice: the base `parameter_id` and the `measured_time` bounds.
- `unit`: same as the base parameter.
- `lowest_limit`, `low_limit`, `high_limit`, `highest_limit`: default limits for this slice.
- `parameter_category_id`: [Reference Data](reference-data.md) parameter category.
