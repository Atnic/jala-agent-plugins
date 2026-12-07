---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Batch

A farm's stocking wave: cycles that started close together, grouped by JALA. Read-only; JALA rebuilds batches from cycle start dates.

- **Routes:** `GET /api/farms/{farm}/batches[/{id}]`, `GET /api/batches[/{id}]`. Its cycles and readings: `GET /api/batches/{batch}/cycles|measurements|multi_measurements[/{id}]`. Series per batch are in [Cycle Actual](cycle-actual.md), [Cycle Prediction](cycle-prediction.md), [Cycle Target](cycle-target.md).
- A cycle joins the batch that starts on its `override_start_batch`, else its `started_at` (see [Cycle](cycle.md)). A new batch starts at a cycle start with no other cycle start in the farm's batch margin (45 days unless set) before it.
- `POST /api/farms/{farm}/batches/{batch}/import` uploads an Excel file that writes the batch's data; when the requester asks to import it, proceed without a second yes. `GET …/export` downloads it as Excel.
- The import runs in the background and returns a queued job. `GET /api/farms/{farm}/last_import_batch_queue_job` returns the farm's latest one: `progress`, `finished_at` (empty while running) and `exception` (the failure, if any); 404 when the farm has none.
- `GET /api/farms/{farm}/batches/{batch}/generate_ai_report_summary` returns an AI-written summary of the batch's cultivation and finance results, in the requester's language. `data.summary` is a JSON-encoded string; decode it once more.

## Fields

- `id`: `"{farm_id}-{start_batch}"`, e.g. `12-2026-01-05`; use it as `{batch}`.
- `number`: the batch's order within the farm, from 1.
- `farm_id`: owning [Farm](farm.md).
- `start_batch`: first day of the batch, `Y-m-d`.
- `end_batch`: last day: the day before the next batch starts, or the later of start + margin and today, minus one day.
- `preparation_started_date`: earliest pond preparation date among its cycles.
