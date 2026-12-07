---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Measurement

One parameter reading for a pond.

- **Routes:** `/api/ponds/{pond}/measurements[/{id}]`, or the same under `/api/cycles/{cycle}/`. Batch routes are read-only. `PUT /api/farms/{farm}/ai-input-excel` only for an explicit bulk import.
- **Per-parameter views:** `GET /api/ponds/{pond}/temperature_measurements`, `dissolve_oxygen_measurements`, `salinity_measurements`, `ph_measurements` list the pond's readings of parameter code `temperature`, `do`, `salinity` or `ph`, unpaged. Use only their list route: their `{id}` and write routes fail with a server error. Write through `measurements`.
- Daily min/max/avg rollups live in [Measurement Date](measurement-date.md).
- **Extra filters:** `latest_by_cycle_parameter=1`: only each parameter's latest reading. For a day range use `measured_date__between=2026-11-01,2026-11-30`. `after` / `before` compare as text against `measured_at`: send farm-local `2026-11-23T06:00:00` (with the `T`, no offset); a bare date in `before` leaves that whole day out.
- **Time:** JALA stores `measured_at` as the text sent, offset included, and reads every date and time from that text. Send a full `measured_at` in the farm's offset (the [Farm](farm.md) `timezone`). With a UTC value, a reading taken before 07:00 on a `+07:00` farm lands on the previous day, and sorting and filters still compare it as text.
- A reading with the same pond, parameter and `measured_at` text replaces the existing one; the same instant with another offset adds a second reading. JALA assigns the cycle from pond and time.

## Fields

- `parameter_id`: parameter measured, ID from [Reference Data](reference-data.md).
- `value`: reading in that parameter's `Parameter.unit`, sent as-is.
- `measured_at`: reading time with the farm's offset, `2026-11-23T06:00:00+07:00`.
- `measured_date`: the date part of `measured_at`, `Y-m-d`. Sent, it sets that date.
- `measured_time`: the time part of `measured_at`, `H:i:s`. Sent (`H:i` or `H:i:s`), it sets that time.
  - Sending one of them on create fills the other half with now: a date alone gets the current time, not midnight.
  - On `/api/ponds/{pond}/measurements` and `/api/cycles/{cycle}/measurements`, a new reading built from them gets `+07:00`, whatever the farm's timezone; elsewhere it gets the farm's offset. An existing reading keeps its stored offset.
- `timezone`: the farm's offset; read-only.
