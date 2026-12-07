---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle

- **Routes:** one cycle: `/api/ponds/{pond}/cycles[/{cycle}]`. Farm-wide list: `GET /api/farms/{farm}/cycles`.
- **Extra filters:** `unfinished=1` open cycles, `unfinished=0` finished ones; `started_at` / `finished_at`: on that date; `started_at_from` / `started_at_to`: start-date range, finished cycles only.
- A pond holds one open cycle (no `finished_at`); a second create returns 403.
- Create when requested. It also fills area and tray count from the pond, can write area back to the pond, and rebuilds the farm's batches; state these effects in the reply.
- Change `started_at` or `finished_at` when requested. Setting `finished_at` closes the cycle and may raise `target_cultivation_day` to the real duration; state this effect in the reply.
- Cycle updates **clear series**.
- A cycle stays in the pond it started in.
- **Open-cycle shortcuts** (read-only, the requester's farms): `GET /api/unfinished_cycle_ponds?with=current_cycle` lists ponds with their open cycle. `GET /api/ponds/{pond}/current_cycle_feeds|current_cycle_harvests` reads the open cycle's records (403 when none). `GET /api/unfinished_cycle_harvests|unfinished_cycle_samplings` list open cycles' harvests and samplings; their `links` drop the query, so resend it with `page=`, and write through the cycle's own routes. `unfinished_cycle_feeds` includes finished cycles; read feeds through the cycle.
- **Read-only actions** (nothing saved):
  - `GET /api/cycles/latest_with_measurement_data`: the newest visible cycle with measurements or [Cycle Actual](cycle-actual.md) rows; 404 when none.
  - `GET /api/cycles/{cycle}/chart_js/{parameter}`: Chart.js config of one [Cycle Actual](cycle-actual.md) column (e.g. `weight`) with actual, prediction and target datasets.
  - `POST /api/cycles/cycle_predictions`: what-if forecast from cycle create fields (`total_seed`, `started_at` at least), as [Cycle Prediction](cycle-prediction.md) rows.
  - `GET /api/cycles/default`: the PRO upgrade price (`amount_product*`).

- **Embeds** for a cycle list or show: the singular `with=cycle_actual,cycle_prediction,cycle_target` adds the [Cycle Actual](cycle-actual.md), [Cycle Prediction](cycle-prediction.md) and [Cycle Target](cycle-target.md) at the cycle's current `age`; the plural `cycle_actuals`, `cycle_predictions`, `cycle_targets` embed the whole series; `with=last_measurements.parameter` adds every [Measurement](measurement.md) on the cycle's latest measured day, so take each parameter's latest `measured_at` from it. `add_select=farm_id_start_batch` returns the cycle's [Batch](batch.md) id.

## Fields

- `total_seed`: tails stocked.
- `total_seed_type`: how `total_seed` was counted; ask which. `net`: amount ordered. `gross`: amount received from the hatchery. `actual`: amount actually counted.
- `started_at`: stocking date.
- `finished_at`: closing date.
- `override_start_batch`: batch date; groups the cycle into a batch starting then instead of `started_at`.
- `initial_age`: fry age at stocking, days; cycle age on `started_at` equals it.
- `species_id`, `hatchery_id`: from [Reference Data](reference-data.md).
- `brood_stock_product_id`: broodstock of the fry, from `GET /api/brood_stock_products`.
- `area`: cultivated area, m².
- `deep`: water depth, m.
- `feeding_tray_count`: number of feeding trays this cycle.
- `limit_weight_per_area`: biomass limit, kg/m²; above it the forecast plans a partial harvest.
- `target_cultivation_day`: planned cultivation length, days.
- `preparation_day`: pond preparation before stocking, days.
- `age`: [DOC](../domain.md#doc); `preparation_started_date`: when preparation began; `pond_name`, `farm_id`: from the pond. All read-only.
- `target_survival_rate`: planned survival, percent 0–100.
- `target_fcr`: planned feed conversion ratio.
- `target_size`: planned count at day 100, tails/kg.
- `feed_price`: price per kg of feed in the farm's currency; defaults from the site setting.
- `survival_rate_prediction_method`: how JALA predicts survival ([Domain](../domain.md#sr)); leave as is, since changing it is out of scope.
- `pay_cycle`: `true` upgrades the cycle to PRO, charging farm credit and notifying farm users: **confirm**, and only on the requester's explicit ask.
- `remark`: free-text note.
- `state`: set by JALA; leave as is.
