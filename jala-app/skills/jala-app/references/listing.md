---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Listing

Every `GET` on a collection route runs the same filter engine, so these query keys work on all of them. A parent route (`/api/cycles/{cycle}/feeds`) already limits rows to that parent; the keys narrow further.

## Pages

- The response is `data[]` plus `links` and `meta`: `meta.current_page`, `meta.last_page`, `meta.total`.
- `per_page` takes 1–1000 on every route (default 15). Page by resending the same query with `page=2`, `3`, … up to `meta.last_page`; some routes' `links.next` drop the query.

## Filters

- **Operators:** `<column>__<op>=<value>` filters on any column the resource returns, computed ones included (Feed `feed_at` is the farm-local date). A column JALA can't query returns a server error.
  - `eq`, `ne`, `lt`, `lte`, `gt`, `gte`; add `_or_null` to keep empty rows too, e.g. `finished_at__gte_or_null=2026-11-01`.
  - `in`, `not_in`: comma list. `between`: `from,to`, inclusive.
  - `null`, `not_null`: value `1`, e.g. `finished_at__null=1` for open cycles.
  - `contains`, `doesnt_contains`, `begins_with`, `ends_with`: text match.
- **Shorthand:** `<key>=a,b` matches any of the values, for the resource's findable keys only (usually `id` and parent IDs). A key outside that list does nothing; use `<key>__eq` or `<key>__in`.
- **Search:** `search=<text>` matches loosely across the resource's searchable columns, e.g. a feed's pond name and remark.
- **Related records:**
  - `<relation>[<column>__<op>]=<value>` filters by a related record using its own keys, e.g. `cycle[finished_at__null]=1`.
  - `where_has=<relation>,<column>,<sql-op>,<value>` does the same in one string, with a SQL operator (`=`, `!=`, `<`, `<=`, `>`, `>=`, `like`, or `in` with a `;` list); `<relation>,<column>,<value>` means equals. E.g. `where_has=cycle,finished_at,>=,2026-11-01`. Repeat `,<column>,<sql-op>,<value>` for more conditions; join relations with `|`.
  - `has=<relation>` and `doesnt_have=<relation>` keep rows with or without any related record.
- `created_by__eq=<user id>` / `updated_by__eq=<user id>`: rows a person entered or last changed, on records JALA stamps (cycles, cycle to-dos, stock and its history, journal orders and transactions, operational types, shrimp prices, cultivation analytics, …). JALA sets both to the signed-in user's ID on every write; the requester's ID is `id` from `GET /api/user`.
- `updated_after=<datetime>`: rows changed since then. `keys=1,2,3` and `except_keys=…` pick or skip IDs.
- Some resources add their own keys, such as date bounds; their file lists them under **Extra filters**.

## Shape

- `sort=<column>[,desc]|<column>`: sortable columns only; `pond.name` sorts by a related column. Each resource has a default order.
- `with=<relation>[,<relation>.<nested>]` embeds related records; `with_count=<relation>` adds `<relation>_count`; `filter_with=<relation>,<column>,<sql-op>,<value>` embeds only the matching ones, with a SQL operator as in `where_has`, except `in`.
- `select=a,b` returns only those columns; `add_select=a,b` adds computed ones.

## Unknown keys

JALA drops a key it doesn't recognize, without an error: a misspelled operator, a key outside the findables, a sort on a non-sortable column, or a `with` naming a missing relation. The response is then wider than asked. Check that the rows or `meta.total` reflect each filter before reporting "none found" or summing.
