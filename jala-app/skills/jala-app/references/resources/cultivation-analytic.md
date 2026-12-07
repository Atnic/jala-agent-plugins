---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Cultivation Analytic

A saved chart comparing cycles: each option is one series, a metric for one cycle.

- **Routes:** `/api/cultivation_analytics[/{id}]`. Metrics: `GET /api/cultivation_analytic_conditions[/{id}]`, read-only. Values: `GET /api/cultivation_analytic_data`, read-only.
- Lists analytics the requester created, ones shared with them, and verified templates (visible to everyone).
- Delete of a verified template returns 403. Edits to it are not blocked, so update only analytics the requester created (`created_by` is their user ID).
- `POST /api/cultivation_analytics/{id}/pin` fails with a server error.
- **Reading values:** `/api/cultivation_analytic_data` fails or returns nothing. Read values through [Cycle Code](cycle-code.md): `GET /api/cycle_codes?cycle_id=<ids>&with=cultivation_analytic_data`, or `options=<condition>|<farm_id>|<cycle_id>,…` to match an analytic's series. Each value row has `code`, `value`, `date`, `time`, `time_type` (`morning` before 12:00, `afternoon`, or `all` for daily metrics), `age` in days, `cycle_id`.
- **Extra filters:** `pinned=1` or `0`: pinned by the requester or not.

## Fields

- `title`, `description`: chart name and text.
- `left_scale_title`, `right_scale_title`: y-axis labels.
- `cultivation_analytic_options[]`: the series.
  - `cultivation_analytic_condition_id`: the metric: a measurement parameter's code, or an operational metric (`weight`, `adg`, `feed`, `survival_rate`, `fcr`, …), from `/api/cultivation_analytic_conditions`.
  - `farm_id`, `cycle_id`: the [Farm](farm.md) and [Cycle](cycle.md).
  - `time_type`: `all`, `morning` or `afternoon` readings.
  - `label_name`, `color`, `chart_type`, `axis_position` (`left`/`right`), `is_stacked`, `is_normalized` (scaled 0–100): display settings.
- `options`, `state`: free-form display state; leave as is.
- `verified`: set by JALA; leave as is.
- Condition (`/api/cultivation_analytic_conditions`, read-only): `id` (the metric code), `name`, `short_name`, `unit`, `category` (`measurement` or `operational`).
