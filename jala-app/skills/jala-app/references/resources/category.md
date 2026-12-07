---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Category

The expense and income categories that say which account money is booked to. (`/api/categories` is JALA's article categories, with no farm data.)

- **Routes:** `GET /api/expense_categories`, `GET /api/income_categories`, read-only; `GET /api/transaction_categories` lists both. Each merges the product categories and the [Operational Types](operational-type.md) of that `flow`, sorted by `transaction_account_id`.
- Send a row's `transaction_account_id` as the `transaction_account_id` of an order, its lines, or a [Transaction](transaction.md). A `product` row's `id` is also a product's `product_category_id`.
- The response is a bare `data[]`. Each source pages on its own (15 rows by default), so send `per_page=1000`. `by_farm=<farm id>` keeps that farm's operational types plus JALA's defaults.
- `/api/income_categories` hides a product category whose `id` equals an operational type's; read all income product categories from `GET /api/product_categories` (`flow: income`).

## Fields

- `type`: `product` (a product category) or `operational` (an operational type); `id` is that record's ID.
- `transaction_account_id`: account the category books to.
- `name`, `name_translated`, `slug`.
- `category`, `category_translated`: group such as `capital`, `infrastructure`, `cultivation`, `operational`; `other` when empty.
