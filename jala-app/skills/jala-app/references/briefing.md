---
audited: 2026-11-24
jala-web: 1acd44a45
jala-flutter-app: 100c8fc0
jala-web-next: 08f4ec38
---

# Farm Briefing

The overview the agent gives first when a request is broad ("how's my farm?", "status", a greeting with no task). It reads JALA's data and presents the values JALA's own dashboard shows, plus the flags worth acting on. A specific request skips the briefing and does just that task.

## Scope

- **Farm:** the one the requester names; with one farm, that farm; otherwise ask.
- **Cycles:** the farm's open cycles in grow-out ponds: `GET /api/farms/{farm}/cycles?unfinished=1&with=pond,cycle_actual,cycle_prediction,last_measurements.parameter&per_page=100`. Leave out treatment ponds (`pond.purpose: treatment`).
- **Grouping:** `GET /api/farms/{farm}/batches?unfinished=1&with=cycles,journal` gives each open [batch](resources/batch.md), its cycles and its [Journal](resources/journal.md); newest first, then by block (`pond.farm_block_id`) when the farm has blocks.

## Value rules

These keep the briefing's numbers equal to JALA's dashboard.

- **Current values** come from the singular [Cycle](resources/cycle.md) embeds `cycle_actual` and `cycle_prediction` (the cycle's current `age`), and the latest reading per parameter from `last_measurements`. For a field still empty there, use the latest earlier row that has it (`GET /api/cycles/{cycle}/cycle_actuals?age__lte=<age>&sort=age,desc`).
- **Actual, else estimate:** show the actual when it is non-zero, else the prediction labelled "estimate". Biomass and SR are always JALA estimates (prediction `total_weight`, `survival_rate`); feed and harvest totals are always actuals (`feed_accumulation`, `harvest_accumulation_weight`).
- **Farm totals:** sum biomass, feed and harvest; average SR over cycles with SR above 0; count only open cycles as active ponds.
- **Units:** biomass and feed in kg and ABW in g, each to one decimal as JALA shows them; SR in %; money in the farm's currency.
- **Who sees money:** shrimp value (prediction `selling_price`), cost and HPP only for the farm's Owner or Admin: the requester's own [Farm User](resources/farm-user.md) row (`GET /api/farms/{farm}/farm_users?user_id__eq=<id from GET /api/user>&with=role`) has role `farm_admin` (Owner) or `farm_administrator` (Admin).

## Per pond

One line each: pond, DOC / target day, ABW, size, SR, biomass, FCR, ADG (Cycle Actual `adg`, between samplings), and the latest temperature, DO, salinity and pH with their time. Formulas and quirks are in [Domain](domain.md).

## Flags

Flag only these, each with the pond, the value and the limit:

- **Water quality out of range:** a latest reading below `low_limit` or above `high_limit` from the farm's [Farm Parameter](resources/farm-parameter.md), else the parameter default.
- **No water reading** in the last 7 days.
- **Missing feed:** at DOC 4 or more, no [Feed](resources/feed.md) or [Fasting](resources/fasting.md) record in the last 4 days. Check all open cycles at once on the top-level `/api/feeds`, `/api/fastings` and `/api/samplings` with `cycle_id=<ids>` and the date filter each file names. JALA's estimates drift without feed records, so say so.
- **Sampling due:** from DOC 30, no sampling in the last 7 days (JALA's reminder rule), so ABW and biomass are modelled.
- **Capacity:** biomass at or above `limit_weight_per_area × area`; JALA's plan calls for a partial harvest.
- **Overdue bills** (Owner or Admin): for each open batch's journal, `GET /api/finances_total?journal_id__eq=<journal>`, `data[0].due_debt` and `due_credit` above 0.
- **Low stock:** a [Stock](resources/stock.md) with `quantity` below its `low_limit`; without one, JALA's defaults: feed 1000, probiotic 10, chemical 50 (product category 123 / 124 / 125). Skip archived stock.

## Not recorded today

When the requester asks what is still missing ("apa yang belum dicatat?"), list JALA's evening recap instead of the flags: per pond, no feed or fasting record today and no water-quality reading today, plus the ponds with sampling due.

## Close

End with a farm total line and the two or three flags most worth attention, then offer the next step (record the missing feed, plan the partial harvest, …) as a question.
