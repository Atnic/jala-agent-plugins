---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm Role

The roles a [Farm User](farm-user.md) can hold. Use it as a lookup for `role_id`.

- **Routes:** `GET /api/farm_roles`. Treat as read-only: roles are JALA-wide, and `GET|PUT|DELETE /api/farm_roles/{id}` don't load the role, so read roles from the list.

## Fields

- `id`: the `role_id` to send.
- `name`: role key: `farm_admin` (Owner), `farm_administrator` (Admin), `farm_operator` (Technician), `farm_lab` (Laboratory Assistant), `farm_watcher` (Watcher), `farm_feeder` (Feeder).
- `display_name`: label shown in the app.
- `number`: display order.
