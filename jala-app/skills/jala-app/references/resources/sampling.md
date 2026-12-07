---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Sampling

- **Routes:** `/api/cycles/{cycle}/samplings[/{id}]`; across cycles, `GET /api/samplings?cycle_id=a,b`.
- **Extra filters:** `after` / `before`: `sampled_at` `>=` / `<` a date.
- JALA accepts several samplings on the same day: list the day first and update the existing record when the requester means a correction.
- Sampling writes **clear series**.

## Fields

- `average_weight`: average body weight of sampled shrimp, g per shrimp.
- `sampled_at`: sampling date, `Y-m-d`.
- `survival_rate`: estimated survival at sampling, percent.
- `remark`: free-text note.
- `state`: the apps' own data; leave as is.
- `average_growth`: [ADG](../domain.md#adg) since the previous sampling, g/day; read-only.
- `age`: [DOC](../domain.md#doc) on the sampling date; read-only.
