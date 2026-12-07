---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Plan a harvest

*"kapan panen?", "perlu parsial?", "berapa hasilnya nanti?"*

- **Read** the cycle's prediction series: JALA plans a partial harvest when biomass reaches the [carrying capacity](../domain.md#carrying-capacity) and the final one at the target day, with weight, size and `selling_price` per day.
- **Weigh** that plan against the [shrimp price](../resources/shrimp-price.md) by size (the prediction's `size_price` is JALA's market price at that count), now and forecast, and the pond's water and health.
- **Try options** with the what-if forecast on [Cycle](../resources/cycle.md) (`POST /api/cycles/cycle_predictions`). It models a whole cycle from stocking, so send the cycle's own `total_seed`, `started_at`, `area` and targets with one setting changed: the target day, carrying capacity or target size. It ignores the recorded samplings, so also run it with the settings unchanged and report each option by its difference from that baseline.
- **Answer** with each option's date, kg, size and expected revenue, all as estimates.

Done when each option has a date, kg, size and revenue labelled as estimates, with the price source named.
