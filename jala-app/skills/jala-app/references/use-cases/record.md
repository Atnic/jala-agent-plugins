---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Record what happened

*"catat pakan kolam A 25 kg tadi pagi", "kolam 3 sampling 12 g", a logbook photo, a lab report, an Excel sheet.*

- **Read once:** the farm's open cycles with their ponds, to turn pond names into cycle IDs; the farm's feed [stocks](../resources/stock.md) (`product_category_id=123`) when feed is mentioned, so each feed carries its `stock_id`; ask which feed when there are several.
- **Turn it into records:** one per pond, time and kind. A missing date is today on the farm; a time still ahead of now is a plan, so ask before saving it; each feeding is its own [Feed](../resources/feed.md) record; a pond name that matches nothing is asked about. For several days, list what each pond already has on those dates and add only what's new.
- **Save** in one [Farm](../resources/farm.md) batch write without asking for a second yes. A Total or Failed [Harvest](../resources/harvest.md) closes the cycle, and a new stocking opens one: state that effect in the reply.
- **Read back** the saved records in the reply, naming any time you assumed.

Done when every record the requester gave is read back from JALA, or the ones not saved are named with the reason.
