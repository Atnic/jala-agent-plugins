---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Domain

Shrimp-farming definitions, formulas and limits as JALA computes them, for judging a farm's numbers. Values are JALA's own. When they don't settle a question, or the requester asks for outside guidance, read [Industry](industry.md): cited Indonesian, FAO and research values. When the two differ, report both and judge by the farm's own limit, then JALA's.

## Contents

- [Growth and population](#growth-and-population): [DOC](#doc), [ABW](#abw), [Size](#size), [Target size](#target-size), [ADG](#adg), [Population](#population), [SR](#sr), [Biomass](#biomass)
- [Feed](#feed): [Feeding rate](#feeding-rate), [Feed plan](#feed-plan), [FCR](#fcr), [Fasting](#fasting)
- [Harvest and capacity](#harvest-and-capacity): [Harvest](#harvest), [Carrying capacity](#carrying-capacity), [Productivity](#productivity), [Preparation](#preparation)
- [Cost](#cost): [HPP](#hpp)
- [Judging performance](#judging-performance)
- [Water quality](#water-quality): [Limits](#limits), [Default limits](#default-limits), [Time of day](#time-of-day)
- [Health](#health): [Diseases](#diseases)

## Growth and population

### DOC
Days of culture: the cycle's `age`. `days(started_at → finished_at or today) + initial_age`, capped at `target_cultivation_day` (default 120). `initial_age` is the fry's age at stocking, default 0.

### ABW
Average body weight, grams per shrimp; the apps label it MBW. Read from the latest [Sampling](resources/sampling.md) `average_weight`; on a harvest day from `1000 / size`; between samplings, modelled.

### Size
Count: shrimp per kg, `1000 / ABW`. A lower size means bigger shrimp.

### Target size
The count JALA aims for **at DOC 100**, not at harvest; its growth curve is scaled so ABW(100) = `1000 / target_size`. Default 45.

### ADG
Average daily growth, g/day. JALA has three, which don't compare:
- cycle and sampling ADG: ABW gain between the last two samplings ÷ days between;
- `adg_sampling` in data layers: the 7-day change;
- the cultivation report's ADG: `ABW / age`, a whole-cycle average.
Name which one you report.

### Population
Shrimp alive: `total_seed − recorded deaths − modelled deaths − harvested tails`; harvested tails = harvest kg × size. Predictions add JALA's own rules: 10% of harvested tails counted as missing, and extra deaths inferred when recorded feed runs below the feed plan (skipped the day after fasting or harvest, and for the `fixed` and `fcr` SR methods).

### SR
Survival rate, %: `100 × (total_seed − deaths) / total_seed`. Harvested shrimp don't lower SR. Default target 85. Prediction methods (Cycle `survival_rate_prediction_method`): `fr` built-in curves, `stp_fr` fixed estimators, `custom_fr` the farm's FR table, `fixed` straight line to the target SR, `fcr` derived from feed and target FCR at DOC 40, `ai` from water quality, `ai_cultivation` from feed, sampling, harvest and tray data.

### Biomass
Shrimp weight in the pond, kg: `ABW × population / 1000` (`total_weight`). Biomass plus harvested weight is the total produced.

## Feed

### Feeding rate
FR: feed per day as a fraction of biomass. JALA's default: `11.2865 × ABW^−0.5124` %; `custom_fr` uses the farm's [FR table](resources/cycle-fr-table.md).

### Feed plan
Planned kg/day: before DOC 30 a fixed amount per 100,000 shrimp (DOC <10: 3–4.8 kg; <20: 5–8.6 kg; <30: 9–16.2 kg, rising each day); from DOC 30, `biomass × FR`. `target_fcr` scales the whole plan.

### FCR
Feed conversion ratio: `feed accumulation / (biomass + harvested weight)`; empty before DOC 15. Lower is better. Dead shrimp aren't counted.

### Fasting
A day without feed ([Fasting](resources/fasting.md)); JALA skips the feed-based death inference for the next day.

## Harvest and capacity

### Harvest
`Partial` takes part of the pond; `Full` or `Failed` closes the cycle.

### Carrying capacity
`limit_weight_per_area`, kg/m², default 1.2. When biomass passes `limit × area`, JALA's prediction schedules a partial harvest. Pond area default 1000 m².

### Productivity
Harvested weight per area: the cultivation report shows `harvest kg / area m² × 10`, i.e. t/ha.

### Preparation
Days of pond preparation before stocking: days since the pond's previous cycle ended, at most 21 (default 21).

## Cost

### HPP
Cost of goods per kg (Harga Pokok Penjualan; the apps say COGS). JALA has two:
- estimate (`cogs`): `rough_total_cost / (biomass + harvested weight)` from DOC 15, where the rough cost starts at 50 per stocked shrimp and adds feed × `feed_price` (default 17,000) × an age-based cost coefficient;
- booked (`finance_cogs`): fry, feed, treatment, direct, energy and operational costs from the [Journal](resources/journal.md), farm-wide costs split evenly over the batch's cycles.
Say which one you report.

## Judging performance

JALA's cultivation report grades a finished cycle; use these as JALA's own references:
- SR good at ≥ 80%.
- FCR good at ≤ 1.2.
- ADG (report ADG) good at ≥ 0.3 g/day, fair 0.2–0.3, poor below 0.2.
- Harvest good when SR ≥ 80% and size ≤ 50.
- Capacity good when harvest weight ≤ `limit_weight_per_area × area`.

## Water quality

### Limits
Each [parameter](resources/reference-data.md) has `lowest_limit` < `low_limit` < `high_limit` < `highest_limit`. A farm's [Farm Parameter](resources/farm-parameter.md) row replaces them for that farm.
- Out of range: below `low_limit` or above `high_limit`; JALA flags it as an anomaly and colours it red.
- Outside `lowest_limit`/`highest_limit`: an implausible value that JALA drops from charts.
- The web dashboard's "Pond Stable / Unstable" label uses its own fixed numbers (temperature 27–32, DO ≥ 4, salinity 10–20, a pH rule) instead of the farm's limits; judge by the limits above.

### Default limits
JALA's default limits, lowest / low / high / highest:

| Code | Unit | Limits |
|---|---|---|
| `temperature` | °C | 20 / 26 / 32 / 40 (morning 26–30, afternoon 28–32) |
| `do` | mg/L | 0 / 4 / 14 / 20 |
| `salinity` | ppt (JALA stores no unit) | 5 / 15 / 25 / 40 |
| `ph` | – | 6.5 / 7.5 / 8.5 / 9.5 (morning 7.5–8.25, afternoon 7.75–8.5) |
| `alkalinity` | ppm | 50 / 100 / 150 / 200 |
| `transparency` | cm | 20 / 30 / 50 / 100 |
| `orp` | mV | 0 / 150 / 300 / 450 |
| `ammonia` (NH3) | ppm | 0 / 0 / 0.1 / 10 |
| `total_ammonia` (TAN) | ppm | 0 / 0 / 0.2 / 5 |
| `ammonium` (NH4) | ppm | 0 / 0 / 10 / 20 |
| `nitrit` (NO2) | ppm | 0 / 0 / 0.1 / 5 |
| `nitrat` (NO3) | ppm | 0 / 0.1 / 0.5 / 15 |
| `phosphate` | ppm | 0 / 0.5 / 1 / 10 |
| `tom` | ppm | 0 / 0 / 80 / 200 |
| `calcium` / `magnesium` / `potassium` | ppm | high 3000 / 2500 / 2500 |

Plankton (cells/ml, high limit): green algae and diatoms 500,000; blue-green algae 100,000; dinoflagellates 50,000; total 1,000,000. Vibrio (CFU/ml, high limit): yellow 1,000, green 100, black 10, total 3,000. JALA records NH3, NH4 and TAN as separate readings and converts none of them.

### Time of day
JALA's morning readings are those taken 03:00–09:00, afternoon 15:00–21:00 (`*_morning`, `*_afternoon` [derivative parameters](resources/derivative-parameter.md)).

## Health

### Diseases
JALA's disease list (`GET /api/diseases`): AHPND, EMS, WSSV (white spot), IMNV (myonecrosis), IHHNV, EHP, Taura Syndrome, Yellow Head, White Feces, Black Gill, Black Spot, Covert Mortality (CMD). Tests go in [Cycle Disease](resources/cycle-disease.md).
