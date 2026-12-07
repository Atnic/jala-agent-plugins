---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Shrimp Price

Market prices reported across JALA.

- **Routes:** `GET /api/shrimp_prices`; weekly aggregates at `GET /api/shrimp_prices_per_week`.
- **Forecast:** `GET /api/shrimp_price_prediction?shrimp_size=size_100[,size_50]`: market forecast per size as `{date, max, mean, min}` arrays from weekly prices; empty without `shrimp_size`. A farm's own prices: [Farm Shrimp Price](farm-shrimp-price.md).
- **Extra filters:** `date_after` / `date_before`: price `date` `>=` / `<=`.
- Posting a shrimp price publishes it to other JALA users; post only when the requester explicitly asks, without a second yes.

## Fields

- `species_id`: shrimp species, from `GET /api/species`.
- `date`: price date.
- `country_id`, `region_id`: where the price applies, from `GET /api/countries` and `/api/regions`.
- `currency_id`: currency of the prices, e.g. `IDR`.
- `size_20` … `size_200` (steps of 10): price per kg for shrimp of that count (shrimp per kg); `size_100` is the headline price.
- `contact`: seller or buyer contact shown with the price.
- `private`: `true` shares it only with the poster's farms; otherwise public.
- `created_by`: poster; set by JALA, leave as is.
- `remark`: free-text note.

When reading, size prices may come back `null` because the caller's plan hides them; say so instead of reporting no price.
