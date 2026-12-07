---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Score

A 0–5 health score for a farm or pond. Read-only.

- **Routes:** `GET /api/farms/{farm}/scores`, `GET /api/ponds/{pond}/scores`. Other verbs fail with a server error.
- The response is `{score, message}`, not a list. `score` is the latest stored score; with none stored, JALA returns a fixed `5`, so treat a score as a placeholder rather than a measurement.

## Fields

- `score`: health score, 0–5.
- `message`: `success`, or `failed` when the score is 0.
