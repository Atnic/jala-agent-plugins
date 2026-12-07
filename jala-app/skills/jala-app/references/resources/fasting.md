---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Fasting

- **Routes:** `/api/cycles/{cycle}/fastings[/{id}]`; across cycles, `GET /api/fastings?cycle_id=a,b`. Filter dates with `logged_date__gte` / `__lte`.
- Creating a Fasting replaces any other fasting on the same cycle and date.
- Fasting writes **clear series**.

## Fields

- `logged_date`: fasting day in the farm's timezone, `Y-m-d`.
- `fasting`: `true` when the pond was not fed that day; `false` to mark it fed.
- `remark`: free-text note.
