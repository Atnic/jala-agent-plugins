---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm

- **Routes:** `GET|POST /api/farms`; `GET|PUT|PATCH|DELETE /api/farms/{farm}`.
- **Farm actions:** `GET /api/farms/{farm}/pond_directory` lists every pond as `{id, name, farm_block_id, farm_block_name}` (`per_page` default 100), ignoring pond assignments. `POST /api/farms/{farm}/parameters/{parameter}/pin` toggles a parameter pinned on the farm dashboard (1–8 pinned); a `parameters[]` body instead adds those pins at once, ignoring `{parameter}` and the 8-pin cap.
- **Structured address:** `POST /api/farms/{farm}/addresses` with `name`, `province`, `regency`, `district`, `village` (names as text) and `address`; `GET|PUT|DELETE /api/farms/{farm}/addresses/{address}`. A farm shows only its first address, so update that one rather than adding another. `GET` and `DELETE` act on the farm's address whatever `{address}` is; `PUT` edits the `{address}` given and moves it to this farm, so send the farm's own address ID. There is no list route.
- **Batch write:** `POST /api/farms` and `PUT /api/farms/{farm}` also take arrays of the farm's records, many in one request: `farm_users[]`, `ponds[]`, `cycles[]`, `cycle_to_dos[]`, `feeds[]`, `feeding_tray_controls[]`, `fastings[]`, `samplings[]`, `harvests[]`, `mortalities[]`, `treatments[]`, `measurements[]`, `multi_measurements[]`, `diseases[]` ([Cycle Disease](cycle-disease.md), each with its own `files[]` images) and `stock_adjustments[]`. Each item takes its resource file's fields plus the parent ID the farm route can't supply (`cycle_id`, `pond_id`, `stock_id`, `user_id`). It is the default for input that spans several records (e.g. one day's feeds for every pond); create and edit requested records directly without a second yes.
  - An item without `id` creates a record. With `id` it edits that record, matched on any of the requester's farms and refiled under this farm, so take IDs from this farm's own reads. Add `_action: delete` to remove it.
  - Deletes run first, then the arrays save in the order above. Parents must already exist, so a new pond's cycle goes in a second request.
  - All or nothing: one failing item rolls back the whole request with a server error carrying its message. Each record keeps its own side effects (e.g. feed, sampling and harvest writes **clear series**; feeds, treatments and stock adjustments draw stock).

## Fields

- `name`: farm display name.
- `area`: farm area, m².
- `timezone`: the farm's UTC offset, e.g. `+07:00`; every local time on this farm uses it. Send UTC as `+00:00`; a bare `00:00` is saved as `+07:00`.
- `region_id`: farm's province/city, from [Reference Data](reference-data.md).
- `country_id`: farm's country, from [Reference Data](reference-data.md).
- `currency_id`: currency for the farm's prices and costs, from [Reference Data](reference-data.md); chosen on its own, separate from country.
- `address`: street address.
- `latitude`, `longitude`: farm location, decimal degrees.
- `established_since`: date the farm was established.
- `remark`: free-text note.
- `state`: set by JALA; leave as is.
- `ponds[]` items: the [Pond](pond.md) fields, plus:
  - `type`: shape, `circle` (round) or `square`.
  - `purpose`: `treatment` for a water-treatment (reservoir) pond; leave out for a grow-out pond.
  - `farm_block_id`: the pond's block, from `GET /api/farms/{farm}/farm_blocks`.
