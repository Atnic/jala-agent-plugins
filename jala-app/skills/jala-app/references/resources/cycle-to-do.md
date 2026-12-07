---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle To-Do

The cycle's daily checklist: one row per cycle and farm-local date, recording which daily tasks have a record.

- **Routes:** `/api/cycle_to_dos[/{id}]`.
- JALA keeps these rows itself: saving a [Feed](feed.md), [Sampling](sampling.md), [Harvest](harvest.md), [Mortality](mortality.md), [Treatment](treatment.md), [Feeding Tray Control](feeding-tray-control.md), or a [Measurement](measurement.md) of parameter 1, 2, 6, 8 or 9 creates or updates the row for that date. Record the activity itself; read to-dos to see what a day is missing.
- `state` writes merge key by key, so a sent key replaces only that key.

## Fields

- `cycle_id`: the row's [Cycle](cycle.md).
- `logged_at`: the day, farm-local `Y-m-d`.
- `state`: object of the day's done tasks, each value a copy of the record that filled it:
  - `feed_1`…`feed_5`: feeding by farm-local time: before 08:30, 08:30–11:29, 11:30–16:59, 17:00–20:29, from 20:30.
  - `sampling`, `mortality`, `treatment`, `feeding_tray_control`.
  - `harvest_total` (harvest status `full` or `failed`), `harvest_partial` (other harvests).
  - `water_quality_morning`, `water_quality_evening`: a measurement before or after 12:00 farm-local.
- `farm_id`, `pond_id`: set by JALA; leave as is.
