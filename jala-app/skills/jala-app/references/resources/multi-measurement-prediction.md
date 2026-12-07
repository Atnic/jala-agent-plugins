---
audited: 2026-11-24
jala-web: 1acd44a45
---

# MultiMeasurementPrediction

The prediction data layer: [Measurement Prediction](measurement-prediction.md) rows pivoted to one row per pond and day. Read-only.

- **Routes:** `GET /api/multi_measurement_predictions[/{id}]`, filtered by `cycle_id`.
- **Keys:** one column per predicted parameter code (`ammonia`, `nitrit`, `nitrat`, `alkalinity`, `hardness`, `calcium`, `magnesium`, `carbonat`, `bicarbonat`, `tom`), each with a `<code>_anomaly` flag.
- **Source, units and rebuild:** as in [Measurement Prediction](measurement-prediction.md). This route reads what is stored; read the cycle's measurement predictions first when the series may be cleared.

## Fields

- `logged_at`, `logged_date_tz`: predicted day, as in [Measurement Prediction](measurement-prediction.md).
- `age`: shrimp age in days on that date.
