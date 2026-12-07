---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Reference Data

Global lookups that supply IDs and units for other resources. Read-only here.

- **Routes:** `GET /api/regions`, `/api/countries`, `/api/currencies`, `/api/species`, `/api/hatcheries`, `/api/parameters`, `/api/parameter_categories`, `/api/parameter_colors`, `/api/parameter_weathers`, `/api/product_categories`, `/api/producers`, `/api/brood_stock_suppliers`, `/api/brood_stock_products`.
- `GET /api/payment_methods`: the fixed list `Cash` and `Transfer` (with `slug`); JALA sets a payment's `payment_method` from its account.
- **Address names:** `GET /api/provinces`, `/api/provinces/{province}/regencies`, `/api/regencies/{regency}/districts`; flat `/api/regencies` and `/api/districts` also work. `/api/countries/{country}/provinces` and `/api/districts/{district}/villages` need a permission farm roles lack, so they return 403.
- Broodstock suppliers and products are one catalog shared by every JALA user. The requester can add to it (`POST`) but not edit it; search for an existing entry first, and add only when the requester explicitly asks.
- A parameter's `unit` is the unit for its [Measurement](measurement.md) values. Time-of-day parameters such as `do_morning` are in [Derivative Parameter](derivative-parameter.md).
- A `color` parameter reading stores a parameter color's `value`; a `weather` reading stores a parameter weather's `id`.

## Fields

- Regions: `id` (send as `region_id`), `name`.
- Countries: `id` (e.g. `ID`), `name`.
- Currencies: `id` (code, e.g. `IDR`), `symbol`.
- Species: `id`, `name`.
- Hatcheries: `id`, `name`.
- Parameters: `id`, `code`, `unit` (the unit of its measurement values), `parameter_category_id`, default `lowest_limit` / `low_limit` / `high_limit` / `highest_limit`.
- Parameter categories: `id`, `name` (1 Water Quality, 2 Chemical, 3 Plankton, 4 Microbiology).
- Parameter colors: `hex` (the route key), `value` (the hex as an integer; the stored reading), `name`, `aliases`, plus `name_translated` / `aliases_translated`.
- Parameter weathers: `id` (the stored reading), `name`, `aliases`, plus translated forms.
- Product categories: `id` (send as `product_category_id`), `name`, `type` (`stocks` or `assets`), `flow` (`income` or `expense`).
- Producers: `id` (a product's `producer_id`), `name`, `short_name`, `country_id`, `region_id`.
- Broodstock suppliers: `id`, `name`, `short_name`, `country_id`, `region_id`, `verified`.
- Broodstock products: `id` (a [Cycle](cycle.md)'s `brood_stock_product_id`), `brood_stock_supplier_id`, `species_id`, `name`, `aliases`.
- Provinces, regencies, districts: `id`, `name`.
