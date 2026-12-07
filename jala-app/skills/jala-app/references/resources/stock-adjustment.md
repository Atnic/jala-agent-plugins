---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Stock Adjustment

A manual correction to a [Stock](stock.md) quantity, outside purchases and usage.

- **Routes:** `/api/stock_adjustments[/{id}]`, across all the requester's farms; narrow a list with `farm_id__eq` or `stock_id__eq`. A stock's own adjustments can also go in its `stock_adjustments[]` on `PUT /api/farms/{farm}/stocks/{stock}`.
- A positive `quantity` adds stock; a negative one draws it down. Each write also posts finance movements at `quantity × unit_price`, so the farm's finance reports change. Create and edit as requested, then state these effects in the reply.
- Lowering a positive adjustment below what has already been used from it fails with a server error; correct the usage first.

## Fields

- `stock_id`: the [Stock](stock.md) corrected.
- `quantity`: change in the stock's product unit; positive adds, negative removes.
- `unit_price`: value per unit, in the farm's currency.
- `adjusted_at`: when the correction applies, farm-local `Y-m-d H:i:s`; JALA keeps the clock time sent and drops any offset, and dates the stock change by its day. Left out, it is the current UTC time.
- `name`: label; JALA fills "Addition: <product>" or "Reduction: <product>" when empty.
- `remark`: free-text note.
- `farm_id`, `product_id`: from the stock; read-only.
