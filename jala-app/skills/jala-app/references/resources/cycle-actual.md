---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cycle Actual

The actual data layer: values computed from the cycle's records. Read-only.

- **Routes:** `GET /api/cycles/{cycle}/cycle_actuals[/{id}]`. Per batch: `GET /api/batches/{batch}/cycle_actuals_per_batch[_by_age]`. Per batch and block, one row per block and date: `GET /api/batches/{batch}/cycle_actuals_per_batch_block` or `GET /api/farm_blocks/{farm_block}/cycle_actuals_per_batch_block`.
- **Extra filters:** `after` / `before`: `date` `>=` / `<=`.
- **Rows:** one per day, `date = started_at + i`, `age = initial_age + i`.
- Treatment writes leave it as it was, so it can lag a recent treatment.

## Fields

- `id`: `"{cycle_id},{i}"`.
- `age`, `date`: shrimp age in days, and that day's date.
- `weight`: [ABW](../domain.md#abw), g per shrimp, from sampling or harvest size.
- `size`: [count](../domain.md#size), tails/kg.
- `actual_mortality`, `actual_mortality_accumulation`: recorded dead tails that day, and running total.
- `mortality`, `mortality_accumulation`: estimated unrecorded losses, tails, and running total.
- `total_tails`: live shrimp in the pond.
- `harvest`, `harvest_accumulation`: tails harvested that day, and running total.
- `total_weight`: live [biomass](../domain.md#biomass) in the pond, kg.
- `harvest_weight`, `harvest_accumulation_weight`: harvested biomass that day, and running total, kg.
- `feed`, `feed_accumulation`: feed given that day, and running total, kg.
- `feed_ratio`: that day's feed per biomass, ‰ (feed kg × 1000 / biomass kg).
- `feed_index`: `feed_ratio` divided by age.
- `fasting`: `true` when the pond fasted that day.
- `survival_rate`: [SR](../domain.md#sr), percent 0–100; null for today and future days.
- `fcr`: [FCR](../domain.md#fcr), ratio; from age 15.
- `adg`, `adg_sampling`: [ADG](../domain.md#adg) between samplings and over 7 days, g/day.
- `shrimp_price_currency`: currency symbol for the price fields below.
- `size_price`: market price per kg at this count.
- `selling_price`: value of the live biomass at `size_price`.
- `revenue_accumulation`: harvest revenue so far.
- `potential_revenue`: `selling_price` plus harvest revenue so far.
- `feed_cost`: feed accumulation × the cycle's `feed_price`, farm currency.
- `rough_total_cost`: estimated total cost so far, assuming feed is about half of it.
- `cogs`: estimated [HPP](../domain.md#hpp), cost per kg.
- `profit`: `potential_revenue` minus `rough_total_cost`.
- `finance_*` (`fry_cost`, `feed_cost`, `treatment_cost`, `direct_operational_cost`, `direct_energy_cost`, `direct_cost`, `operational_cost`, `energy_cost`, `rough_total_cost`, `harvest_selling_price`, `gross_profit`, each with an `_accumulation` running total; plus `finance_cogs`): money from the farm's financial book; farm-wide operational and energy costs are split across the farm's cycles.
