---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Mortality

- **Routes:** `/api/cycles/{cycle}/mortalities[/{id}]`.
- **Extra filters:** `after` / `before`: `recorded_at` `>=` / `<=` a date.
- JALA accepts several mortalities on the same day: list the day first and update the existing record when the requester means a correction.
- Dates run from `started_at − initial_age` to `finished_at`; outside that, 403.
- Mortality writes **clear series**.

## Fields

- `quantity`: dead shrimp counted, tails.
- `recorded_at`: date the deaths were found, `Y-m-d`.
- `average_weight`: average weight of the dead shrimp, g.
- `size`: alternative to `average_weight`, tails/kg; JALA converts it.
- `total_weight`: total dead weight, kg; JALA derives quantity or average weight from it.
- `multiplier`: factor JALA multiplies `quantity` by to estimate total deaths; default 1.
- `remark`: free-text note.
