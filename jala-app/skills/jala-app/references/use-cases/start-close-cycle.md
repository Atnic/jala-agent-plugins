---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Start or close a cycle

*"mulai tebar kolam 1–4 besok", "tutup siklus kolam A", "rangkum hasil siklus ini".*

- **Start:** the ponds without an open cycle, each with its fry count and targets; offer the pond's previous cycle's targets when the requester gives none. Save in one Farm batch write with `cycles[]`; JALA groups them into a [batch](../resources/batch.md). Offer to open the batch's [Journal](../resources/journal.md).
- **Close:** the final harvest ([Record what happened](record.md)), its sale for an Owner ([Harvest Sale Order](../resources/harvest-sale-order.md)), then read the cycle back to check `finished_at` is set.
- **Wrap-up:** the cycle's results against target and the pond's previous cycle: SR, FCR, ADG (the report's whole-cycle `ABW / age`), harvest size, productivity in t/ha, and cost per kg (booked `finance_cogs` when its journal has costs, else the estimate), what went well and what to change; start from the batch's AI summary on [Batch](../resources/batch.md) when it has one.

Done when the started cycles, or the closed cycle's `finished_at`, read back from JALA, and a wrap-up names each result's target and previous value.
