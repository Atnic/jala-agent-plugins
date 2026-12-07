---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Inventory

A legacy JALA-wide item catalogue with no quantities and no farm data. A farm's goods on hand are its [Stock](stock.md); what it can buy or use is `GET /api/products`.

- **Routes:** `/api/inventories[/{id}]`, behind an admin permission farm roles lack, so a farm user gets 403. `farm_inventories` has no API route.

## Fields

- `sku`: item code, unique across JALA.
- `name`: item name.
- `unit`: unit of measure, free text.
- `verified`: `true` once JALA has checked the item.
