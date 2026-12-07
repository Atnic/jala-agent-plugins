---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Feed

- **Routes:** `/api/cycles/{cycle}/feeds[/{id}]`; across cycles, `GET /api/feeds?cycle_id=a,b`.
- **Extra filters:** `after` / `before`: `feed_at` (farm-local date) `>=` / `<` a date.
- Updating a feed linked to `stock_id` changes stock usage and finance; proceed when requested and state the effect. Deleting it is **confirm**.
- Feed writes **clear series**.

## Fields

- `quantity`: feed given in this record, kg.
- `logged_at`: when the feed was given, UTC `Y-m-d H:i:s`; convert the farm's local time first.
- `feed_at`: virtual: the farm-local date of `logged_at`, for reading and filtering. Sent without `logged_at`, it stores 12:00 UTC on that date, so a feed with no time stays on the right local day. With a `logged_at`, it overwrites the UTC date, so to move a feed with a time, send a corrected `logged_at` alone.
- `logged_time`: the UTC time of `logged_at`, `H:i:s`. Sent (`H:i` or `H:i:s`), it sets that UTC time: with `feed_at` it gives that UTC date and time, so a farm-local time sent here lands off by the farm's offset. For a farm-local time, convert it and send `logged_at`.
- `stock_id`: feed stock item used, ID from [Stock](stock.md).
- `fasting`: leave out; any value silently writes a Fasting row. Record fasting via [Fasting](fasting.md).
- `remark`: free-text note.
