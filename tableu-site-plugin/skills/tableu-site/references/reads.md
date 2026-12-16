# Verified reads and bounded data

Read for projects/catalogs, flow metadata, other menu reads, VDS or GraphQL.
Commands below use `<PY>` for the persistent runtime Python and `<API>` for the
installed `scripts/tableu_api.py`.
`<SITE>` is the selected site's actual content URL, e.g. `dwiwahyu-dc8998a770`.
`sites list` discovers saved sites locally; remote reads require explicit selection.

```bash
<PY> <API> --site <SITE> projects --limit 100 --start 0
<PY> <API> --site <SITE> projects --top-level --limit 100
<PY> <API> --site <SITE> flows --limit 100
<PY> <API> --site <SITE> flow --flow-id 373165
<PY> <API> --site <SITE> flow-outputs --flow-id 373165
<PY> <API> --site <SITE> flow-inspect --flow-id 373165
```

Numeric flow/project IDs differ from UUID/LUIDs used for REST, VDS and drafts.
Keep them in their own namespaces. `flow-inspect` extracts only the flow JSON
from a TFL/TFLX archive and shows node IDs/names/SQL rather than embedded files or
connection secrets. Export SQL may be obfuscated differently from editor SQL;
read a native draft before editing. Never decode or normalize SQL operators by
guesswork.

## Export

```bash
<PY> <API> --site <SITE> flow-download --flow-id 373165 --output /chosen/private/directory/flow.tfl
```

The original published flow bytes are preserved. Choose an existing destination
directory; an existing file is not overwritten unless `--overwrite` is supplied.
The file may contain SQL/embedded business data. POSIX files are created with
mode 0600; use a private destination on every OS. Spreadsheet/PDF/image/CSV
exports and private VizQL bootstrap commands are not implemented.

## Metadata GraphQL

```bash
<PY> <API> --site <SITE> metadata-query --body metadata-query.json
```

```json
{"query":"query { flowsConnection(first: 5) { nodes { id name } pageInfo { hasNextPage endCursor } } }"}
```

The helper parses the whole GraphQL document and permits queries only, including
when multiple operations/fragments exist. Use connection pagination; selections
are not extra HTTP endpoints. Introspection was disabled in the tested site, so
use published schemas and tested selections. Metadata GraphQL reads can work
while Data Labels separately reports Catalog disabled; do not change licensing
or settings to make a blocked route succeed.

## Other menu/detail reads

`verified-reads.json` contains the snapshot's reviewed read method/path pairs,
including feature-disabled/missing responses. It is an execution allowlist,
not proof that every route is enabled. The helper accepts `GET` or known read
`POST` contracts only; unknown routes, get-or-create commands and arbitrary
writes are rejected. Requests are never automatically retried.

```bash
<PY> <API> contracts --match getBackgroundJobs
<PY> <API> contracts --match /pulse/ --method GET --limit 5
<PY> <API> --site <SITE> rpc getBackgroundJobs --params jobs-query.json
<PY> <API> --site <SITE> read '/api/3.9/sites/{siteLuid}/workbookdrafts/count'
<PY> <API> --site <SITE> read '/collections/collections?start_index=0&max_items=5'
```

`rpc` takes the RPC's **params object**, not the `{method,params}` envelope.
`read --method POST --body payload.json` takes the full route-specific body.
Both options also accept `-` for private JSON stdin. Preserve the native field,
order and pagination shapes. `contracts` runs locally without a saved session;
it returns matching paths, observed HTTP statuses and up to three sanitized
request examples per route. It is a substring search, so select the intended
method and full path from its results. `next_start` continues the local results.
For `rpc`, use an example's `body.params`; for `read`, use its complete `body`
and encode its `query` pairs in the path. An empty example object means the
observed request needed neither body nor query. These are observed variants,
not a complete schema; the original research inventory is historical evidence.

Replace `{siteId}` and `{siteLuid}` with the saved site's numeric ID/LUID from
`status`. Replace resource placeholders with IDs from the appropriate listing
or detail, and pagination tokens with the preceding page's value. Templates
are never automatically executed or interpolated. Disabled/error statuses
remain errors even when a request shape is known.

Each route includes its historical `last_check`: UTC `checked_at` when retained,
or a null instant with `checked_on`/day precision. The top-level
`inventory_updated_at` dates metadata maintenance, not a new live check. Local
discovery leaves these timestamps unchanged. Source-only and unresolved routes
remain in the source repository's full research inventory; they are not enabled
by `contracts`. Future research appends to its endpoint check log before updating
a packaged route's summary.

Examples with counts/empty lists do not prove returned item details. A 200 RPC
can contain application errors; the helper
detects `result.errors`, including the observed flow-history error `280022`.

GET requests use cookie/XSRF and route-appropriate headers rather than inheriting
POST origin/content-type. The helper blocks redirects and paths/payloads naming
another site. It does not switch sites or acquire wider permissions.
The feature-flag batch getter uses its verified vendor JSON media type. Data
Labels POST is a batch read of `contentList`; its documented setter uses PUT.
Do not classify a route as a read solely because its method/name looks familiar.

## Published datasource queries

```bash
<PY> <API> --site <SITE> data-metadata --datasource-luid <datasource-luid>
<PY> <API> --site <SITE> data-query --datasource-luid <datasource-luid> --query query.json --limit 5
```

Create `query.json` from returned field captions. Example shape:

```json
{"fields":[{"fieldCaption":"<caption from metadata>"}],"filters":[]}
```

A count-only read can use
`{"fields":[{"fieldCaption":"<caption>","function":"COUNT"}]}`.
The helper supplies the datasource and `options.rowLimit`; default 5, maximum
10000. A row cap bounds returned rows, not necessarily all source computation.
VDS queries use Tableau's model; they do not execute arbitrary SQL or edit Prep.
[VDS reference](https://help.tableau.com/current/api/vizql-data-service/en-us/).
