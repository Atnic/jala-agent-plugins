---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Device

A water-quality logger linked to one or more farms, plus the parameters it reports and the RFID tags placed on ponds.

- **Routes:** `/api/devices[/{imei}]`; the device's IMEI is its ID. Registering or editing a device needs JALA admin; the requester can read them, and sees devices linked to their farms.
- Device parameters: `/api/device_parameters[/{id}]`, a JALA-wide list of what loggers report. Writes change it for everyone; create or edit when requested and state that scope in the reply.
- RFID tags on a pond: `/api/ponds/{pond}/rfidables[/{id}]`. A tag sits on one pond at a time. Tag IDs come from `GET /api/rfids`. Attach or move a tag when requested; removing one is a delete and **confirm**.

## Fields

- `imei`: device ID.
- `name`: device display name.
- `firmware` (alias `version`): firmware version.
- `logged_at`: time of the device's latest log; set by JALA.
- Device parameter (`/api/device_parameters`), one reading a device sends:
  - `code`: key the device uses for the reading.
  - `name`, `unit`: label and unit of the reading.
  - `verified`: `true` once JALA has checked the parameter.
- RFID tag on a pond (`/api/ponds/{pond}/rfidables`):
  - `rfid_id`: the tag's ID.
