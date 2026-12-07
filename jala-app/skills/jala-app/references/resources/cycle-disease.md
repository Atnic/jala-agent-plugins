---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle Disease

- **Routes:** `/api/cycles/{cycle}/cycle_diseases[/{id}]`. One test's attachments: `/api/cycle_diseases/{cycle_disease}/files[/{id}]`, multipart `path` (the file, up to 2 MB); JALA sets `title` to the uploaded file name.
- **Extra filters:** `logged_at`: on that date; `positive=1` or `0`: test result.
- **Statistics** (read-only, over the requester's cycles): counts of disease tests, one row per group.
  - `GET /api/cycle_diseases_total`: a list holding one row (`data[0]`) for everything matched.
  - `GET /api/cycle_diseases_total_per_month|per_quarter|per_year`: one row per `logged_year_month` (`2026-11`), `logged_year_quarter` (`2026-04`) or `logged_year`.
  - `GET /api/cycle_diseases_total_per_region`: one row per `region_id`; a farm counts under its province, regency, district and village codes. `…_per_region_month|_quarter|_year` add the period.
  - `GET /api/cycle_disease_total_per_disease_cycles`: one row per cycle × disease (`id` `"{cycle_id},{disease_id}"`) with `count_distinct_logged_date`, the number of test days.
  - Extra filters on the totals except `…_per_region_year` and `…_per_disease_cycles`: `farm_id`; `region_id`: farms whose region code starts with it; `logged_at`; `positive`. The other per-region routes add `scope=province|regency|district` (that level and above) and `scope_only=province|regency|district|village`.

## Fields

- `disease_id`: tested disease, from `GET /api/diseases`. Every update carries this or `other_disease`.
- `other_disease`: disease name when it is missing from that list.
- `logged_at`: test date and time, farm-local `Y-m-d H:i:s`. JALA keeps the clock time sent and drops any offset, so convert to the farm's time first; `age`, `logged_date` and the `logged_at` filter use this local day.
- `logged_date` (`Y-m-d`) / `logged_time` (`H:i` or `H:i:s`): the date and time parts of `logged_at`. Sent, each sets that part; sent alone on create, the other part is the current UTC date or time, so send both or a full `logged_at`.
- `indicated_at`: when the disease was indicated, same format and rules; or `indicated_date` + `indicated_time`.
- `laboratory_id`: lab that ran the test, from `GET /api/laboratories`.
- `positive`: test result; `true` positive, `false` negative, empty unknown.
- `image`: one result photo, up to 1 MB.
- `remark`: free-text note.
- `files[]`: attached images, up to 2 MB each.
  - `path`: the image file.
  - `title`: caption.
- `cycle_disease_image_files[]`: more disease images, same shape as `files[]`.
- Statistics rows: `total` tests, `total_positive`, `total_negative`, `total_unknown`, `total_cycles`, `total_ponds`, `last_logged_at`; per disease `total_disease_id_{id}` with the same `_positive|_negative|_unknown|_cycles|_ponds` suffixes, and `total_disease_id_other` for `other_disease`. `cycle_diseases_total` adds `last_week_*` and `last_month_*`: the same counts in the week or month up to `last_logged_at`.
