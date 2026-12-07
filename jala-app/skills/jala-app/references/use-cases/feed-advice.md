---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Today's feed

*"berapa pakan kolam A hari ini?", "naikkan pakan?"*

- **Start from JALA's ration:** today's [Cycle Prediction](../resources/cycle-prediction.md) `feed`, which already applies the cycle's [FR table](../resources/cycle-fr-table.md) or JALA's [feed plan](../domain.md#feed-plan) to the estimated biomass. Compare it with what was fed the last few days.
- **Adjust** for yesterday's [feeding-tray](../resources/feeding-tray-control.md) leftovers (more than 10% left calls for a smaller next ration, per [Industry](../industry.md)), recent [fasting](../resources/fasting.md), and low DO or temperature; split into the farm's usual feeding times.
- Give it as advice. Recording the feed is [Record what happened](record.md).

Done when the advice gives kg per feeding time, JALA's ration and biomass it rests on (labelled estimate), and each adjustment's reason.
