---
audited: 2026-11-24
jala-web: 1acd44a45
---

# MultiMeasurement

Several parameter readings for a pond at one time.

- **Routes:** `/api/ponds/{pond}/multi_measurements[/{id}]`, or the same under `/api/cycles/{cycle}/`.
- **Keys:** parameter codes (`temperature`, `do`, `salinity`, `ph`, `ammonia`, `nitrit`, …).
- **Units, time, filters and replacement:** as in [Measurement](measurement.md), except that a new reading built from `measured_date` / `measured_time` gets the farm's offset on every route.

## Fields

- `measured_at`: reading time, as in [Measurement](measurement.md).
- `measured_date`: reading date, as in [Measurement](measurement.md).
- `measured_time`: reading time of day, as in [Measurement](measurement.md).
