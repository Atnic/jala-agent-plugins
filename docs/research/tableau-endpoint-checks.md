# Tableau endpoint check history

Metadata last updated: **2026-12-16T06:20:05Z** (UTC). The log retains 439 original
research observations plus three packaged-CLI endpoint checks using the existing
Chrome login and real macOS Keychain. The later checks are individually timestamped.

The [full inventory](tableau-cloud-endpoint-inventory.md) retains source-only,
documented, incomplete and unresolved candidates. The append-only
[JSONL log](tableau-endpoint-checks.jsonl) retains historical checks; absence of
a matching check means no live attempt is recorded here, not that a candidate
was removed or is unavailable. Literal/version/placeholder spellings can differ:
establish equivalence before attaching a result to another route pattern.

## Fields and interpretation

| Field | Meaning |
| --- | --- |
| `checked_at` | Retained exact check timestamp in UTC ISO 8601, or null if unknown. |
| `checked_on`, `time_precision` | Known day and `day`/`instant` precision; a known day does not establish an exact time. |
| `check_id` | Stable unique ID for one retained observation; never reuse it for a recheck. |
| `command_exit_code`, `time_basis`, `cli_args` | Optional CLI result and its timing basis; only nonsecret arguments are retained. A CLI success does not supply an otherwise unknown HTTP code. |
| `http_status`, `application_error_code` | Observed transport/application result when retained; null means unspecified, not success. |
| `kind` | HTTP response, packaged CLI result, prior live observation or authorized workflow submission. |
| `method`, `path` | Tested method and sanitized route; preserve identifier namespaces. |
| `recorded_at` | Optional audit snapshot time; it is not a substitute for an unknown request time. |
| `request_variant_sha256` | Optional fingerprint of the sanitized query/body shape from that source record. Hashes from differently normalized records need not match. |
| `source_audit`, `source_record_index` | Original audit and record index for provenance; see the inventory's durable request variants and result summaries. |
| `terminal_status`, `terminal_completed_at` | Optional workflow outcome, distinct from submission acceptance. |

HTTP 200 may contain errors. Empty results, feature-disabled 403s, missing-route
404s and transport failures remain evidence rather than being dropped. Source
collection time belongs to discovery evidence; it does not count as a live check.
The original log imported 439 observations; three later CLI checks bring it to
442. The full discovered surface is larger. The latest proof uses separate real
processes and native Keychain; implicit session guards are not separate log rows.

## Record a future recheck

1. Select the candidate and establish its semantics. Keep the user's authorized
   scope; source-only routes and the history log are not an execution allowlist.
2. After an authorized request, append one JSON object on a new line. Record its
   actual UTC check time, method/path, payload scope or sanitized fingerprint,
   HTTP result and application errors. For a transport failure, record that
   outcome with a null HTTP status. Keep credentials and business data out.
3. Keep every prior entry. Add a new unique `check_id` even when the route and
   request are unchanged. If only the day is known, keep `checked_at: null`
   and `time_precision: "day"`.
4. For an existing packaged read contract, update its `last_check` summary from
   the new record and preserve prior observed statuses. Refresh the registry's
   `inventory_updated_at` for that documentation change. A new candidate enters
   the execution registry only after the verification/classification workflow.
5. Append new discoveries to the full inventory with source collection time and
   provenance. Give source-only candidates no fabricated live-check timestamp.

Example shape (replace placeholders with the actual observation):

```json
{"check_id":"<new-unique-id>","kind":"script_http_response","method":"GET","path":"<sanitized-path>","checked_at":"<actual-UTC-instant>","checked_on":"YYYY-MM-DD","time_precision":"instant","http_status":200,"application_error_code":null,"source_audit":"<recheck-name>"}
```

Reading `contracts` is local discovery and leaves timestamps unchanged. Its
`last_check` fields refer to retained historical evidence, while its
`inventory_updated_at` refers to metadata maintenance. Runtime CLI requests do
not write research files or refresh those historical summaries automatically.
