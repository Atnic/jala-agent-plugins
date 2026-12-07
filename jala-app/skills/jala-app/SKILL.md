---
name: jala-app
description: >-
  JALA farm data: record, read, analyze and status briefings across farms, ponds,
  cycles, farm business and market. Use when the requester asks about their own
  JALA farm, pond, cycle or farm-business data, or asks to connect or disconnect
  JALA App, in English or Indonesian.
metadata:
  author: JALA
  kind: operational
  version: "0.1.0"
  match: JALA farm data, tambak, kolam, siklus
---

# Jala App

## Purpose

Work with the requester's own JALA farm data through the bundled REST client. JALA's API is the contract: its responses say what exists, and its validation errors say what a write needs.

## When to use

The requester wants to record, look up, check, compare or get advice on JALA farm, pond, cycle, farm-business or market data.

## Out of scope

- Changing a cycle's prediction method or its custom calculations.
- Staging and other non-production JALA environments.
- Scheduled monitoring or alerts. Monitoring here is a read the requester asks for now.

## Use Cases

Common jobs, each with the reads that answer it; any other request runs the same workflow with whichever resources it needs:

- [Record](references/use-cases/record.md): what happened on the farm, from a message, photo or file.
- [Farm Briefing](references/briefing.md): status, what needs attention, what is not recorded yet.
- [Diagnose](references/use-cases/diagnose.md): why a pond grows slowly, loses shrimp or wastes feed.
- [Feed advice](references/use-cases/feed-advice.md): how much to feed today.
- [Harvest plan](references/use-cases/harvest-plan.md): when and how much to harvest, and the expected revenue.
- [Compare](references/use-cases/compare.md): ponds, blocks or batches against each other, targets or industry ranges.
- [Money](references/use-cases/money.md): profit, cost per kg, cash, bills, and recording money.
- [Start or close a cycle](references/use-cases/start-close-cycle.md): stocking ponds, ending a cycle and its wrap-up.

Before the first request to a resource, read its file: the parent route, the units JALA expects, and the side effects of a valid write.

- **Farm scope:** [Farm](references/resources/farm.md), [Farm Block](references/resources/farm-block.md), [Pond](references/resources/pond.md), [Farm Parameter](references/resources/farm-parameter.md), [Farm FR Table](references/resources/farm-fr-table.md), [Score](references/resources/score.md), [Device](references/resources/device.md), [Auto Feeder](references/resources/auto-feeder.md)
- **Team:** [Farm User](references/resources/farm-user.md), [Farm User Invitation](references/resources/farm-user-invitation.md), [Farm Role](references/resources/farm-role.md)
- **Cycle:** [Cycle](references/resources/cycle.md), [Batch](references/resources/batch.md), [Cycle FR Table](references/resources/cycle-fr-table.md), [Cycle To-Do](references/resources/cycle-to-do.md), [Cycle Code](references/resources/cycle-code.md), [Cultivation Analytic](references/resources/cultivation-analytic.md)
  - Data layers: [Cycle Actual](references/resources/cycle-actual.md), [Cycle Prediction](references/resources/cycle-prediction.md), [Cycle Target](references/resources/cycle-target.md), [Survival Rate Prediction](references/resources/survival-rate-prediction.md)
- **Cycle records:** [Feed](references/resources/feed.md), [Feed per 100k](references/resources/feed-per-100k.md), [Feeding Tray Control](references/resources/feeding-tray-control.md), [Fasting](references/resources/fasting.md), [Sampling](references/resources/sampling.md), [Mortality](references/resources/mortality.md), [Harvest](references/resources/harvest.md), [Treatment](references/resources/treatment.md), [Cycle Disease](references/resources/cycle-disease.md), [Pond Activity](references/resources/pond-activity.md), [Water Inflow](references/resources/water-inflow.md), [Water Outflow](references/resources/water-outflow.md)
- **Water quality:** [Measurement](references/resources/measurement.md), [MultiMeasurement](references/resources/multi-measurement.md), [Measurement Date](references/resources/measurement-date.md), [Derivative Parameter](references/resources/derivative-parameter.md)
  - Predictions: [Measurement Prediction](references/resources/measurement-prediction.md), [MultiMeasurement Prediction](references/resources/multi-measurement-prediction.md)
- **Stock:** [Stock](references/resources/stock.md), [Stock Quantity](references/resources/stock-quantity.md), [Stock Usage](references/resources/stock-usage.md), [Stock Movement](references/resources/stock-movement.md), [Stock Adjustment](references/resources/stock-adjustment.md)
- **Farm business** (shared rules in [Farm Business](references/farm-business.md)): [Journal](references/resources/journal.md)
  - Sales: [Sale Order](references/resources/sale-order.md), [Harvest Sale Order](references/resources/harvest-sale-order.md), [Income Order](references/resources/income-order.md), [Income](references/resources/income.md)
  - Costs: [Purchase Order](references/resources/purchase-order.md), [Fry Purchase Order](references/resources/fry-purchase-order.md), [Operational Cost](references/resources/operational-cost.md), [Operational Type](references/resources/operational-type.md), [Expense](references/resources/expense.md)
  - Books: [Transaction Account](references/resources/transaction-account.md), [Transaction Account Transfer](references/resources/transaction-account-transfer.md), [Transaction](references/resources/transaction.md), [Finance Movement](references/resources/finance-movement.md), [Finance Report](references/resources/finance-report.md)
  - Loans and assets: [Finance Lender](references/resources/finance-lender.md), [Finance Loan](references/resources/finance-loan.md), [Asset](references/resources/asset.md), [Asset Purchase Order](references/resources/asset-purchase-order.md), [Asset Sale Order](references/resources/asset-sale-order.md), [Inventory](references/resources/inventory.md)
  - Lookups: [Contact](references/resources/contact.md), [Category](references/resources/category.md)
- **Market and lookups:** [Shrimp Price](references/resources/shrimp-price.md), [Farm Shrimp Price](references/resources/farm-shrimp-price.md), [Reference Data](references/resources/reference-data.md)

## Permissions

Access follows the signed-in user's JALA permissions.

## Workflow

1. **Check the connection.** Run `python3 scripts/jala_app.py status` using the script path relative to this skill. If sign-in is requested or required for the task, run `start`, show the verification URL and user code, then run `poll` using the returned interval or `retry_after` until approval or expiry. For an explicit disconnect, run `disconnect`. Use the same local profile throughout the task.
2. **Resolve the target from live data.** Walk Farm → Pond → Cycle through the parent routes in the resource files, collecting every page. [Listing](references/listing.md) has the pagination, filter, sort and embed keys every list route takes. The active cycle is the one with no `finished_at`. [Glossary](references/glossary.md) maps farm words (*tebar*, *anco*, DOC) to JALA records. Ask when a name matches more than one record.
   Completion: every ID in the request route came from this requester's API results in this conversation.
3. **Read** what the request needs for its scope and period, filtering on the server.
   Completion: the result covers every page and reflects each filter sent, or the gap is named.
4. **Write** through the resource's own parent route, with a body of only the fields the requester asked to change, in the resource file's units.
   - **Body:** the route supplies the parent. Send only fields the resource file lists without a read-only mark; read-only fields, any other field a response shows, and the `created_by` / `updated_by` stamps are computed by JALA, which ignores them on write.
   - **Dates:** a date-only field (`sampled_at`, `harvested_at`, `started_at`, …) is the farm-local day; each resource file says how its times are stored.
   - **Batches:** input that spans several records goes in one [Farm](references/resources/farm.md) batch write.
   - **Nested IDs:** items with an `id` on `/api/farms` and `/api/pond_activities` match that ID on any farm and refile the record under the route's parent, so take nested `id`s from that parent's own reads.
   - **Tags** in resource files:
     - Create and edit requests, including batches, proceed without asking for a second yes. State material effects and read back the saved result in the reply.
     - **confirm**: state the exact target and consequence, then wait for the requester's yes. Every delete is **confirm** too, as are JALA credit charges, separate messages or publications, and destructive rebuilds. A message or publication that is the direct result of a requested create does not need a second yes.
     - **clear series**: the write wipes the cycle's Cycle Actual, Cycle Prediction and Cycle Target rows; JALA rebuilds them on the next read, so an analysis reads them after the write.

   Send it with the REST client. Correct fields named in a validation rejection using the requester’s values. For a timeout, server error or other uncertain outcome, read back before any retry.
   Completion: a read-back shows the requested state; or the write stopped for a required confirmation, missing value, or uncertain outcome that is read before any retry.
5. **Analyze** with the three data layers kept apart: actual (recorded), prediction (projected), target (goal). Compare at matching cycle age or date and unit. Judge against a matching target, a requester's threshold or a cited reference ([Domain](references/domain.md) holds JALA's formulas, limits and grades); with none, report the observation without a verdict.
   Completion: each conclusion names its resource, period, unit and data layer.
6. **Report** the scope checked, what the data shows and what stays uncertain. A recommendation is advice; acting on it is a new write request.
   Completion: the requester can tell observed values from projections, targets and advice.

## Environment

Set `JALA_APP_AUTH_URL` to the approved JALA sign-in service. Tokens and pending device codes are stored in the OS credential store. Never request, show or copy token values.

Use `python3 scripts/jala_app.py request GET /api/farms --query per_page=50` for a read. For writes, supply `--body-file <json-file>` or, for a documented multipart upload, `--file <field>=<path>` and optional `--field <name>=<value>`. The client targets production JALA REST. See the [plugin README](../../README.md) for setup and commands.

## Checks

- Every ID came from the requester's current API results.
- Every write was read back or reported as stopped.
- Actual, prediction and target stay labeled as separate data layers.
