---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Auto Feeder

An automatic feeder machine and the pond it serves.

- **Routes:** feeders `/api/auto_feeders[/{address}]`; the feeder's address is its ID. Pond assignments `/api/auto_feeder_ponds[/{id}]`.
- Registering or editing a feeder needs JALA admin; the requester can read feeders and manage pond assignments, and sees a feeder only once it is assigned to a pond on their farms.
- A feeder serves one pond at a time. To move it, update its assignment's `pond_id`; send `pond_id` on every assignment update. Move it when requested, then state the resulting pond assignment. Unassigning deletes the assignment; **confirm**.
- Assignment changes are logged: `GET /api/activities?by_farm={farm}` lists them newest first, each with `description` (`created`, `updated`, `deleted`), `causer_id` (the user; name from `GET /api/farms/{farm}/farm_users?user_id__eq=<id>&with=user`), `properties.attributes` (new values), `properties.old` (previous values), `properties.pond` and `created_at`. JALA logs no other resource there.

## Fields

- `address`: feeder's hardware address, stored upper-case.
- `name`: display name.
- `type`: connection, `bluetooth` or `wifi`.
- `firmware`: firmware version.
- Pond assignment (`/api/auto_feeder_ponds`), one feeder on one pond:
  - `pond_id`: the [Pond](pond.md) it feeds.
  - `auto_feeder_address`: the feeder's `address`.
  - `name`: display name on that pond.
  - `mode`: feeder's operating mode, free text.
  - `debit`: feeder's dispense rate.
  - `state`: set by JALA; leave as is.
