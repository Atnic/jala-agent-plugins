---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Pond

- **Routes:** `/api/farms/{farm}/ponds[/{pond}]`; a pond's records live under `/api/ponds/{pond}/…`. Find a pond by its exact name with `name__eq=<name>`, since `search=3` also matches ponds 13 and 30.
- RFID tags and loggers: [Device](device.md); feeders: [Auto Feeder](auto-feeder.md).
- **Extra filters:** `anomaly=1`: ponds whose latest readings include an anomaly.
- Ask for dimensions and tray count; each pond has its own. `purpose` and `type` are set through [Farm](farm.md)'s `ponds[]`.
- A `purpose: treatment` pond has no Cycle Prediction or Cycle Target rows.

## Fields

- `name`: pond display name.
- `farm_block_id`: the pond's [Farm Block](farm-block.md); set it through [Farm](farm.md)'s `ponds[]`, read-only here.
- `length`, `width`, `deep`: pond dimensions, m.
- `area`: pond area, m²; read-only as stored: JALA computes it from `length` × `width` (a `circle` pond from `length` as diameter). Sent alone, JALA turns it into `length` and `width` (a 4:3 rectangle, or a circle's diameter); on an update that also sends `length` or `width`, JALA ignores it.
- `established_since`: date the pond was built.
- `feeding_tray_count`: number of feeding trays; later cycles take it, open and past ones keep theirs.
- `rfids[]`: `{id}` of existing RFID tags (`GET /api/rfids`); this route drops them unless the body also has `ponds`; leave them out.
