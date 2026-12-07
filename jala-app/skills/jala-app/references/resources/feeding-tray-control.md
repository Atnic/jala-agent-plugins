---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Feeding Tray Control

- **Routes:** `/api/feeding_tray_controls[/{id}]`; list one cycle with `?cycle_id=`.
- Feeding tray control writes **clear series**.
- Each save also writes the check into that day's [Cycle To-Do](cycle-to-do.md) under `feeding_tray_control`.

## Fields

- `cycle_id`: the tray's [Cycle](cycle.md).
- `tray_number`: which of the pond's feeding trays was checked.
- `feed_remaining_percent`: feed left on the tray at the check, percent.
- `logged_at`: when the tray was checked, UTC `Y-m-d H:i:s`; convert the farm's local time first.
- `feed_logged_at`: the feeding this check follows: copy that [Feed](feed.md)'s `logged_at` exactly (UTC). JALA links tray and feed by `cycle_id` plus this exact timestamp; with no matching feed it rounds down to the minute.
- `logged_date`, `logged_time`, `feed_logged_date`, `feed_logged_time`: the UTC date and time parts of `logged_at` and `feed_logged_at`. Unlike Feed's `feed_at`, these are UTC, so near midnight they can sit on a different day than the farm-local date. Sent, each sets that UTC part; sent alone on create, the other part is the current UTC date or time. Prefer full `logged_at` and `feed_logged_at`.
- `age`: read-only, shrimp age in days on the UTC `logged_date`.
- `timezone`: read-only, the farm's UTC offset (default `+07:00`).
- `farm_id`, `pond_id`: set by JALA; leave as is.
- `remark`: free-text note.
