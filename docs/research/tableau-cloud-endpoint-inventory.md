# Tableau Cloud endpoint inventory

Research snapshot: **16 December 2026, Asia/Jakarta**. This discovery inventory retains verified results, unverified routes and unresolved candidates for future Tableu Site Plugin work. Implementation support is recorded separately in the plugin.

Inventory metadata updated: **2026-12-16T06:20:05Z** (UTC). The latest authorized live check below used the packaged CLI with macOS Keychain.

## Contents

- [Authentication and version boundaries](#authentication-and-version-boundaries)
- [Cloud Manager: separate tenant administration](#cloud-manager-separate-tenant-administration)
- [Collection method and reproducibility](#collection-method-and-reproducibility)
- [Controlled workflow execution test: Test flow](#controlled-workflow-execution-test-test-flow)
- [Live verification already completed](#live-verification-already-completed)
- [Menu audit: Home through Recycle Bin](#menu-audit-home-through-recycle-bin)
- [Metadata GraphQL](#metadata-graphql)
- [Nested detail audit and remaining read checks](#nested-detail-audit-and-remaining-read-checks)
- [Official endpoint families](#official-endpoint-families)
- [Retention, timestamps and future checks](#retention-timestamps-and-future-checks)
- [SCIM: separate provisioning service](#scim-separate-provisioning-service)
- [Scope and evidence](#scope-and-evidence)
- [Subsequent read-only verification: 16 December 2026](#subsequent-read-only-verification-16-december-2026)
- [Supported REST inventory](#supported-rest-inventory)
- [Tenant web-application source inventory](#tenant-web-application-source-inventory)
- [Verification rules for a future plugin](#verification-rules-for-a-future-plugin)
- [VizQL Data Service (VDS)](#vizql-data-service-vds)
- [What the desired plugin can use](#what-the-desired-plugin-can-use)

## Retention, timestamps and future checks

All originally listed candidates remain below, including the 700 private RPC/Prep
shapes, additional browser routes, 24 incomplete Prep candidates, public API
signatures, separate-service APIs and GraphQL templates. Discovery does not
establish availability or authorize execution. The plugin's reviewed read
allowlist is a subset, not a replacement for this full inventory.

The append-only [endpoint check log](tableau-endpoint-checks.jsonl) preserves
442 check/observation records, including HTTP errors, empty reads,
application-error observations and the controlled failed workflow execution.
It records method/path and timestamps without session headers, row data or SQL.
The [log guide](tableau-endpoint-checks.md) defines fields and how to append a
future check. Reading the inventory does not refresh a check timestamp.

| Evidence collection | Time retained | Meaning |
| --- | --- | --- |
| Initial tenant assets | `2026-12-15T19:12:22Z` / 16 December 02:12:22 Asia/Jakarta | Source bytes collected; candidate endpoints were not thereby exercised. |
| Official references | 16 December 2026; exact time not retained | Documentation discovery only. |
| Initial read audit | Per-check instants in the log; audit recorded `2026-12-16T02:51:37.725Z` | Actual script attempts, including failures. |
| Menu read audit | Per-check instants; snapshot `2026-12-16T03:06:47.856Z` | Home-through-Recycle-Bin read checks. |
| Nested read audit | Per-check instants; snapshot `2026-12-16T03:20:07.471Z` | Nested read checks; targeted extras retain the day plus snapshot time where their exact check time was lost. |
| Controlled workflow submission | `2026-12-16T03:51:28.111Z` | Accepted submission; terminal execution failed at `2026-12-16T03:52:20.498Z`. |
| Earlier Prep preview/save/restore | 16 December 2026; exact check times not retained | Date-level historical evidence; no time has been invented. |
| Existing Chrome + native Keychain CLI check | `2026-12-16T06:19:04.300Z`–`2026-12-16T06:19:07.237Z` | Saved site listed, session verified, one project and flow returned; 16 total each. |

The [latest sanitized evidence](../../tableu-site-plugin/tests/evidence/chrome-keychain-2026-12-16T061904Z.json)
uses the existing Chrome Support Jala tab, the persistent runtime and real native
storage. Every read ran in a separate process with explicit site selection.
The log adds three primary endpoint observations to the original 439 records;
local `sites list` is not an HTTP check. CLI exit codes and returned counts are
retained; HTTP codes are null because this CLI does not expose them. Chrome
remained open. No SQL changes or workflow outputs were executed, and a second
real site was not tested.

Each packaged read contract now exposes `first_recorded_on` and `last_check`.
`checked_at` is a retained UTC instant; when only a day is known it is null,
with `checked_on` and `time_precision: "day"`. A source-only candidate has no
live check timestamp until an authorized check is recorded. HTTP 200 does not
alone establish success; retain application errors and the tested payload scope.
The latest retained check can be an error and never erases earlier evidence.

Future rechecks append to the log and update the matching contract's summary.
Keep prior entries, distinguish new source discovery from live checks, and
record the actual time rather than changing every route to the inventory's
maintenance timestamp.

## Scope and evidence

Target: [Jala Tableau Cloud site](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/home).

| Identifier | Value |
| --- | --- |
| Pod origin | `https://prod-apsoutheast-a.online.tableau.com` |
| Site content URL | `dwiwahyu-dc8998a770` |
| Site LUID observed in the authenticated session | `4be9901a-8846-40d1-931c-872f68698ac0` |
| Tier 3 flow LUID | `7d25696b-4c0a-4ad9-98ff-2422958f75d6` |
| Tier 3 flow numeric ID | `404396` |

The identifiers and live results in this document are first-party observations from the user's authorized investigation of this site. They are not claims made by Tableau's public documentation. Cookie values, token values, account credentials, row values, and complete SQL are deliberately absent.

Use the evidence levels separately:

| Evidence level | Meaning |
| --- | --- |
| **Live verified** | A script received the stated response from this site using the user's session in this investigation. Verification applies to that method, payload, permission, and time only. |
| **Officially documented** | An official Tableau reference or schema advertises it. It has not necessarily been exercised on Jala's tenant. |
| **Separate service** | An official Tableau API on another host with its own role, token, configuration, or license requirements. It is not granted by a Jala browser login automatically. |
| **Tenant asset discovered** | A route or RPC method occurs in JavaScript served by this pod. Shared bundles can contain Server-only, administrator, disabled, retired, or unlicensed functionality. Presence does not prove backend availability. |
| **Unresolved** | There is insufficient evidence to claim support or access. |

“All possible endpoints” cannot be proven from a browser bundle or public reference alone. Lazy-loaded chunks, feature flags, backend-only routes, connector services, per-version schemas, permissions, and product entitlements change the exposed surface. This inventory makes the discovered surface explicit and records the limits; it is not a list of endpoints that the account can safely call indiscriminately. [Tableau REST API requirements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_requ.htm), [REST API/resource versions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_versions.htm).

This snapshot inventories **700 private RPC/Prep method-route shapes** (569 VizPortal, 19 service RPC, 112 Prep), **22 additional browser HTTP pairs**, and **302 browser GraphQL query templates**, alongside **485 officially documented REST signatures**, Metadata, VDS and separate provisioning/tenant APIs. These are discovery counts with different conventions, **not a count of account-authorized endpoints**. See [coverage and navigation](#coverage-and-navigation) for definitions and the full route tables.

The [menu audit](#menu-audit-home-through-recycle-bin) now records live script results for all 17 main-navigation menus: 138 captured read combinations across 85 method/path patterns, with failures and nested-view limits stated explicitly.

The [nested detail audit](#nested-detail-audit-and-remaining-read-checks) adds 265 captured read variants over 147 patterns, plus targeted VDS, lineage, SQL metadata and revision checks. Empty, disabled and unclassified branches are explicitly retained as gaps.

## What the desired plugin can use

| User capability | Best evidenced surface | Current evidence |
| --- | --- | --- |
| Automate user/group or tenant administration | REST, SCIM, Cloud Manager as appropriate | Publicly documented, but separate permissions and sometimes separate service credentials; not established by the Tier 3 flow proof. |
| Execute a selected workflow | Browser-session runFlowOnOutputSteps | One authorized Test flow submission and terminal error tracking verified; execution failed on saved Odoo credentials and produced 0 rows. Successful processing remains unverified. |
| Explore table/column lineage and custom-SQL metadata | Metadata GraphQL | Bounded Catalog asset listings verified on public and browser routes using the session. Targeted lineage, column metadata and bounded SQL-text metadata reads now work; complete enumeration remains unverified. Data Labels separately reported Catalog disabled. |
| Inspect Tier 3 steps, connections, and SQL | Downloaded Prep `.tflx` and Prep editor draft document | Live verified; node IDs identify SQL steps reliably. |
| List catalogs/projects and flows | Browser-session VizPortal and classic REST project/flow reads | Both surfaces verified. REST reads required the session cookie plus the XSRF cookie/header pair; no REST sign-in token was obtained. |
| Read published datasource results | VizQL Data Service | Metadata and a bounded aggregate query verified with browser session/XSRF. Full row-query variants and other datasources remain unverified; this does not edit Prep SQL. |
| Save SQL only when requested | Prep draft save and publish | Earlier authorized harmless `WHERE TRUE` round trip was restored. This endpoint inventory performs no further save or output execution. |
| Validate modified custom SQL and show columns/sample rows | Prep flow operations and cache analyzer | Live verified in a draft without publishing; errors can be embedded in an HTTP 200 response. |

The supported REST and VDS options are sourced below; the Prep/VizPortal behavior is first-party session evidence, documented in the next section. [VDS configuration](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_configuration.html), [Metadata API start guide](https://help.tableau.com/current/api/metadata_api/en-us/docs/meta_api_start.html).

## Live verification already completed

This section records the earlier authorized experiments in this conversation. It does **not** imply these calls were repeated during inventory collection.

| Method and route pattern | Result observed | Scope or caution |
| --- | --- | --- |
| `GET /flow-editor/api/drafts/{draftLuid}?draftLuid={draftLuid}` | Draft metadata and document obtained | The wrapper contains `doc.loomDoc`; the draft LUID is ephemeral. |
| `GET /t/{site-content-url}/flows/{flow-luid}.tflx` | Tier 3 ZIP downloaded using the session cookie; its `flow` member contains the graph | 44 nodes: 20 `LoadSql`, 4 `SuperJoin`, 18 `PublishExtract`, 1 `LoadExcel`, 1 `LoadSqlProxy`. SQL is `nodes[nodeId].relation.query`. |
| `POST /flow-editor/api/cacheOperations/runAnalyzerOnCacheRequest?draftLuid={draftLuid}` | Sample response contained 3 rows and 14 user columns | Uses a cache descriptor, flow hash, analyzer descriptor, and row limit. This executes a source query for preview. |
| `POST /flow-editor/api/drafts/{draftLuid}/publish?draftLuid={draftLuid}` | Harmless `WHERE TRUE` published as revision 248, then original SQL restored as revision 249 | All 20 SQL strings compared equal after restoration; output, connection, and credential metadata were unchanged; no output-run calls were made. |
| `POST /flow-editor/api/drafts/{draftLuid}?draftLuid={draftLuid}` | Harmless modified draft saved | Requires the current optimistic `draftVersion`; stale versions returned HTTP 409. |
| `POST /flow-editor/api/flowOperations?draftLuid={draftLuid}` | Draft SQL preview/schema execution succeeded | Document plus `runToSpecifiers` targeted a particular node; no flow outputs were run. |
| `POST /vizportal/api/web/v1/getProjects`, `POST /vizportal/api/web/v1/getFlows` | 16 projects: 13 top-level and 3 nested; 16 flows | Names, filters, pagination, and all endpoint variants still need individual verification. |
| Same preview path with deliberately invalid SQL | PostgreSQL syntax error was returned inside `flowState`, including a failing node ID | HTTP 200 alone does not mean validation succeeded; inspect execution state and errors. |

The session replay used the `workgroup_session_id` cookie. Mutating/POST browser API requests additionally used the XSRF cookie paired with its request header. These are the **private web application's session mechanism**, not a documented `X-Tableau-Auth` REST token. Do not store session values in repository files or documentation. The evidence supports on-demand scripts while that session remains valid; automatic refresh or background longevity has not been proven.

Publish observations: `draftLuid` query context was necessary (an omitted context produced HTTP 500), optimistic `draftVersion` was necessary, and `credentialsEmbedMode: "Implicit"` preserved existing credential metadata. The payload also included the document, a flow-graph PNG data URL, and SVG thumbnail. These are observed application contracts that may change, not public API guarantees. Duplicate human step names occurred (for example, `Custom SQL 20`); address nodes by ID.

## Subsequent read-only verification: 16 December 2026

After the initial static inventory, a fresh request was copied from Chrome's existing logged-in Support Jala profile and replayed by independent HTTP scripts. This pass finished at approximately **09:51 Asia/Jakarta**. No new credentials were created, no draft was opened, no SQL or published content was changed, and no source query or flow output was executed. Only metadata, listing and schema-discovery reads were requested. Session material stayed in process memory, was cleared from the clipboard, and was discarded after the checks. Chrome remained open.

These are first-party observations from this pod/account/session, not guarantees for all REST methods or other accounts:

| Method / path | Observed result | Verified boundary |
| --- | --- | --- |
| `GET /api/3.16/sites/{siteLuid}/flows?pageSize=1` | HTTP 200; one flow, `totalAvailable: 16` | Same minimal session + XSRF pair verified |
| `GET /api/3.16/sites/{siteLuid}/projects?pageSize=1` | HTTP 200; one project, `pageNumber: 1`, `pageSize: 1`, `totalAvailable: 16` | Minimal session + XSRF pair verified; browser headers and REST credentials header unnecessary for this read |
| `GET /api/metadata/graphql?query={urlEncodedQuery}` | HTTP 405 for the `__typename` probe | Public documentation describes GET, but this pod rejected the tested GET form; use the verified POST form |
| `GET /services/specifications/openapi` | HTTP 500, JSON error envelope | Authentication did not resolve the earlier anonymous 500; no instance schema obtained |
| `POST /api/exp/metadata/graphql` | HTTP 200; the same five bounded listings succeeded without GraphQL errors | Browser Metadata route also works; this does not establish complete schema equivalence |
| `POST /api/metadata/graphql` | HTTP 200; `__typename: Query` and bounded Catalog queries succeeded without GraphQL errors | Public Metadata route accepts the replayed session in this deployment |
| `POST /api/metadata/graphql` with `__type(name: "Query")` | HTTP 200 with GraphQL error `Introspection is disabled` | Published schemas and compiled app queries remain necessary for field discovery |
| `POST /vizportal/api/web/v1/getSessionInfo` | HTTP 200, JSON `result` envelope | Fresh replay session worked |

**Minimal REST read authentication observed:** the `workgroup_session_id` cookie **and** `XSRF-TOKEN` cookie, plus a matching `X-XSRF-TOKEN` header. `Accept: application/json` was supplied. No `X-Tableau-Auth` or `Authorization` header was present. Controlled project-list comparisons returned HTTP 401 / error `401000` for an anonymous request, the session cookie alone, all captured cookies without the XSRF header, and the session cookie plus XSRF header without the XSRF cookie. All captured cookies plus XSRF header worked; reducing them to the two named cookies plus the header also worked. Thus “copy the session cookie” alone is insufficient for this verified REST path. This private browser-session behavior does not replace Tableau's documented REST sign-in contract or prove support for REST mutations.

**Bounded Catalog request verified on both POST routes:**

```graphql
query JalaBoundedCatalogProbe {
  databasesConnection(first: 1) {
    nodes { id __typename }
    pageInfo { hasNextPage }
  }
  databaseTablesConnection(first: 1) {
    nodes { id __typename }
    pageInfo { hasNextPage }
  }
  flowsConnection(first: 1) {
    nodes { id __typename }
    pageInfo { hasNextPage }
  }
  customSQLTablesConnection(first: 1) {
    nodes { id __typename }
    pageInfo { hasNextPage }
  }
  publishedDatasourcesConnection(first: 1) {
    nodes { id __typename }
    pageInfo { hasNextPage }
  }
}
```

Send this as JSON `{ "query": "<GraphQL text>" }` using the replayed browser-session headers. Each collection returned exactly one node and `hasNextPage: true`. Observed types were `File`, `DatabaseTable`, `Flow`, `CustomSQLTable` and `PublishedDatasource`, respectively. `databasesConnection` is an asset abstraction and can return a file rather than a physical database server. Names, IDs and business values are omitted from this report.

Cursor pagination was also verified on the public POST route: `databasesConnection(first: 1, after: $after)` with `$after: String`, first null and then the first response's `pageInfo.endCursor`, returned one node on each page with different IDs. This establishes traversal for that collection; it does not enumerate every asset, establish counts for these Catalog collections, or test complete lineage, column definitions, SQL text, VDS or account licensing. The bounded GraphQL probes used the full replay headers; their minimal header requirements were not isolated as they were for the REST listings.

The initial static tables remain unchanged in count. A successful read upgrades only the specific method, payload and authentication combination above from discovery to live verification. Sanitized temporary evidence is in `/tmp/tableau-endpoint-research-d7z3z5x0/live-read-verification.json`; this Markdown is the durable record.

## Menu audit: Home through Recycle Bin

All **17 visible main-navigation menus** were visited through Chrome's existing authenticated profile. The browser log captured **523 requests**, including assets, thumbnails, bootstrap reads and incidental telemetry. Scripts then replayed **138 distinct read URL/body combinations across 85 normalized HTTP method/path patterns**. These are live reads, not the earlier bundle-discovery counts. Resource IDs are replaced with placeholders when grouping paths; query/body variants are retained separately.

The final recorded outcomes were **120 HTTP 200, 4 HTTP 201, 3 HTTP 403 and 11 HTTP 404**. The 404 count includes nine variants of one experimental Settings route and one missing thumbnail. Successful JSON responses were checked for their envelopes and top-level error codes; no top-level error code accompanied an HTTP 200 in the recorded pass. This does not validate every nested object's meaning or establish complete pagination for every resource.

Audit evidence recorded at `2026-12-16T03:06:47.856Z` (UTC; add seven hours for Asia/Jakarta). Menu views were visited on 16 December 2026 around 09:59–10:02 Asia/Jakarta. Sanitized temporary evidence: `/tmp/tableau-endpoint-research-d7z3z5x0/menu-verification.json`. Browser HAR content and request/session headers were processed in memory; raw responses, user data, encryption material, credentials and cookies are not included in this Markdown or the sanitized evidence.


### Menu coverage and primary reads

These associations come from the observed navigation, request contents and first-party caller code. Shared bootstrap reads can occur on several pages and are not claimed to belong exclusively to one menu. The browser HAR's timestamp origin changes across full-page navigations; menu association was not inferred from absolute HAR timestamps alone.

| Menu / observed view | Main read contracts | Script result / coverage |
| --- | --- | --- |
| [Home](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/home) | getAllWorkbookTemplates; exploreFavoriteContentForUser; getDetailedRecents; getServerWelcomeChannelInfo; getRecommendations; getSharedWithMe | 200; the landing page composes several lists, rather than a single Home API |
| [Favorites](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/favorites) | exploreFavoriteContentForUser | 200 |
| [Recents](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/recents) | getDetailedRecents | 200 |
| [Shared with Me](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/sharedWithMe) | getSharedWithMe | 200 |
| [Recommendations](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/recommendations) | getRecommendations | 200; distinct captured recommendation-list payloads replayed |
| [Personal Space](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/personalSpace) | getWorkbooks; GET /api/3.13/sites/{siteLuid}/personalSpace | 200; captured workbook list used ownerId and containerType filters; mixed exploreContent is a source-discovered alternative, not the observed default |
| [Collections](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/collections/allCollections) | GET /collections/collections | 200; actual browser route has /collections prefix; All landing view checked |
| [Explore](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/explore) | getProjects; getDestinationProjects | 200; default projects view checked |
| [Tableau Pulse](https://prod-apsoutheast-a.online.tableau.com/pulse/site/dwiwahyu-dc8998a770/) | GET /api/-/pulse/{entitlements,featureStatus,alerts,user/preferences,subscriptions,metrics:followedMetricsGroups,definitions,definitions/tags,datasources/{datasourceLuid}}; POST featureflags:batchGet | 200 for Pulse GETs; 201 for feature-flag read; Following and Browse Metrics checked; attached-label lookup separately returned 403 |
| [Users](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/users) | getSiteUsers; getSiteUsersWithToken; getUsers; getSiteLicensingConsumptionInfo; bootstrap identity/auth metadata | 200; actual person names/emails and resource identifiers excluded from this report |
| [Groups](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/groups) | getGroups | 200 |
| [Jobs](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/jobs) | getBackgroundJobs; getBackgroundJobStatistics | 200; no cancel, retry or run action invoked |
| [Tasks](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/tasks/extractRefreshes) | getExtractTasks; getRunFlowTasks; getSubscriptions; getDataAlerts | 200; Extract Refreshes, Subscriptions and Alerts tabs checked; captured getRunFlowTasks payloads used maxItems: 0 and establish count probes, not returned task rows |
| [Data Labels](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/labels) | GET /api/3.22/sites/{siteLuid}/labelCategories; GET /api/3.20/sites/{siteLuid}/labelValues | 403 / 403157: Catalog feature disabled; equivalent label batch read also failed with that code |
| [Site Status](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/status) | getAdminInsightsConfiguration | 200; Analysis landing view checked; individual admin report/VizQL sessions not opened |
| [Settings](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/settings) | getSiteSettingsForSiteAdmin and section-specific reads in the detailed table | General, Bridge, Extensions, Packages, Integrations, Connected Apps, Mobile and Security views checked; most reads 200/201; custom domain and experimental settings failures below |
| [Recycle Bin](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/recyclebin) | getArchivedContentForUser | 200 for Workbooks, Projects, Data Sources and Flows categories; no restore/delete request replayed |

Scope is menu landing views plus the explicitly listed tabs/categories. It is **not** a recursive audit of every nested workbook, user, group, collection detail, admin report, filter combination, settings setup wizard or pagination branch. The separate Settings Authentication tab was not opened; auth/identity bootstrap reads were captured anyway. Generic/global support reads and content-thumbnail reads are included in the detailed table so they do not disappear from the endpoint accounting.

### Failures, compatibility and read-only boundaries

- **Data Labels is gated here.** All three label contracts returned HTTP 403 / `403157`; the checked error detail was `The Catalog feature is disabled.` Do not misreport this as a working labels feature or conclude that every Metadata GraphQL query is disabled: the earlier bounded Metadata queries worked with this same account. The observed error is more specific than a generic permission failure.
- **Custom-domain support:** `POST /services/rpc/custom_domains_service/getSiteCustomDomainSettings` returned HTTP 404 in both browser and script. This proves the captured request failed, not that every custom-domain API is absent from Tableau Cloud.
- **Experimental Settings:** `GET /api/exp/sites/{siteLuid}/settings?settings=...` returned HTTP 404 / `404003` for nine captured setting-key combinations, matching the browser. The sibling `/settings/metadata?sections=...` succeeded. Do not turn the failing field/value route into a supported feature merely because its metadata can be fetched.
- **Thumbnails:** one captured view-thumbnail resource returned 404; other resource instances under the same path pattern succeeded. A failed item is not proof the thumbnail route is unavailable globally.
- **GET header handling matters.** Search initially returned 403 when a replay inherited POST headers. Replaying the captured URL with the session cookies, matching XSRF header and method-appropriate GET headers returned 200. Preserve per-request headers; do not indiscriminately attach a POST origin/content type to every read.
- **HTTP 201 can represent these private reads.** The Analytics Extensions getter RPCs and feature-flag batch getter returned 201. Read classification came from their getter contracts/caller code, not the status or HTTP verb alone.
- **No explicit content/configuration mutations were replayed.** No Save, Create, Run, Cancel, Restore or Delete action was clicked. No SQL was edited, no flow outputs were run, and no project code was changed. Browser navigation itself emitted telemetry and automatic `getOrCreateSiteSAMLConfiguration` / `getOrCreateSiteOIDCConfigurationViewModel` requests. Those were observed but excluded from script replay; their internal initialization effects were not established. This is not a claim that ordinary app navigation emits zero internal writes.

The replay excluded event-service writes, unauthenticated event reporting, get-or-create configuration calls and any content/settings write commands. Security/settings getter responses were reduced to status, envelope keys and counts in memory; credential values and encryption material were not exported. Other third-party/static requests were outside the operational API replay.

Two POST read classifications needed explicit primary-source checks: [Get Labels](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref_metadata.htm#get_labels_on_assets) retrieves labels for `contentList`, while PUT is the setter; [Pulse App source](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/App-CDpgEKj3.js), UTF-16 offsets `253926` and `254233`, registers the feature-flag POST batch getter as an RTK **query**. [Pulse index source](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/index-CeckggxB.js), offsets `1905757`, `1174320` and `1174910`, supplies its POST path, key-only request serializer and value response decoder. The observed media type is `application/vnd.tableau.featureflagservice.v1.BatchGetVariationsByPostRequest+json`.

### Verified HTTP method/path patterns

Counts below are distinct captured URL/body combinations, not the number of network attempts (diagnostic retries are excluded). Query keys are observed, not complete schemas. Thumbnail cache-busting keys are shown as `{cacheBuster}`. RPC body fields are inside `params`; other POST fields are top-level. A missing body is appropriate for GET, while an empty RPC `params` object is a captured contract rather than an inferred default.

<details>
<summary>85 live-tested menu read patterns, including failures</summary>

| Method | Normalized path | Payload variants | Final HTTP statuses | Observed query keys | Observed body / params keys | Error codes |
| --- | --- | ---: | --- | --- | --- | --- |
| `POST` | `/api/-/featureflagservice/featureflags:batchGet` | 1 | 201 | None observed | `feature_flag_keys` | None observed |
| `GET` | `/api/-/integrations/siteIntegrations` | 1 | 200 | `siteLuid`, `type` | None observed | None observed |
| `GET` | `/api/-/pulse/alerts` | 1 | 200 | None observed | None observed | None observed |
| `GET` | `/api/-/pulse/datasources/{datasourceLuid}` | 1 | 200 | None observed | None observed | None observed |
| `GET` | `/api/-/pulse/definitions` | 2 | 200 | `exclude_metrics_without_followers`, `order_by`, `page_size`, `page_token`, `view` | None observed | None observed |
| `GET` | `/api/-/pulse/definitions/tags` | 1 | 200 | `page_size` | None observed | None observed |
| `GET` | `/api/-/pulse/entitlements` | 1 | 200 | None observed | None observed | None observed |
| `GET` | `/api/-/pulse/featureStatus` | 1 | 200 | `feature_names` | None observed | None observed |
| `GET` | `/api/-/pulse/metrics:followedMetricsGroups` | 1 | 200 | `group_by`, `sort_order` | None observed | None observed |
| `GET` | `/api/-/pulse/subscriptions` | 1 | 200 | `page_size`, `user_id` | None observed | None observed |
| `GET` | `/api/-/pulse/user/preferences` | 1 | 200 | None observed | None observed | None observed |
| `GET` | `/api/3.13/sites/{siteLuid}/personalSpace` | 1 | 200 | None observed | None observed | None observed |
| `GET` | `/api/3.16/sites/{siteLuid}/users/{userLuid}` | 2 | 200 | None observed | None observed | None observed |
| `GET` | `/api/3.16/sites/{siteLuid}/workbooks/{workbookLuid}` | 3 | 200 | None observed | None observed | None observed |
| `GET` | `/api/3.20/sites/{siteLuid}/labelValues` | 1 | 403 | None observed | None observed | `403157` |
| `GET` | `/api/3.22/sites/{siteLuid}/labelCategories` | 1 | 403 | None observed | None observed | `403157` |
| `POST` | `/api/3.22/sites/{siteLuid}/labels` | 1 | 403 | None observed | `contentList` | `403157` |
| `GET` | `/api/3.24/sites/{siteLuid}/gai/registration` | 1 | 200 | None observed | None observed | None observed |
| `GET` | `/api/3.9/sites/{siteLuid}/workbookdrafts` | 4 | 200 | `containerType`, `draftReferenceType` | None observed | None observed |
| `GET` | `/api/exp/sites/{siteLuid}/settings` | 9 | 404 | `settings` | None observed | `404003` |
| `GET` | `/api/exp/sites/{siteLuid}/settings/metadata` | 1 | 200 | `sections` | None observed | None observed |
| `GET` | `/collections/collections` | 1 | 200 | `max_items`, `sort`, `start_index` | None observed | None observed |
| `GET` | `/content-exploration/search` | 1 | 200 | `filter`, `limit`, `page` | None observed | None observed |
| `POST` | `/services/rpc/analyticsextensions/getAnalyticsExtensionsConnections` | 1 | 201 | None observed | None observed | None observed |
| `POST` | `/services/rpc/analyticsextensions/getAnalyticsExtensionsServerSettings` | 1 | 201 | None observed | None observed | None observed |
| `POST` | `/services/rpc/analyticsextensions/getAnalyticsExtensionsSiteSettings` | 1 | 201 | None observed | None observed | None observed |
| `POST` | `/services/rpc/custom_domains_service/getSiteCustomDomainSettings` | 1 | 404 | None observed | `site_luid` | `404` |
| `GET` | `/vizportal/api/rest/v1/flows/{flowId}/thumbnail` | 3 | 200 | `{cacheBuster}` | None observed | None observed |
| `GET` | `/vizportal/api/rest/v1/views/{viewId}/thumbnail` | 17 | 200, 404 | `{cacheBuster}` | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/actorVisibleResourceTypes` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/exploreFavoriteContentForUser` | 2 | 200 | None observed | `filter`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getAdminInsightsConfiguration` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllOIDCConfigurations` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllowedResourceActionsForActor` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllSAMLConfigurations` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllWorkbookTemplates` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getArchivedContentForUser` | 4 | 200 | None observed | `contentType`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobs` | 1 | 200 | None observed | `filter`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobStatistics` | 1 | 200 | None observed | `filter` | None observed |
| `POST` | `/vizportal/api/web/v1/getConnectedAppsOnSite` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getDataAlerts` | 2 | 200 | None observed | `filter`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getDestinationProjects` | 1 | 200 | None observed | `contentType`, `filter`, `order`, `page`, `sourceIds` | None observed |
| `POST` | `/vizportal/api/web/v1/getDetailedRecents` | 1 | 200 | None observed | `objectTypes`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getEdgePools` | 1 | 200 | None observed | `siteId` | None observed |
| `POST` | `/vizportal/api/web/v1/getExistingMaskedContentMigrationInfo` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getExtensionsServerSettings` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getExtensionsSiteSettings` | 1 | 200 | None observed | `path` | None observed |
| `POST` | `/vizportal/api/web/v1/getExtractEncryptionStats` | 1 | 200 | None observed | `id` | None observed |
| `POST` | `/vizportal/api/web/v1/getExtractTasks` | 2 | 200 | None observed | `filter`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getGroups` | 2 | 200 | None observed | `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getIpAllowList` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getLandingPageSiteMetadata` | 2 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getLanguages` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getMobileSecuritySettingsForServer` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getMobileSecuritySettingsForSite` | 1 | 200 | None observed | `siteId` | None observed |
| `POST` | `/vizportal/api/web/v1/getNotificationEnabledSettingsForSite` | 1 | 200 | None observed | `siteId` | None observed |
| `POST` | `/vizportal/api/web/v1/getOAuthClients` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getOAuthCredentials` | 1 | 200 | None observed | `filter`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getPrivateConnections` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getProjects` | 1 | 200 | None observed | `filter`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getRecommendations` | 1 | 200 | None observed | `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getRunFlowTasks` | 2 | 200 | None observed | `filter`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getServerSettingsUnauthenticated` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getServerWelcomeChannelInfo` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSessionInfo` | 2 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSharedWithMe` | 1 | 200 | None observed | `filter`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteBridgeSettingsForSiteAdmin` | 1 | 200 | None observed | `id` | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteCEPPStatus` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteEncryptionDataKey` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteEncryptionKey` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteLicensingConsumptionInfo` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteRemoteAgentsConnectionStatus` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSitesAndTenantsAcrossAllPods` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteSettingsForSiteAdmin` | 1 | 200 | None observed | `id` | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteUsers` | 10 | 200 | None observed | `filter`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteUsersWithToken` | 1 | 200 | None observed | `order`, `pageWithToken` | None observed |
| `POST` | `/vizportal/api/web/v1/getSubscriptions` | 2 | 200 | None observed | `filter`, `order`, `page` | None observed |
| `POST` | `/vizportal/api/web/v1/getSystemBannersForUser` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getTrials` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getUsers` | 1 | 200 | None observed | `filter`, `order`, `page`, `statFields` | None observed |
| `POST` | `/vizportal/api/web/v1/getUserSelectableTimeZones` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getWorkbooks` | 1 | 200 | None observed | `filter`, `order`, `page`, `statFields` | None observed |
| `POST` | `/vizportal/api/web/v1/hasSiteLicensingConsumptionInfo` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/hasUnseenNotifications` | 1 | 200 | None observed | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/isMfaEnforcedOnThisSite` | 1 | 200 | None observed | None observed | None observed |

</details>

### Sanitized captured request contracts

The following request/query shapes preserve the recorded variants, including Recycle Bin content-type selectors and Settings key combinations. Values representing user/site/resource IDs or tokens are placeholders. **These are not executable credentials or complete client schemas.** Substitute current identifiers from a freshly authorized session. Do not send the redaction strings to the service verbatim.

<details>
<summary>Request query/body variants for the 85 tested patterns</summary>

#### GET /api/-/integrations/siteIntegrations

```json
[
  {
    "query": [
      {
        "key": "siteLuid",
        "value": "{resourceLuid}"
      },
      {
        "key": "type",
        "value": "SLACK"
      }
    ]
  }
]
```

#### GET /api/-/pulse/alerts

No body or query fields were observed.

#### GET /api/-/pulse/datasources/{datasourceLuid}

No body or query fields were observed.

#### GET /api/-/pulse/definitions

```json
[
  {
    "query": [
      {
        "key": "view",
        "value": "DEFINITION_VIEW_UNSPECIFIED"
      },
      {
        "key": "page_size",
        "value": "1"
      },
      {
        "key": "exclude_metrics_without_followers",
        "value": "true"
      }
    ]
  },
  {
    "query": [
      {
        "key": "page_token",
        "value": "<redacted>"
      },
      {
        "key": "view",
        "value": "DEFINITION_VIEW_DEFAULT"
      },
      {
        "key": "order_by",
        "value": "name:asc"
      },
      {
        "key": "page_size",
        "value": "20"
      },
      {
        "key": "exclude_metrics_without_followers",
        "value": "true"
      }
    ]
  }
]
```

#### GET /api/-/pulse/definitions/tags

```json
[
  {
    "query": [
      {
        "key": "page_size",
        "value": "1000"
      }
    ]
  }
]
```

#### GET /api/-/pulse/entitlements

No body or query fields were observed.

#### GET /api/-/pulse/featureStatus

```json
[
  {
    "query": [
      {
        "key": "feature_names",
        "value": "FEATURE_NAME_DISCOVER"
      }
    ]
  }
]
```

#### GET /api/-/pulse/metrics:followedMetricsGroups

```json
[
  {
    "query": [
      {
        "key": "sort_order",
        "value": "SORT_ORDER_ASCENDING"
      },
      {
        "key": "group_by",
        "value": "GROUP_BY_DATASOURCE_LABEL"
      }
    ]
  }
]
```

#### GET /api/-/pulse/subscriptions

```json
[
  {
    "query": [
      {
        "key": "page_size",
        "value": "1000"
      },
      {
        "key": "user_id",
        "value": "{resourceLuid}"
      }
    ]
  }
]
```

#### GET /api/-/pulse/user/preferences

No body or query fields were observed.

#### GET /api/3.13/sites/{siteLuid}/personalSpace

No body or query fields were observed.

#### GET /api/3.16/sites/{siteLuid}/users/{userLuid}

No body or query fields were observed.

#### GET /api/3.16/sites/{siteLuid}/workbooks/{workbookLuid}

No body or query fields were observed.

#### GET /api/3.20/sites/{siteLuid}/labelValues

No body or query fields were observed.

#### GET /api/3.22/sites/{siteLuid}/labelCategories

No body or query fields were observed.

#### GET /api/3.24/sites/{siteLuid}/gai/registration

No body or query fields were observed.

#### GET /api/3.9/sites/{siteLuid}/workbookdrafts

```json
[
  {
    "query": [
      {
        "key": "draftReferenceType",
        "value": "PUBLISHED_WORKBOOK"
      }
    ]
  },
  {
    "query": [
      {
        "key": "containerType",
        "value": "PERSONAL_SPACE"
      }
    ]
  }
]
```

#### GET /api/exp/sites/{siteLuid}/settings

```json
[
  {
    "query": [
      {
        "key": "settings",
        "value": "collectionsEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "progressDialogEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "requestAccessForAIEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "namedSharingEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "groupSetsEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "commentingEnabled,commentingMentionsEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "dataAlertsEnabled"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "isRecycleBinEnabled,recycleBinContentLifespan"
      }
    ]
  },
  {
    "query": [
      {
        "key": "settings",
        "value": "subscriptionAndDDAEmailLinksEnabled"
      }
    ]
  }
]
```

#### GET /api/exp/sites/{siteLuid}/settings/metadata

```json
[
  {
    "query": [
      {
        "key": "sections",
        "value": "collections,recycleBin,namedSharingEnabled,dataAlertsEnabled,groupSetsEnabled,commenting,subscriptionAndDDAEmailLinksEnabled,progressDialog,requestAccessForAIEnabled"
      }
    ]
  }
]
```

#### GET /collections/collections

```json
[
  {
    "query": [
      {
        "key": "sort",
        "value": "name asc"
      },
      {
        "key": "start_index",
        "value": "0"
      },
      {
        "key": "max_items",
        "value": "100"
      }
    ]
  }
]
```

#### GET /content-exploration/search

```json
[
  {
    "query": [
      {
        "key": "page",
        "value": "0"
      },
      {
        "key": "limit",
        "value": "20"
      },
      {
        "key": "filter",
        "value": "type:in:[view,unifieddatasource,workbook,collection,project,flow,datarole,virtualconnection]"
      }
    ]
  }
]
```

#### GET /vizportal/api/rest/v1/flows/{flowId}/thumbnail

```json
[
  {
    "query": [
      {
        "key": "{cacheBuster}",
        "value": ""
      }
    ]
  }
]
```

#### GET /vizportal/api/rest/v1/views/{viewId}/thumbnail

```json
[
  {
    "query": [
      {
        "key": "{cacheBuster}",
        "value": ""
      }
    ]
  }
]
```

#### POST /api/-/featureflagservice/featureflags:batchGet

```json
[
  {
    "body": {
      "feature_flag_keys": [
        "NTBUE_AI_ENHANCED_LANGUAGE",
        "NTBUE_ALLOW_MSTEAMS_NOTIFICATIONS",
        "NTBUE_CURRENT_COMPLETE_PERIOD",
        "NTBUE_DARK_MODE",
        "NTBUE_Demo_Mode",
        "NTBUE_DISCOVER_STREAMING",
        "NTBUE_DISCOVER_TRY_IT",
        "NTBUE_ENABLE_GAI_ENTITLEMENT_CHECK",
        "NTBUE_GET_DATASOURCE_FIELD_VALUES_WITH_OPTIONAL_FILTER",
        "NTBUE_INSIGHT_DIMENSION_LINKS",
        "NTBUE_METRIC_DEFINITION_TAGS",
        "NTBUE_POINT_IN_TIME_METRICS",
        "NTBUE_RECOVERY_BANNER",
        "NTBUE_SKIP_ALERT_DEDUP",
        "NTBUE_USE_GET_FEATURE_STATUS"
      ]
    }
  }
]
```

#### POST /api/3.22/sites/{siteLuid}/labels

```json
[
  {
    "body": {
      "contentList": {
        "content": [
          {
            "id": "{resourceLuid}",
            "contentType": "datasource"
          }
        ]
      }
    }
  }
]
```

#### POST /services/rpc/analyticsextensions/getAnalyticsExtensionsConnections

```json
[
  {
    "body": {}
  }
]
```

#### POST /services/rpc/analyticsextensions/getAnalyticsExtensionsServerSettings

```json
[
  {
    "body": {}
  }
]
```

#### POST /services/rpc/analyticsextensions/getAnalyticsExtensionsSiteSettings

```json
[
  {
    "body": {}
  }
]
```

#### POST /services/rpc/custom_domains_service/getSiteCustomDomainSettings

```json
[
  {
    "body": {
      "site_luid": "{resourceLuid}"
    }
  }
]
```

#### POST /vizportal/api/web/v1/actorVisibleResourceTypes

```json
[
  {
    "body": {
      "method": "actorVisibleResourceTypes",
      "params": null
    }
  }
]
```

#### POST /vizportal/api/web/v1/exploreFavoriteContentForUser

```json
[
  {
    "body": {
      "method": "exploreFavoriteContentForUser",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "in",
              "field": "contentType",
              "values": [
                "project",
                "workbook",
                "datasource",
                "view",
                "flow",
                "collection"
              ]
            }
          ]
        },
        "order": [
          {
            "field": "position",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  },
  {
    "body": {
      "method": "exploreFavoriteContentForUser",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "in",
              "field": "contentType",
              "values": [
                "project",
                "workbook",
                "datasource",
                "view",
                "flow",
                "collection"
              ]
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 1000
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getAdminInsightsConfiguration

```json
[
  {
    "body": {
      "method": "getAdminInsightsConfiguration",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getAllOIDCConfigurations

```json
[
  {
    "body": {
      "method": "getAllOIDCConfigurations",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getAllowedResourceActionsForActor

```json
[
  {
    "body": {
      "method": "getAllowedResourceActionsForActor",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getAllSAMLConfigurations

```json
[
  {
    "body": {
      "method": "getAllSAMLConfigurations",
      "params": null
    }
  }
]
```

#### POST /vizportal/api/web/v1/getAllWorkbookTemplates

```json
[
  {
    "body": {
      "method": "getAllWorkbookTemplates",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getArchivedContentForUser

```json
[
  {
    "body": {
      "method": "getArchivedContentForUser",
      "params": {
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        },
        "contentType": "workbook"
      }
    }
  },
  {
    "body": {
      "method": "getArchivedContentForUser",
      "params": {
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        },
        "contentType": "project"
      }
    }
  },
  {
    "body": {
      "method": "getArchivedContentForUser",
      "params": {
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        },
        "contentType": "datasource"
      }
    }
  },
  {
    "body": {
      "method": "getArchivedContentForUser",
      "params": {
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        },
        "contentType": "flow"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getBackgroundJobs

```json
[
  {
    "body": {
      "method": "getBackgroundJobs",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "in",
              "field": "taskType",
              "values": [
                "Extract",
                "Flow",
                "Subscription",
                "Encryption",
                "Bridge"
              ]
            },
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "order": [
          {
            "field": "jobRequestedTime",
            "ascending": false
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getBackgroundJobStatistics

```json
[
  {
    "body": {
      "method": "getBackgroundJobStatistics",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getConnectedAppsOnSite

```json
[
  {
    "body": {
      "method": "getConnectedAppsOnSite",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getDataAlerts

```json
[
  {
    "body": {
      "method": "getDataAlerts",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getDataAlerts",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "order": [
          {
            "field": "title",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getDestinationProjects

```json
[
  {
    "body": {
      "method": "getDestinationProjects",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "matches",
              "value": ""
            }
          ]
        },
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 1000
        },
        "contentType": "project",
        "sourceIds": []
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getDetailedRecents

```json
[
  {
    "body": {
      "method": "getDetailedRecents",
      "params": {
        "order": [
          {
            "field": "lastAccessedAt",
            "ascending": false
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        },
        "objectTypes": [
          "view",
          "flow"
        ]
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getEdgePools

```json
[
  {
    "body": {
      "method": "getEdgePools",
      "params": {
        "siteId": "{resourceId}"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getExistingMaskedContentMigrationInfo

```json
[
  {
    "body": {
      "method": "getExistingMaskedContentMigrationInfo",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getExtensionsServerSettings

```json
[
  {
    "body": {
      "method": "getExtensionsServerSettings",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getExtensionsSiteSettings

```json
[
  {
    "body": {
      "method": "getExtensionsSiteSettings",
      "params": {
        "path": ""
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getExtractEncryptionStats

```json
[
  {
    "body": {
      "method": "getExtractEncryptionStats",
      "params": {
        "id": "{resourceId}"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getExtractTasks

```json
[
  {
    "body": {
      "method": "getExtractTasks",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getExtractTasks",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "order": [
          {
            "field": "targetName",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getGroups

```json
[
  {
    "body": {
      "method": "getGroups",
      "params": {
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  },
  {
    "body": {
      "method": "getGroups",
      "params": {
        "page": {
          "startIndex": 0,
          "maxItems": 600
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getIpAllowList

```json
[
  {
    "body": {
      "method": "getIpAllowList",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getLandingPageSiteMetadata

```json
[
  {
    "body": {
      "method": "getLandingPageSiteMetadata"
    }
  },
  {
    "body": {
      "method": "getLandingPageSiteMetadata",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getLanguages

```json
[
  {
    "body": {
      "method": "getLanguages",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getMobileSecuritySettingsForServer

```json
[
  {
    "body": {
      "method": "getMobileSecuritySettingsForServer",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getMobileSecuritySettingsForSite

```json
[
  {
    "body": {
      "method": "getMobileSecuritySettingsForSite",
      "params": {
        "siteId": "{resourceId}"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getNotificationEnabledSettingsForSite

```json
[
  {
    "body": {
      "method": "getNotificationEnabledSettingsForSite",
      "params": {
        "siteId": "{resourceId}"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getOAuthClients

```json
[
  {
    "body": {
      "method": "getOAuthClients",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getOAuthCredentials

```json
[
  {
    "body": {
      "method": "getOAuthCredentials",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "type",
              "value": "salesforce"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 1000
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getPrivateConnections

```json
[
  {
    "body": {
      "method": "getPrivateConnections",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getProjects

```json
[
  {
    "body": {
      "method": "getProjects",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "topLevelProject",
              "value": true
            }
          ]
        },
        "order": [
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getRecommendations

```json
[
  {
    "body": {
      "method": "getRecommendations",
      "params": {
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getRunFlowTasks

```json
[
  {
    "body": {
      "method": "getRunFlowTasks",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            },
            {
              "operator": "eq",
              "field": "taskType",
              "value": "FlowTask"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getRunFlowTasks",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            },
            {
              "operator": "eq",
              "field": "taskType",
              "value": "LinkedTask"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getServerSettingsUnauthenticated

```json
[
  {
    "body": {
      "method": "getServerSettingsUnauthenticated",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getServerWelcomeChannelInfo

```json
[
  {
    "body": {
      "method": "getServerWelcomeChannelInfo",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSessionInfo

```json
[
  {
    "body": {
      "method": "getSessionInfo"
    }
  },
  {
    "body": {
      "method": "getSessionInfo",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSharedWithMe

```json
[
  {
    "body": {
      "method": "getSharedWithMe",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "in",
              "field": "contentType",
              "values": [
                "project",
                "workbook",
                "datasource",
                "view",
                "flow",
                "collection"
              ]
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteBridgeSettingsForSiteAdmin

```json
[
  {
    "body": {
      "method": "getSiteBridgeSettingsForSiteAdmin",
      "params": {
        "id": "{resourceId}"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteCEPPStatus

```json
[
  {
    "body": {
      "method": "getSiteCEPPStatus",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteEncryptionDataKey

```json
[
  {
    "body": {
      "method": "getSiteEncryptionDataKey",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteEncryptionKey

```json
[
  {
    "body": {
      "method": "getSiteEncryptionKey",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteLicensingConsumptionInfo

```json
[
  {
    "body": {
      "method": "getSiteLicensingConsumptionInfo",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteRemoteAgentsConnectionStatus

```json
[
  {
    "body": {
      "method": "getSiteRemoteAgentsConnectionStatus",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSitesAndTenantsAcrossAllPods

```json
[
  {
    "body": {
      "method": "getSitesAndTenantsAcrossAllPods",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteSettingsForSiteAdmin

```json
[
  {
    "body": {
      "method": "getSiteSettingsForSiteAdmin",
      "params": {
        "id": "{resourceId}"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteUsers

```json
[
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "ServerAdministrator"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "SiteAdministratorCreator"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "SiteAdministratorExplorer"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "SupportUser"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "Creator"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "ExplorerCanPublish"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "Explorer"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "Viewer"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteRole",
              "value": "Unlicensed"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSiteUsers",
      "params": {
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSiteUsersWithToken

```json
[
  {
    "body": {
      "method": "getSiteUsersWithToken",
      "params": {
        "order": [
          {
            "field": "displayName",
            "ascending": true
          }
        ],
        "pageWithToken": "<redacted>"
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSubscriptions

```json
[
  {
    "body": {
      "method": "getSubscriptions",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "page": {
          "startIndex": 0,
          "maxItems": 0
        }
      }
    }
  },
  {
    "body": {
      "method": "getSubscriptions",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "siteId",
              "value": "{resourceId}"
            }
          ]
        },
        "order": [
          {
            "field": "subject",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        }
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getSystemBannersForUser

```json
[
  {
    "body": {
      "method": "getSystemBannersForUser",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getTrials

```json
[
  {
    "body": {
      "method": "getTrials",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getUsers

```json
[
  {
    "body": {
      "method": "getUsers",
      "params": {
        "page": {
          "startIndex": 0,
          "maxItems": 1
        },
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "in",
              "field": "luid",
              "values": [
                "{resourceLuid}"
              ]
            }
          ]
        },
        "order": [],
        "statFields": []
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/getUserSelectableTimeZones

```json
[
  {
    "body": {
      "method": "getUserSelectableTimeZones",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/getWorkbooks

```json
[
  {
    "body": {
      "method": "getWorkbooks",
      "params": {
        "filter": {
          "operator": "and",
          "clauses": [
            {
              "operator": "eq",
              "field": "ownerId",
              "value": "{resourceId}"
            },
            {
              "operator": "eq",
              "field": "containerType",
              "value": "PERSONAL_SPACE"
            }
          ]
        },
        "order": [
          {
            "field": "hitsTotal",
            "ascending": false
          },
          {
            "field": "name",
            "ascending": true
          }
        ],
        "page": {
          "startIndex": 0,
          "maxItems": 100
        },
        "statFields": [
          "hitsTotal",
          "favoritesTotal",
          "hitsLastOneMonthTotal",
          "hitsLastThreeMonthsTotal",
          "hitsLastTwelveMonthsTotal",
          "subscriptionsTotal"
        ]
      }
    }
  }
]
```

#### POST /vizportal/api/web/v1/hasSiteLicensingConsumptionInfo

```json
[
  {
    "body": {
      "method": "hasSiteLicensingConsumptionInfo",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/hasUnseenNotifications

```json
[
  {
    "body": {
      "method": "hasUnseenNotifications",
      "params": {}
    }
  }
]
```

#### POST /vizportal/api/web/v1/isMfaEnforcedOnThisSite

```json
[
  {
    "body": {
      "method": "isMfaEnforcedOnThisSite",
      "params": {}
    }
  }
]
```

</details>

### Additional source fingerprints

The Pulse assets below were fetched without authentication from exact browser-observed URLs to classify its private read contracts. They supplement the five original bundles.

| Source | Bytes | SHA-256 |
| --- | ---: | --- |
| [pulse-App-CDpgEKj3.js](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/App-CDpgEKj3.js) | 2672383 | `a61ef2d4a26525a9d037719b6f4cbe876ed283672e7cefe4e5dfc92f5a92d11d` |
| [pulse-index-CeckggxB.js](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/index-CeckggxB.js) | 2664123 | `b54ac1f3309abfe9d92495747d3e3fb10045df71d662a6726f86502a148e50b4` |
| [pulse-rtkQueryObserver-CG0eQgkY.js](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/rtkQueryObserver-CG0eQgkY.js) | 1195055 | `2b140a87963d2a0c5ce6f4fe36b0dcc44741ea3002c279cd06c1816194d22226` |
| [pulse-store-BpYVlv09.js](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/store-BpYVlv09.js) | 2706 | `e51fc24fc71d3d31acfdc59898379c45c3890148670aa993894c1c726ef8e05f` |

## Nested detail audit and remaining read checks

This extends the menu audit with **58 browser navigation/action checkpoints**, including closing read dialogs, across the nested views below. It does not count them as 58 distinct endpoint families. Browser capture contained **955 requests**; scripts replayed **265 distinct captured read URL/body combinations across 147 normalized method/path patterns**. Of those patterns, **84 were not present in the preceding menu replay** and 63 overlapped. These counts are not additive to the earlier 138 requests/85 patterns.

Captured-read outcomes: **230 HTTP 200, 6 HTTP 201, 9 HTTP 403, 19 HTTP 404 and 1 HTTP 410**. Additional targeted checks—VDS, Metadata GraphQL, representative recent/recommended child reads, bounded revision lists and flow-history validation—are recorded separately, outside the 265 captured-read count. Both HTTP status and error envelopes matter. None of the captured RPC summaries had a non-empty `result.errors`; a targeted history call did, and is recorded as failed below despite HTTP 200.

Evidence snapshot: `2026-12-16T03:20:07.471Z` UTC. Durable summaries and sanitized payloads are below; temporary sanitized evidence is `/tmp/tableau-endpoint-research-d7z3z5x0/nested-verification.json`. Raw HAR bodies, user identities, SQL text, result row values, credential material and session values were not saved in this document.


### Coverage by menu and detail family

| Menu / family | Nested reads checked | Limit or blocked branch |
| --- | --- | --- |
| Home | Shared typed detail routes were verified through a published view and workbook; Home remains a composition of the earlier lists. | Representative detail templates, not every Home card. |
| Favorites | Fresh favorite-content list returned 0. | No child to inspect; nothing was added to manufacture a fixture. |
| Recents | Fresh list returned 12 view records; first selected view detail returned 200. | Only a representative child was checked. |
| Shared with Me | Fresh list returned 0 shared content records. | No child available; no sharing change performed. |
| Recommendations | Fresh list returned 12 view records; first selected view detail returned 200. | No hide, unhide or model-training action. |
| Personal Space | Prior default personal-space workbook list was empty. User-profile content was checked separately. | User-profile Content is not Personal Space; other personal-space content-type branches are not established by that empty workbook list. |
| Collections | All, My Collections, existing collection metadata and its item list. | My Collections was empty; the accessible collection came from All. No collection edit or item add/remove. |
| Explore / project and content details | Project detail/ancestors/actions; default permission grids for Projects, Workbooks, Data Sources and Flows; workbook Views, Data Sources, Custom Views, Subscriptions, revisions; published datasource connections, connected workbooks, dependent datasources and Lineage; flow Overview, Connections and Scheduled Tasks; published view metadata and native viewer. | Workbook and datasource/flow version lists were read; no restore, authoring or publish. Native viewer state is separate from script-verified metadata. |
| Pulse | Definition, effective permission check, metric list/detail, insight view, follower counts, datasource options; BAN, exploration, breakdown, measurement periods and field options replayed. | Five POST queries returned 201 and no error signals in the inspected nested envelopes. Definitions/metrics were not created, cloned, edited or followed. |
| Users | Own profile Content, Alerts, Custom Views, Subscriptions, Collections, Recycle Bin, Settings and Packages; associated user/security metadata reads. | Profile-specific lists succeeded where enabled; experimental package/extension reads returned feature-disabled 403s. No profile, token or credential changes. |
| Groups | Existing All Users group detail and member list; group membership data. | No add/remove member or group edit. |
| Jobs | Existing completed job details via getBackgroundJobExtendedInfo. | No retry/cancel/run. Job logs and connector details were not exported. |
| Tasks | Captured getRunFlowTasks with positive maxItems returned 0 task rows; flow Scheduled Tasks also had no child record. | This upgrades the earlier count-only probe to a genuine empty row-list read. getTaskDetails remains unverified without an existing task LUID. |
| Data Labels | Repeated supporting label reads were gated with 403157. | Feature disabled; nested label-management pages not made accessible through configuration changes. |
| Site Status | All seven visible Analysis report routes entered; scripts read their GET HTML wrappers. | Private VizQL start/bootstrap/session-command POSTs were observed, not replayed; report dataset extraction is not established by HTML success. |
| Settings | Authentication view and supporting read contracts; prior General/section reads retained. | Automatic get-or-create bootstrap calls remained excluded from script replay; no authentication or security setting was saved. |
| Recycle Bin | Own-profile archive listing, site archive view, Owner filter options via getArchivedFieldValues. | Deleted content was not restored to open it. No generic archived-item detail contract was proven; list/filter metadata is verified. |

### Newly established data and metadata capabilities

| Script read | Result | Meaning and limit |
| --- | --- | --- |
| `getFlowOutputStepRuns` targeted history probe | HTTP 200 with `result.errors: [{code: 280022}]` | **Failed read contract**, not verified history rows. Adding the source-defined startedAt descending order returned the same 280022 error. Its meaning is absent from the available first-party error enum; no license/permission cause is inferred. The captured Overview last-run getter succeeded. |
| `getFlowVersions`, `getDatasourceVersions` | HTTP 200; 5 versions returned for each bounded list | Same list-envelope pattern as captured workbook history, with flowId/datasourceId selection filters. Revision restoration was not called. |
| `POST /api/metadata/graphql`: bounded custom-SQL metadata | HTTP 200; one CustomSQLTable node with nonempty query text | SQL text could be read through Metadata, not only from a Prep archive. The text was not persisted; this is not SQL execution or editing. |
| `POST /api/metadata/graphql`: selected datasource lineage | HTTP 200; one datasource, 3 upstream tables, 1 downstream workbook; table column counts 16, 64, 16 | ID/relationship/column-metadata selections worked. Counts concern this target only; Catalog UI feature gating can differ. |
| `POST /api/v1/vizql-data-service/query-datasource` | HTTP 200; one aggregate result row | A COUNT field with `options.rowLimit: 1` tested actual data reading. No grouping dimensions, raw business rows or result count value were exported. This does not establish unrestricted or arbitrary SQL querying. |
| `POST /api/v1/vizql-data-service/read-metadata` | HTTP 200; 66 field metadata records for the selected published datasource | Browser-session cookie/XSRF transport worked here; no separate REST sign-in token was created. Names and returned metadata values are omitted. |

The VDS and GraphQL requests used the current session cookies, matching XSRF header, JSON content type and JSON Accept header. These are first-party observations for the tested datasource/account, not a new general authentication guarantee. Supported Tableau documentation still describes its REST credentials-token integration. Current VDS schemas include `QueryDatasourceOptions.rowLimit`; do not put that option into the unrelated `QueryOptions` schema. [Pinned VDS schema](https://github.com/tableau/VizQL-Data-Service/blob/a739ce90dcee59c134aac531f3aa8d978d829eea/VizQLDataServiceOpenAPISchema.json), [VDS configuration](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_configuration.html).

<details>
<summary>Sanitized supplemental request recipes</summary>

**vdsMetadata**

```json
{
  "datasource": {
    "datasourceLuid": "{datasourceLuid}"
  }
}
```

**vdsQuery**

```json
{
  "datasource": {
    "datasourceLuid": "{datasourceLuid}"
  },
  "query": {
    "fields": [
      {
        "fieldCaption": "{captionFromReadMetadata}",
        "function": "COUNT",
        "fieldAlias": "jala_read_probe_count"
      }
    ]
  },
  "options": {
    "rowLimit": 1
  }
}
```

**lineage**

```json
{
  "query": "query JalaLineageProbe($luid: String!) { publishedDatasources(filter: {luid: $luid}) { id upstreamTables { id __typename columns { id } } downstreamWorkbooks { id } } }",
  "variables": {
    "luid": "{datasourceLuid}"
  }
}
```

**customSqlMetadata**

```json
{
  "query": "query JalaCustomSqlProbe { customSQLTablesConnection(first: 1) { nodes { id query } pageInfo { hasNextPage } } }"
}
```

**flowHistory**

```json
{
  "method": "getFlowOutputStepRuns",
  "params": {
    "filter": {
      "operator": "and",
      "clauses": [
        {
          "operator": "eq",
          "field": "flowId",
          "value": "{resourceId}"
        }
      ]
    },
    "page": {
      "startIndex": 0,
      "maxItems": 5
    }
  }
}
```

**flowHistoryOrdered**

```json
{
  "method": "getFlowOutputStepRuns",
  "params": {
    "filter": {
      "operator": "and",
      "clauses": [
        {
          "operator": "eq",
          "field": "flowId",
          "value": "{resourceId}"
        }
      ]
    },
    "page": {
      "startIndex": 0,
      "maxItems": 5
    },
    "order": [
      {
        "field": "startedAt",
        "ascending": false
      }
    ]
  }
}
```

The revision reads cloned the captured workbook-history envelope, replaced its selected-content filter with `flowId eq {flowNumericId}` or `datasourceId eq {datasourceNumericId}`, and reduced `page.maxItems` to 5. Preserve the captured order specification. Generic `getView` used `{id: <numeric view ID>}` from each current recent/recommended list. No LUID/numeric-ID substitution was assumed.

</details>

### Detail errors and unresolved viewer transport

- Label support still returned feature-disabled 403s. Experimental user Packages, Extensions and package REST allowlist also returned **403157**; their detail was the untranslated key `errors.feature_disabled.detail`. These should not be marketed as available read features here.
- Workbook draft lookup by reference returned 404; that does not establish a missing workbook or warrant creating a draft. Several individual thumbnails also returned 404, alongside successful resources under the same pattern.
- The custom-domain RPC and experimental setting-value route retained their earlier 404 behavior.
- A GET for a viewer temporary-layout URL returned **410** after navigation cleared its session. It is an ephemeral resource, not a stable data-download API.
- Native navigation automatically emitted viewed/recently-viewed tracking, telemetry, session refresh, viewer session start/bootstrap/clear and configuration get-or-create calls. Scripts excluded those operations. No Save/Create/Run/Cancel/Restore/Delete/authoring action was clicked or replayed; no project code, saved SQL, workbook, flow output, access policy or credential was intentionally changed.
- Seven Site Status report wrappers returned HTML to scripts. Some native viewer requests were canceled during navigation (`browserStatus: 0`), while the final report and published view bootstrap completed in the browser. Neither HTML status nor native success is a script proof for private VizQL command bodies.

The [official VizQL process description](https://help.tableau.com/current/server/en-us/server_process_vizql-server.htm) covers rendering/query execution, not exact private `/startSession/...`, `/bootstrapSession/sessions/{sessionId}`, clear or tabdoc command contracts. Those **18 observed POST path patterns remain browser-observed, script-unverified** in this audit. Export/data/interaction commands also remain unverified. They are retained as explicit remaining work rather than guessed or blindly replayed.

<details>
<summary>Observed viewer POST patterns excluded from replay</summary>

| Method | Path pattern | Script status |
| --- | --- | --- |
| `POST` | `/vizql/t/{siteContentUrl}/w/dqw_audit_dashboard_site/v/AuditDqwDashboard/bootstrapSession/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/dqw_audit_dashboard_site/v/AuditDqwDashboard/clear/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/tabbed_site_views/v/BackgroundTasksforExtracts/bootstrapSession/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/tabbed_site_views/v/BackgroundTasksforExtracts/clear/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/tabbed_site_views/v/BridgeTasksforExtracts/bootstrapSession/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/tabbed_site_views/v/BridgeTasksforExtracts/clear/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/tabbed_site_views/v/LoginBasedLicenseUsage/bootstrapSession/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/tabbed_site_views/v/LoginBasedLicenseUsage/clear/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/{workbookName}/v/{viewName}/bootstrapSession/sessions/{sessionId}` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/{workbookName}/v/{viewName}/sessions/{sessionId}/commands/tabdoc/notify-first-client-render-occurred` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/t/{siteContentUrl}/w/{workbookName}/v/{viewName}/startSession/viewing` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/dqw_audit_dashboard_site/v/AuditDqwDashboard/startSession/showAdminView` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/tabbed_site_views/v/BackgroundTasksforExtracts/startSession/showAdminView` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/tabbed_site_views/v/BackgroundTasksforNonExtracts/startSession/showAdminView` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/tabbed_site_views/v/BridgeTasksforExtracts/startSession/showAdminView` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/tabbed_site_views/v/LoginBasedLicenseUsage/startSession/showAdminView` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/tabbed_site_views/v/PerformanceofFlowRuns/startSession/showAdminView` | Not replayed; viewer contract unclassified |
| `POST` | `/vizql/w/tabbed_site_views/v/TraffictoBridgeconnectedDatasources/startSession/showAdminView` | Not replayed; viewer contract unclassified |

</details>

### Pulse read classification and source proof

The new insight/period/options POSTs were replayed only after their read/query role was traced in first-party code. They can execute datasource queries and use transient caches; they do not contain saved metric/definition setters. The nested response scan found no nonempty error/error-code signals in the five tested responses. [Official Pulse read methods](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref_pulse.htm), [query bundle](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/rtkQueryObserver-CG0eQgkY.js), [generated client](https://prod-apsoutheast-a.online.tableau.com/pulse/assets/index-CeckggxB.js).

| POST suffix | Query registration / caller, UTF-16 offsets in query bundle |
| --- | --- |
| `/datasources/{datasourceLuid}:getDatasourceFieldOptions` | Aggregation query `1156878`, time-group query `1157161`; purpose-specific callers `1155371`, `1155740` |
| `/insights/ban` | RTK query `1189302`; caller `1181627` |
| `/insights/breakdown` | RTK query `1189437`; caller `1187477` |
| `/insights/exploration` | RTK query `1189509`; caller `1187851` |
| `/measurementPeriods` | RTK query `1190291`; caller `1187295` |

Fingerprints are the Pulse query bundle `2b140a87963d2a0c5ce6f4fe36b0dcc44741ea3002c279cd06c1816194d22226` and generated client `b54ac1f3309abfe9d92495747d3e3fb10045df71d662a6726f86502a148e50b4`, already listed in the preceding audit. Source contracts for generic detail IDs, permissions wrappers and list filters were traced in the [VizPortal bundle](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6): generic detail module `562626` offset `3096788`, permissions module `592711` offsets `3507839`/`3508347`, job detail module `339421` offset `390375`, archive filter module `242715` offset `3826672`. HTTP method names alone were not used to infer write safety.

### Captured nested read patterns and payloads

The table includes both new patterns and contextual rechecks. Query/body counts retain distinct resource instances and filter variants, with IDs redacted in the displayed contracts. VDS, GraphQL and targeted history/version supplements above are outside this table's 265-payload count.

<details>
<summary>147 captured read patterns, 265 URL/body variants</summary>

| Method | Path pattern | Captured variants | HTTP statuses | Query keys | Body / params keys |
| --- | --- | ---: | --- | --- | --- |
| `POST` | `/api/-/featureflagservice/featureflags:batchGet` | 1 | 201 | None observed | `feature_flag_keys` |
| `GET` | `/api/-/pulse/alerts` | 1 | 200 | None observed | None observed |
| `GET` | `/api/-/pulse/datasources/{datasourceLuid}` | 1 | 200 | None observed | None observed |
| `POST` | `/api/-/pulse/datasources/{datasourceLuid}:getDatasourceFieldOptions` | 1 | 201 | None observed | `datasource_id`, `field_id`, `field_purpose` |
| `GET` | `/api/-/pulse/definitions` | 2 | 200 | `exclude_metrics_without_followers`, `order_by`, `page_size`, `page_token`, `view` | None observed |
| `GET` | `/api/-/pulse/definitions/tags` | 1 | 200 | `page_size` | None observed |
| `GET` | `/api/-/pulse/definitions/{definitionLuid}` | 2 | 200 | `view` | None observed |
| `GET` | `/api/-/pulse/definitions/{definitionLuid}/metrics` | 1 | 200 | `exclude_metrics_without_followers`, `page_size` | None observed |
| `GET` | `/api/-/pulse/definitions/{definitionLuid}/permissions:hasEffectivePermissions` | 1 | 200 | `permissions` | None observed |
| `GET` | `/api/-/pulse/entitlements` | 1 | 200 | None observed | None observed |
| `GET` | `/api/-/pulse/featureStatus` | 1 | 200 | `feature_names` | None observed |
| `POST` | `/api/-/pulse/insights/ban` | 1 | 201 | None observed | `bundle_request` |
| `POST` | `/api/-/pulse/insights/breakdown` | 1 | 201 | None observed | `bundle_request` |
| `POST` | `/api/-/pulse/insights/exploration` | 1 | 201 | None observed | `bundle_request` |
| `POST` | `/api/-/pulse/measurementPeriods` | 1 | 201 | None observed | `input`, `options` |
| `GET` | `/api/-/pulse/metrics/{metricLuid}` | 1 | 200 | None observed | None observed |
| `GET` | `/api/-/pulse/metrics:followedMetricsGroups` | 1 | 200 | `group_by`, `sort_order` | None observed |
| `GET` | `/api/-/pulse/subscriptions` | 2 | 200 | `metric_id`, `page_size`, `user_id` | None observed |
| `GET` | `/api/-/pulse/subscriptions:batchGetMetricFollowerCounts` | 1 | 200 | `metric_ids` | None observed |
| `GET` | `/api/-/pulse/user/preferences` | 1 | 200 | None observed | None observed |
| `GET` | `/api/3.13/sites/{siteLuid}/locations/datasource/b6f0c30f-0ac1-4540-85b9-4f3579337ab1` | 1 | 200 | None observed | None observed |
| `GET` | `/api/3.13/sites/{siteLuid}/locations/workbook/40532721-98a8-47a1-a00c-041188aeacc8` | 1 | 200 | None observed | None observed |
| `GET` | `/api/3.13/sites/{siteLuid}/locations/workbook/f87ac6d0-1a6b-4cc7-ac5f-b6fbb965e893` | 1 | 200 | None observed | None observed |
| `POST` | `/api/3.16/sites/{siteLuid}/labels` | 3 | 403 | None observed | `contentList` |
| `GET` | `/api/3.16/sites/{siteLuid}/users/{userLuid}` | 2 | 200 | None observed | None observed |
| `GET` | `/api/3.16/sites/{siteLuid}/workbooks/{workbookLuid}` | 3 | 200 | None observed | None observed |
| `GET` | `/api/3.20/sites/{siteLuid}/labelValues` | 1 | 403 | None observed | None observed |
| `GET` | `/api/3.22/sites/{siteLuid}/labelCategories` | 1 | 403 | None observed | None observed |
| `POST` | `/api/3.22/sites/{siteLuid}/labels` | 1 | 403 | None observed | `contentList` |
| `GET` | `/api/3.24/sites/{siteLuid}/gai/registration` | 1 | 200 | None observed | None observed |
| `GET` | `/api/3.26/sites/{siteLuid}/scimConfigurations` | 1 | 200 | None observed | None observed |
| `GET` | `/api/3.9/sites/{siteLuid}/workbookdrafts` | 4 | 200 | `containerLuid`, `draftReferenceType` | None observed |
| `GET` | `/api/3.9/sites/{siteLuid}/workbookdrafts/count` | 1 | 200 | None observed | None observed |
| `GET` | `/api/3.9/sites/{siteLuid}/workbookdrafts/findDraftByReferenceId/{referenceLuid}` | 1 | 404 | None observed | None observed |
| `GET` | `/api/exp/sites/{siteLuid}/extensions` | 1 | 403 | `type` | None observed |
| `GET` | `/api/exp/sites/{siteLuid}/packages` | 1 | 403 | None observed | None observed |
| `GET` | `/api/exp/sites/{siteLuid}/packages/rest-allowlist` | 1 | 403 | None observed | None observed |
| `GET` | `/api/exp/sites/{siteLuid}/settings` | 9 | 404 | `settings` | None observed |
| `GET` | `/api/exp/sites/{siteLuid}/settings/metadata` | 1 | 200 | `sections` | None observed |
| `GET` | `/collections/collections` | 3 | 200 | `filter`, `max_items`, `sort`, `start_index` | None observed |
| `GET` | `/collections/collections/{collectionLuid}` | 1 | 200 | None observed | None observed |
| `GET` | `/collections/collections/{collectionLuid}/items` | 1 | 200 | `filter`, `max_items`, `sort`, `start_index` | None observed |
| `GET` | `/content-exploration/search` | 1 | 200 | `filter`, `limit`, `page` | None observed |
| `POST` | `/services/rpc/custom_domains_service/getSiteCustomDomainSettings` | 1 | 404 | None observed | `site_luid` |
| `GET` | `/t/{siteContentUrl}/views/{workbookName}/{viewName}` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizportal/api/rest/v1/flows/{flowId}/thumbnail` | 1 | 200 | `{cacheBuster}` | None observed |
| `GET` | `/vizportal/api/rest/v1/views/{viewId}/thumbnail` | 10 | 200, 404 | `{cacheBuster}` | None observed |
| `GET` | `/vizportal/api/rest/v1/workbooks/{workbookId}/thumbnail` | 6 | 200 | `{cacheBuster}` | None observed |
| `POST` | `/vizportal/api/web/v1/actorVisibleResourceTypes` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/checkPersonalAccessTokenCreationIsAllowed` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/exploreContent` | 1 | 200 | None observed | `filter`, `order`, `page`, `project` |
| `POST` | `/vizportal/api/web/v1/exploreFavoriteContentForUser` | 1 | 200 | None observed | `filter`, `page` |
| `POST` | `/vizportal/api/web/v1/getActionableObjects` | 1 | 200 | None observed | `authorizables` |
| `POST` | `/vizportal/api/web/v1/getAdminInsightsConfiguration` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAdminInsightsProjectId` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllOIDCConfigurations` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllowedResourceActionsForActor` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getAllSAMLConfigurations` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getArchivedContentForUser` | 2 | 200 | None observed | `contentType`, `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getArchivedFieldValues` | 1 | 200 | None observed | `contentType`, `field`, `labelMatchText`, `page` |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobExtendedInfo` | 1 | 200 | None observed | `backgroundJobId` |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobs` | 1 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobStatistics` | 1 | 200 | None observed | `filter` |
| `POST` | `/vizportal/api/web/v1/getContentForUser` | 2 | 200 | None observed | `filter`, `order`, `page`, `userId` |
| `POST` | `/vizportal/api/web/v1/getCustomizedViews` | 4 | 200 | None observed | `filter`, `order`, `page`, `statFields` |
| `POST` | `/vizportal/api/web/v1/getDataAlerts` | 3 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getDataConnections` | 4 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getDatasource` | 18 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getDatasourceActions` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getDatasources` | 6 | 200 | None observed | `filter`, `order`, `page`, `statFields` |
| `POST` | `/vizportal/api/web/v1/getDatasourcesWithCaps` | 1 | 200 | None observed | `caps`, `filter`, `order`, `page`, `statFields` |
| `POST` | `/vizportal/api/web/v1/getDependentDataSources` | 1 | 200 | None observed | `dataSourceId` |
| `POST` | `/vizportal/api/web/v1/getDestinationProjects` | 1 | 200 | None observed | `contentType`, `filter`, `order`, `page`, `sourceIds` |
| `POST` | `/vizportal/api/web/v1/getEffectivePermissions` | 1 | 200 | None observed | `authorizables`, `userIds` |
| `POST` | `/vizportal/api/web/v1/getExistingMaskedContentMigrationInfo` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getExplicitPermissions` | 1 | 200 | None observed | `authorizables` |
| `POST` | `/vizportal/api/web/v1/getExtractEncryptionStats` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getExtractRefreshSchedulingForDatasource` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getExtractTasks` | 4 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getFlow` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getFlowActions` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getFlowInputSteps` | 1 | 200 | None observed | `flowId` |
| `POST` | `/vizportal/api/web/v1/getFlowOutputSteps` | 1 | 200 | None observed | `flowId` |
| `POST` | `/vizportal/api/web/v1/getFlows` | 3 | 200 | None observed | `filter`, `page` |
| `POST` | `/vizportal/api/web/v1/getGroup` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getGroups` | 3 | 200 | None observed | `filter`, `includeUserCount`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getLandingPageSiteMetadata` | 2 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getLanguages` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getLocalAuthenticationConfiguration` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getLocales` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getMarkAnimationEnabledSetting` | 1 | 200 | None observed | `user` |
| `POST` | `/vizportal/api/web/v1/getMostRecentFlowOutputStepRun` | 2 | 200 | None observed | `completedRunsOnly`, `flowId` |
| `POST` | `/vizportal/api/web/v1/getNotificationEnabledSettingsForSite` | 1 | 200 | None observed | `siteId` |
| `POST` | `/vizportal/api/web/v1/getNotificationEnabledSettingsForUser` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getOAuthClients` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getOAuthCredentials` | 1 | 200 | None observed | `page` |
| `POST` | `/vizportal/api/web/v1/getPersonalAccessTokenNames` | 1 | 200 | None observed | `userId` |
| `POST` | `/vizportal/api/web/v1/getPrivateConnections` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getProject` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getProjectActions` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getProjectAncestors` | 3 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getProjectExplicitPermissions` | 1 | 200 | None observed | `authorizables` |
| `POST` | `/vizportal/api/web/v1/getProjects` | 4 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getRemoteRefreshSchedules` | 1 | 200 | None observed | `filter`, `page` |
| `POST` | `/vizportal/api/web/v1/getRunFlowTasks` | 4 | 200 | None observed | `filter`, `page` |
| `POST` | `/vizportal/api/web/v1/getServerSettingsUnauthenticated` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getServerUsersWithToken` | 1 | 200 | None observed | `filter`, `pageWithToken` |
| `POST` | `/vizportal/api/web/v1/getSessionInfo` | 3 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteLicensingConsumptionInfo` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteSAMLAuthSettingForEmbeddedViews` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSitesAndTenantsAcrossAllPods` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getSiteSettingsForSiteAdmin` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getSiteUsers` | 23 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getSiteUsersWithToken` | 1 | 200 | None observed | `order`, `pageWithToken` |
| `POST` | `/vizportal/api/web/v1/getSubscriptions` | 5 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/getSuspendedDataAlertNotificationSetting` | 1 | 200 | None observed | `user` |
| `POST` | `/vizportal/api/web/v1/getSuspendedSubscriptionNotificationSetting` | 1 | 200 | None observed | `user` |
| `POST` | `/vizportal/api/web/v1/getSystemBannersForUser` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getToastAutoDismissSetting` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getTrials` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getUserConnectedDevices` | 1 | 200 | None observed | `userId` |
| `POST` | `/vizportal/api/web/v1/getUserRefreshTokenCount` | 1 | 200 | None observed | `domainName`, `username` |
| `POST` | `/vizportal/api/web/v1/getUsers` | 1 | 200 | None observed | `filter`, `order`, `page`, `statFields` |
| `POST` | `/vizportal/api/web/v1/getUserSelectableTimeZones` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getUserSettings` | 1 | 200 | None observed | `domainName`, `username` |
| `POST` | `/vizportal/api/web/v1/getUsersGroupMembership` | 1 | 200 | None observed | `userIds` |
| `POST` | `/vizportal/api/web/v1/getView` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getViewByPath` | 1 | 200 | None observed | `path` |
| `POST` | `/vizportal/api/web/v1/getViewerControlledTheme` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getViewerControlledVizTheme` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/getViews` | 3 | 200 | None observed | `filter`, `order`, `page`, `statFields` |
| `POST` | `/vizportal/api/web/v1/getWorkbook` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getWorkbookActions` | 2 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getWorkbookDataFreshnessPolicy` | 1 | 200 | None observed | `id` |
| `POST` | `/vizportal/api/web/v1/getWorkbooks` | 4 | 200 | None observed | `filter`, `order`, `page`, `statFields` |
| `POST` | `/vizportal/api/web/v1/getWorkbookVersions` | 1 | 200 | None observed | `filter`, `order`, `page` |
| `POST` | `/vizportal/api/web/v1/hasSiteLicensingConsumptionInfo` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/hasUnseenNotifications` | 1 | 200 | None observed | None observed |
| `POST` | `/vizportal/api/web/v1/isMfaEnforcedOnThisSite` | 1 | 200 | None observed | None observed |
| `GET` | `/vizql/showadminview/dqw_audit_dashboard_site/AuditDqwDashboard` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/showadminview/tabbed_site_views/BackgroundTasksforExtracts` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/showadminview/tabbed_site_views/BackgroundTasksforNonExtracts` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/showadminview/tabbed_site_views/BridgeTasksforExtracts` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/showadminview/tabbed_site_views/LoginBasedLicenseUsage` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/showadminview/tabbed_site_views/PerformanceofFlowRuns` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/showadminview/tabbed_site_views/TraffictoBridgeconnectedDatasources` | 1 | 200 | `:apiID`, `:browserBackButtonUndo`, `:commentingEnabled`, `:embed`, `:isVizPortal`, `:openAuthoringInTopWindow`, `:reloadOnCustomViewSave`, `:showAppBanner`, `:showVizHome`, `:toolbar`, `:vpLoadTimestamp`, `:vpLoadType` | None observed |
| `GET` | `/vizql/t/{siteContentUrl}/w/dqw_audit_dashboard_site/v/AuditDqwDashboard/tempfile/sessions/{sessionId}/layouts/{layoutId}/` | 1 | 410 | `keepfile`, `key` | None observed |

</details>

<details>
<summary>Sanitized captured query/body variants for these patterns</summary>

#### GET /api/-/pulse/alerts

No query or body observed.

#### GET /api/-/pulse/datasources/{datasourceLuid}

No query or body observed.

#### GET /api/-/pulse/definitions

```json
[
  {"query":[{"key":"view","value":"DEFINITION_VIEW_UNSPECIFIED"},{"key":"page_size","value":"1"},{"key":"exclude_metrics_without_followers","value":"true"}]},
  {"query":[{"key":"page_token","value":"<redacted>"},{"key":"view","value":"DEFINITION_VIEW_DEFAULT"},{"key":"order_by","value":"name:asc"},{"key":"page_size","value":"20"},{"key":"exclude_metrics_without_followers","value":"true"}]}
]
```

#### GET /api/-/pulse/definitions/tags

```json
[
  {"query":[{"key":"page_size","value":"1000"}]}
]
```

#### GET /api/-/pulse/definitions/{definitionLuid}

```json
[
  {"query":[{"key":"view","value":"DEFINITION_VIEW_UNSPECIFIED"}]},
  {"query":[{"key":"view","value":"DEFINITION_VIEW_DEFAULT"}]}
]
```

#### GET /api/-/pulse/definitions/{definitionLuid}/metrics

```json
[
  {"query":[{"key":"page_size","value":"30"},{"key":"exclude_metrics_without_followers","value":"true"}]}
]
```

#### GET /api/-/pulse/definitions/{definitionLuid}/permissions:hasEffectivePermissions

```json
[
  {"query":[{"key":"permissions","value":"EditDefinition"}]}
]
```

#### GET /api/-/pulse/entitlements

No query or body observed.

#### GET /api/-/pulse/featureStatus

```json
[
  {"query":[{"key":"feature_names","value":"FEATURE_NAME_DISCOVER"}]}
]
```

#### GET /api/-/pulse/metrics/{metricLuid}

No query or body observed.

#### GET /api/-/pulse/metrics:followedMetricsGroups

```json
[
  {"query":[{"key":"sort_order","value":"SORT_ORDER_ASCENDING"},{"key":"group_by","value":"GROUP_BY_DATASOURCE_LABEL"}]}
]
```

#### GET /api/-/pulse/subscriptions

```json
[
  {"query":[{"key":"page_size","value":"1000"},{"key":"user_id","value":"{resourceLuid}"}]},
  {"query":[{"key":"metric_id","value":"{resourceLuid}"},{"key":"user_id","value":"{resourceLuid}"}]}
]
```

#### GET /api/-/pulse/subscriptions:batchGetMetricFollowerCounts

```json
[
  {"query":[{"key":"metric_ids","value":"{resourceLuid}"}]}
]
```

#### GET /api/-/pulse/user/preferences

No query or body observed.

#### GET /api/3.13/sites/{siteLuid}/locations/datasource/b6f0c30f-0ac1-4540-85b9-4f3579337ab1

No query or body observed.

#### GET /api/3.13/sites/{siteLuid}/locations/workbook/40532721-98a8-47a1-a00c-041188aeacc8

No query or body observed.

#### GET /api/3.13/sites/{siteLuid}/locations/workbook/f87ac6d0-1a6b-4cc7-ac5f-b6fbb965e893

No query or body observed.

#### GET /api/3.16/sites/{siteLuid}/users/{userLuid}

No query or body observed.

#### GET /api/3.16/sites/{siteLuid}/workbooks/{workbookLuid}

No query or body observed.

#### GET /api/3.20/sites/{siteLuid}/labelValues

No query or body observed.

#### GET /api/3.22/sites/{siteLuid}/labelCategories

No query or body observed.

#### GET /api/3.24/sites/{siteLuid}/gai/registration

No query or body observed.

#### GET /api/3.26/sites/{siteLuid}/scimConfigurations

No query or body observed.

#### GET /api/3.9/sites/{siteLuid}/workbookdrafts

```json
[
  {"query":[{"key":"draftReferenceType","value":"PUBLISHED_WORKBOOK"}]},
  {"query":[{"key":"containerLuid","value":"{resourceLuid}"}]}
]
```

#### GET /api/3.9/sites/{siteLuid}/workbookdrafts/count

No query or body observed.

#### GET /api/3.9/sites/{siteLuid}/workbookdrafts/findDraftByReferenceId/{referenceLuid}

No query or body observed.

#### GET /api/exp/sites/{siteLuid}/extensions

```json
[
  {"query":[{"key":"type","value":"workspace"}]}
]
```

#### GET /api/exp/sites/{siteLuid}/packages

No query or body observed.

#### GET /api/exp/sites/{siteLuid}/packages/rest-allowlist

No query or body observed.

#### GET /api/exp/sites/{siteLuid}/settings

```json
[
  {"query":[{"key":"settings","value":"namedSharingEnabled"}]},
  {"query":[{"key":"settings","value":"progressDialogEnabled"}]},
  {"query":[{"key":"settings","value":"commentingEnabled,commentingMentionsEnabled"}]},
  {"query":[{"key":"settings","value":"dataAlertsEnabled"}]},
  {"query":[{"key":"settings","value":"requestAccessForAIEnabled"}]},
  {"query":[{"key":"settings","value":"subscriptionAndDDAEmailLinksEnabled"}]},
  {"query":[{"key":"settings","value":"collectionsEnabled"}]},
  {"query":[{"key":"settings","value":"groupSetsEnabled"}]},
  {"query":[{"key":"settings","value":"isRecycleBinEnabled,recycleBinContentLifespan"}]}
]
```

#### GET /api/exp/sites/{siteLuid}/settings/metadata

```json
[
  {"query":[{"key":"sections","value":"collections,recycleBin,namedSharingEnabled,dataAlertsEnabled,groupSetsEnabled,commenting,subscriptionAndDDAEmailLinksEnabled,progressDialog,requestAccessForAIEnabled"}]}
]
```

#### GET /collections/collections

```json
[
  {"query":[{"key":"sort","value":"name asc"},{"key":"start_index","value":"0"},{"key":"max_items","value":"100"}]},
  {"query":[{"key":"sort","value":"name asc"},{"key":"filter","value":"ownerId:\"{resourceId}\""},{"key":"start_index","value":"0"},{"key":"max_items","value":"100"}]},
  {"query":[{"key":"filter","value":"ownerId:\"{resourceId}\""},{"key":"start_index","value":"0"},{"key":"max_items","value":"1"}]}
]
```

#### GET /collections/collections/{collectionLuid}

No query or body observed.

#### GET /collections/collections/{collectionLuid}/items

```json
[
  {"query":[{"key":"filter","value":"type:\"project\",\"workbook\",\"datasource\",\"view\",\"flow\""},{"key":"sort","value":"position asc"},{"key":"start_index","value":"0"},{"key":"max_items","value":"100"}]}
]
```

#### GET /content-exploration/search

```json
[
  {"query":[{"key":"page","value":"0"},{"key":"limit","value":"20"},{"key":"filter","value":"type:in:[view,unifieddatasource,workbook,collection,project,flow,datarole,virtualconnection]"}]}
]
```

#### GET /t/{siteContentUrl}/views/{workbookName}/{viewName}

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"redirect"},{"key":":apiID","value":"host0"}]}
]
```

#### GET /vizportal/api/rest/v1/flows/{flowId}/thumbnail

```json
[
  {"query":[{"key":"{cacheBuster}","value":""}]}
]
```

#### GET /vizportal/api/rest/v1/views/{viewId}/thumbnail

```json
[
  {"query":[{"key":"{cacheBuster}","value":""}]}
]
```

#### GET /vizportal/api/rest/v1/workbooks/{workbookId}/thumbnail

```json
[
  {"query":[{"key":"{cacheBuster}","value":""}]}
]
```

#### GET /vizql/showadminview/dqw_audit_dashboard_site/AuditDqwDashboard

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"browser_history"},{"key":":apiID","value":"host6"}]}
]
```

#### GET /vizql/showadminview/tabbed_site_views/BackgroundTasksforExtracts

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"browser_history"},{"key":":apiID","value":"host1"}]}
]
```

#### GET /vizql/showadminview/tabbed_site_views/BackgroundTasksforNonExtracts

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"browser_history"},{"key":":apiID","value":"host3"}]}
]
```

#### GET /vizql/showadminview/tabbed_site_views/BridgeTasksforExtracts

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"browser_history"},{"key":":apiID","value":"host2"}]}
]
```

#### GET /vizql/showadminview/tabbed_site_views/LoginBasedLicenseUsage

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"browser_history"},{"key":":apiID","value":"host5"}]}
]
```

#### GET /vizql/showadminview/tabbed_site_views/PerformanceofFlowRuns

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"browser_history"},{"key":":apiID","value":"host4"}]}
]
```

#### GET /vizql/showadminview/tabbed_site_views/TraffictoBridgeconnectedDatasources

```json
[
  {"query":[{"key":":embed","value":"y"},{"key":":showVizHome","value":"n"},{"key":":toolbar","value":"top"},{"key":":openAuthoringInTopWindow","value":"true"},{"key":":browserBackButtonUndo","value":"true"},{"key":":commentingEnabled","value":"true"},{"key":":reloadOnCustomViewSave","value":"true"},{"key":":showAppBanner","value":"false"},{"key":":isVizPortal","value":"true"},{"key":":vpLoadTimestamp","value":"{resourceId}"},{"key":":vpLoadType","value":"admin_viz"},{"key":":apiID","value":"host0"}]}
]
```

#### GET /vizql/t/{siteContentUrl}/w/dqw_audit_dashboard_site/v/AuditDqwDashboard/tempfile/sessions/{sessionId}/layouts/{layoutId}/

```json
[
  {"query":[{"key":"key","value":"image_zone_3242729657"},{"key":"keepfile","value":"yes"}]}
]
```

#### POST /api/-/featureflagservice/featureflags:batchGet

```json
[
  {"body":{"feature_flag_keys":["NTBUE_AI_ENHANCED_LANGUAGE","NTBUE_ALLOW_MSTEAMS_NOTIFICATIONS","NTBUE_CURRENT_COMPLETE_PERIOD","NTBUE_DARK_MODE","NTBUE_Demo_Mode","NTBUE_DISCOVER_STREAMING","NTBUE_DISCOVER_TRY_IT","NTBUE_ENABLE_GAI_ENTITLEMENT_CHECK","NTBUE_GET_DATASOURCE_FIELD_VALUES_WITH_OPTIONAL_FILTER","NTBUE_INSIGHT_DIMENSION_LINKS","NTBUE_METRIC_DEFINITION_TAGS","NTBUE_POINT_IN_TIME_METRICS","NTBUE_RECOVERY_BANNER","NTBUE_SKIP_ALERT_DEDUP","NTBUE_USE_GET_FEATURE_STATUS"]}}
]
```

#### POST /api/-/pulse/datasources/{datasourceLuid}:getDatasourceFieldOptions

```json
[
  {"body":{"datasource_id":"{resourceLuid}","field_id":"date","field_purpose":"FIELD_PURPOSE_TIME_DIMENSION"}}
]
```

#### POST /api/-/pulse/insights/ban

```json
[
  {"body":{"bundle_request":{"version":1,"options":{"output_format":"OUTPUT_FORMAT_HTML","time_zone":"UTC","language":"LANGUAGE_EN_US","locale":"LOCALE_EN_US"},"input":{"metadata":{"name":"Gross Profit","metric_id":"{resourceLuid}","definition_id":"{resourceLuid}"},"metric":{"definition":{"datasource":{"id":"{resourceLuid}"},"basic_specification":{"measure":{"field":"balance_percent_idr2","aggregation":"AGGREGATION_SUM"},"time_dimension":{"field":"date"},"filters":[{"field":"Group 3","operator":"OPERATOR_EQUAL","categorical_values":[{"string_value":"Gross Profit"}]},{"field":"bu2","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":""},{"string_value":"CEO Office"},{"string_value":"ESG"},{"string_value":"Finance"},{"string_value":"HR"},{"string_value":"Legal"},{"string_value":"Marketing"},{"string_value":"Supply Chain"},{"string_value":"Sustain"},{"string_value":"untagged"}]},{"field":"item","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":"target 2026"}]}]},"is_running_total":true,"temporality":"TEMPORALITY_OVER_TIME"},"metric_specification":{"filters":[],"measurement_period":{"granularity":"GRANULARITY_BY_MONTH","range":"RANGE_CURRENT_PARTIAL"},"comparison":{"comparison":"TIME_COMPARISON_PREVIOUS_PERIOD","comparison_period_override":[{"reference_time":{"field":"date"},"comparison_time":{"field":"current_date"},"granularity":"GRANULARITY_BY_DAY"}]}},"extension_options":{"allowed_dimensions":["bu2","product_name","category_name"],"allowed_granularities":["GRANULARITY_BY_DAY","GRANULARITY_BY_WEEK","GRANULARITY_BY_MONTH","GRANULARITY_BY_QUARTER","GRANULARITY_BY_YEAR"],"offset_from_today":0,"use_dynamic_offset":true,"dimension_links":[]},"representation_options":{"type":"NUMBER_FORMAT_TYPE_CURRENCY","sentiment_type":"SENTIMENT_TYPE_UP_IS_GOOD","row_level_id_field":{"identifier_col":"key","identifier_label":""},"row_level_entity_names":{"entity_name_singular":"","entity_name_plural":""},"row_level_name_field":{"name_col":"account_name"},"currency_code":"CURRENCY_CODE_IDR","decimal_places":2},"insights_options":{"show_insights":true,"settings":[{"type":"INSIGHT_TYPE_BENCHMARK_BREAKDOWN","disabled":false},{"type":"INSIGHT_TYPE_RISKY_MONOPOLY","disabled":false},{"type":"INSIGHT_TYPE_TOP_DRIVERS","disabled":false},{"type":"INSIGHT_TYPE_TOP_DETRACTORS","disabled":false},{"type":"INSIGHT_TYPE_UNUSUAL_CHANGE","disabled":false},{"type":"INSIGHT_TYPE_CURRENT_TREND","disabled":false},{"type":"INSIGHT_TYPE_NEW_TREND","disabled":false},{"type":"INSIGHT_TYPE_BOTTOM_CONTRIBUTORS","disabled":false},{"type":"INSIGHT_TYPE_RECORD_LEVEL_OUTLIERS","disabled":false}]},"goals":{"datasource_goals":[{"threshold_viz_state_specification":{"viz_state_string":"{\"vizState\":{\"rows\":[{\"fieldOnShelf\":{\"component\":[\"sum:balance_percent_idr2:qk\"]},\"fieldCaption\":\"balance_percent_idr2\"}],\"columns\":[{\"fieldOnShelf\":{\"component\":[\"tmn:date:qk\"]},\"fieldCaption\":\"date\"}],\"filters\":[{\"fieldOnShelf\":{\"component\":[\"none:item:nk\"]},\"fieldCaption\":\"item\"}],\"defaultEncoding\":{}},\"dataModel\":{\"dataSource\":[{\"columnsToAdd\":[{\"name\":{\"component\":[\"none:item:nk\"]},\"fieldType\":\"FIELD_TYPE_NOMINAL\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_DIMENSION\",\"dataType\":\"DATA_TYPE_STRING_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"item\"]},\"agg\":\"AGG_TYPE_NONE\"}},{\"name\":{\"component\":[\"sum:balance_percent_idr2:qk\"]},\"fieldType\":\"FIELD_TYPE_CONTINUOUS\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_MEASURE\",\"dataType\":\"DATA_TYPE_REAL_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"balance_percent_idr2\"]},\"agg\":\"AGG_TYPE_SUM\"}},{\"name\":{\"component\":[\"tmn:date:qk\"]},\"fieldType\":\"FIELD_TYPE_CONTINUOUS\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_DIMENSION\",\"dataType\":\"DATA_TYPE_DATETIME_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"date\"]},\"agg\":\"AGG_TYPE_TRUNC_MONTH\"}}],\"contextSpecification\":{\"sampleCount\":-1,\"sampleUnits\":\"SORT_UNITS_RECORDS\",\"normalization\":\"EXTRACT_NORMALIZATION_DENORMALIZED\"},\"name\":\"sqlproxy.0u9pq8z0nziyw1162xqaa0564ay3\",\"displayMemberAliases\":true}],\"filters\":[{\"fieldToFilter\":{\"component\":[\"sqlproxy.0u9pq8z0nziyw1162xqaa0564ay3\",\"none:item:nk\"]},\"arbitraryFilter\":{\"setFunction\":{\"type\":\"SET_FUNCTION_TYPE_MEMBER_SET_FUNCTION\",\"userAttributes\":{\"ui-marker\":\"enumerate\",\"ui-domain\":\"database\",\"ui-enumeration\":\"inclusive\"},\"indexedMemberProperties\":{}}}}],\"levelsAndMembers\":[{\"level\":{\"component\":[\"none:item:nk\"]},\"members\":[{\"special\":{\"dataType\":\"DATA_TYPE_STRING_TYPE\",\"specialType\":\"SPECIAL_TYPE_NULL\"}}]}]}}"},"minimum_granularity":"GRANULARITY_BY_DAY","benchmark_sentiment_type":"BENCHMARK_SENTIMENT_TYPE_NONE","name":""}]}}}}}}
]
```

#### POST /api/-/pulse/insights/breakdown

```json
[
  {"body":{"bundle_request":{"version":1,"options":{"output_format":"OUTPUT_FORMAT_HTML","time_zone":"UTC","language":"LANGUAGE_EN_US","locale":"LOCALE_EN_US"},"input":{"metadata":{"name":"Gross Profit","metric_id":"{resourceLuid}","definition_id":"{resourceLuid}"},"metric":{"definition":{"datasource":{"id":"{resourceLuid}"},"basic_specification":{"measure":{"field":"balance_percent_idr2","aggregation":"AGGREGATION_SUM"},"time_dimension":{"field":"date"},"filters":[{"field":"Group 3","operator":"OPERATOR_EQUAL","categorical_values":[{"string_value":"Gross Profit"}]},{"field":"bu2","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":""},{"string_value":"CEO Office"},{"string_value":"ESG"},{"string_value":"Finance"},{"string_value":"HR"},{"string_value":"Legal"},{"string_value":"Marketing"},{"string_value":"Supply Chain"},{"string_value":"Sustain"},{"string_value":"untagged"}]},{"field":"item","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":"target 2026"}]}]},"is_running_total":true,"temporality":"TEMPORALITY_OVER_TIME"},"metric_specification":{"filters":[],"measurement_period":{"granularity":"GRANULARITY_BY_MONTH","range":"RANGE_CURRENT_PARTIAL"},"comparison":{"comparison":"TIME_COMPARISON_PREVIOUS_PERIOD","comparison_period_override":[{"reference_time":{"field":"date"},"comparison_time":{"field":"current_date"},"granularity":"GRANULARITY_BY_DAY"}]}},"extension_options":{"allowed_dimensions":["bu2","product_name","category_name"],"allowed_granularities":["GRANULARITY_BY_DAY","GRANULARITY_BY_WEEK","GRANULARITY_BY_MONTH","GRANULARITY_BY_QUARTER","GRANULARITY_BY_YEAR"],"offset_from_today":0,"use_dynamic_offset":true,"dimension_links":[]},"representation_options":{"type":"NUMBER_FORMAT_TYPE_CURRENCY","sentiment_type":"SENTIMENT_TYPE_UP_IS_GOOD","row_level_id_field":{"identifier_col":"key","identifier_label":""},"row_level_entity_names":{"entity_name_singular":"","entity_name_plural":""},"row_level_name_field":{"name_col":"account_name"},"currency_code":"CURRENCY_CODE_IDR","decimal_places":2},"insights_options":{"show_insights":true,"settings":[{"type":"INSIGHT_TYPE_BENCHMARK_BREAKDOWN","disabled":false},{"type":"INSIGHT_TYPE_RISKY_MONOPOLY","disabled":false},{"type":"INSIGHT_TYPE_TOP_DRIVERS","disabled":false},{"type":"INSIGHT_TYPE_TOP_DETRACTORS","disabled":false},{"type":"INSIGHT_TYPE_UNUSUAL_CHANGE","disabled":false},{"type":"INSIGHT_TYPE_CURRENT_TREND","disabled":false},{"type":"INSIGHT_TYPE_NEW_TREND","disabled":false},{"type":"INSIGHT_TYPE_BOTTOM_CONTRIBUTORS","disabled":false},{"type":"INSIGHT_TYPE_RECORD_LEVEL_OUTLIERS","disabled":false}]},"goals":{"datasource_goals":[{"threshold_viz_state_specification":{"viz_state_string":"{\"vizState\":{\"rows\":[{\"fieldOnShelf\":{\"component\":[\"sum:balance_percent_idr2:qk\"]},\"fieldCaption\":\"balance_percent_idr2\"}],\"columns\":[{\"fieldOnShelf\":{\"component\":[\"tmn:date:qk\"]},\"fieldCaption\":\"date\"}],\"filters\":[{\"fieldOnShelf\":{\"component\":[\"none:item:nk\"]},\"fieldCaption\":\"item\"}],\"defaultEncoding\":{}},\"dataModel\":{\"dataSource\":[{\"columnsToAdd\":[{\"name\":{\"component\":[\"none:item:nk\"]},\"fieldType\":\"FIELD_TYPE_NOMINAL\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_DIMENSION\",\"dataType\":\"DATA_TYPE_STRING_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"item\"]},\"agg\":\"AGG_TYPE_NONE\"}},{\"name\":{\"component\":[\"sum:balance_percent_idr2:qk\"]},\"fieldType\":\"FIELD_TYPE_CONTINUOUS\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_MEASURE\",\"dataType\":\"DATA_TYPE_REAL_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"balance_percent_idr2\"]},\"agg\":\"AGG_TYPE_SUM\"}},{\"name\":{\"component\":[\"tmn:date:qk\"]},\"fieldType\":\"FIELD_TYPE_CONTINUOUS\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_DIMENSION\",\"dataType\":\"DATA_TYPE_DATETIME_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"date\"]},\"agg\":\"AGG_TYPE_TRUNC_MONTH\"}}],\"contextSpecification\":{\"sampleCount\":-1,\"sampleUnits\":\"SORT_UNITS_RECORDS\",\"normalization\":\"EXTRACT_NORMALIZATION_DENORMALIZED\"},\"name\":\"sqlproxy.0u9pq8z0nziyw1162xqaa0564ay3\",\"displayMemberAliases\":true}],\"filters\":[{\"fieldToFilter\":{\"component\":[\"sqlproxy.0u9pq8z0nziyw1162xqaa0564ay3\",\"none:item:nk\"]},\"arbitraryFilter\":{\"setFunction\":{\"type\":\"SET_FUNCTION_TYPE_MEMBER_SET_FUNCTION\",\"userAttributes\":{\"ui-marker\":\"enumerate\",\"ui-domain\":\"database\",\"ui-enumeration\":\"inclusive\"},\"indexedMemberProperties\":{}}}}],\"levelsAndMembers\":[{\"level\":{\"component\":[\"none:item:nk\"]},\"members\":[{\"special\":{\"dataType\":\"DATA_TYPE_STRING_TYPE\",\"specialType\":\"SPECIAL_TYPE_NULL\"}}]}]}}"},"minimum_granularity":"GRANULARITY_BY_DAY","benchmark_sentiment_type":"BENCHMARK_SENTIMENT_TYPE_NONE","name":""}]}}}}}}
]
```

#### POST /api/-/pulse/insights/exploration

```json
[
  {"body":{"bundle_request":{"version":1,"options":{"output_format":"OUTPUT_FORMAT_HTML","time_zone":"UTC","language":"LANGUAGE_EN_US","locale":"LOCALE_EN_US"},"input":{"metadata":{"name":"Gross Profit","metric_id":"{resourceLuid}","definition_id":"{resourceLuid}"},"metric":{"definition":{"datasource":{"id":"{resourceLuid}"},"basic_specification":{"measure":{"field":"balance_percent_idr2","aggregation":"AGGREGATION_SUM"},"time_dimension":{"field":"date"},"filters":[{"field":"Group 3","operator":"OPERATOR_EQUAL","categorical_values":[{"string_value":"Gross Profit"}]},{"field":"bu2","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":""},{"string_value":"CEO Office"},{"string_value":"ESG"},{"string_value":"Finance"},{"string_value":"HR"},{"string_value":"Legal"},{"string_value":"Marketing"},{"string_value":"Supply Chain"},{"string_value":"Sustain"},{"string_value":"untagged"}]},{"field":"item","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":"target 2026"}]}]},"is_running_total":true,"temporality":"TEMPORALITY_OVER_TIME"},"metric_specification":{"filters":[],"measurement_period":{"granularity":"GRANULARITY_BY_MONTH","range":"RANGE_CURRENT_PARTIAL"},"comparison":{"comparison":"TIME_COMPARISON_PREVIOUS_PERIOD","comparison_period_override":[{"reference_time":{"field":"date"},"comparison_time":{"field":"current_date"},"granularity":"GRANULARITY_BY_DAY"}]}},"extension_options":{"allowed_dimensions":["bu2","product_name","category_name"],"allowed_granularities":["GRANULARITY_BY_DAY","GRANULARITY_BY_WEEK","GRANULARITY_BY_MONTH","GRANULARITY_BY_QUARTER","GRANULARITY_BY_YEAR"],"offset_from_today":0,"use_dynamic_offset":true,"dimension_links":[]},"representation_options":{"type":"NUMBER_FORMAT_TYPE_CURRENCY","sentiment_type":"SENTIMENT_TYPE_UP_IS_GOOD","row_level_id_field":{"identifier_col":"key","identifier_label":""},"row_level_entity_names":{"entity_name_singular":"","entity_name_plural":""},"row_level_name_field":{"name_col":"account_name"},"currency_code":"CURRENCY_CODE_IDR","decimal_places":2},"insights_options":{"show_insights":true,"settings":[{"type":"INSIGHT_TYPE_BENCHMARK_BREAKDOWN","disabled":false},{"type":"INSIGHT_TYPE_RISKY_MONOPOLY","disabled":false},{"type":"INSIGHT_TYPE_TOP_DRIVERS","disabled":false},{"type":"INSIGHT_TYPE_TOP_DETRACTORS","disabled":false},{"type":"INSIGHT_TYPE_UNUSUAL_CHANGE","disabled":false},{"type":"INSIGHT_TYPE_CURRENT_TREND","disabled":false},{"type":"INSIGHT_TYPE_NEW_TREND","disabled":false},{"type":"INSIGHT_TYPE_BOTTOM_CONTRIBUTORS","disabled":false},{"type":"INSIGHT_TYPE_RECORD_LEVEL_OUTLIERS","disabled":false}]},"goals":{"datasource_goals":[{"threshold_viz_state_specification":{"viz_state_string":"{\"vizState\":{\"rows\":[{\"fieldOnShelf\":{\"component\":[\"sum:balance_percent_idr2:qk\"]},\"fieldCaption\":\"balance_percent_idr2\"}],\"columns\":[{\"fieldOnShelf\":{\"component\":[\"tmn:date:qk\"]},\"fieldCaption\":\"date\"}],\"filters\":[{\"fieldOnShelf\":{\"component\":[\"none:item:nk\"]},\"fieldCaption\":\"item\"}],\"defaultEncoding\":{}},\"dataModel\":{\"dataSource\":[{\"columnsToAdd\":[{\"name\":{\"component\":[\"none:item:nk\"]},\"fieldType\":\"FIELD_TYPE_NOMINAL\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_DIMENSION\",\"dataType\":\"DATA_TYPE_STRING_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"item\"]},\"agg\":\"AGG_TYPE_NONE\"}},{\"name\":{\"component\":[\"sum:balance_percent_idr2:qk\"]},\"fieldType\":\"FIELD_TYPE_CONTINUOUS\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_MEASURE\",\"dataType\":\"DATA_TYPE_REAL_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"balance_percent_idr2\"]},\"agg\":\"AGG_TYPE_SUM\"}},{\"name\":{\"component\":[\"tmn:date:qk\"]},\"fieldType\":\"FIELD_TYPE_CONTINUOUS\",\"vtagg\":\"VISUAL_TOTAL_AGGREGATION_VTAGG_DEFAULT\",\"pivotStrategy\":\"FIELD_PIVOT_STRATEGY_PIVOT_ON_KEY\",\"role\":\"FIELD_ROLE_DIMENSION\",\"dataType\":\"DATA_TYPE_DATETIME_TYPE\",\"instance\":{\"baseColumn\":{\"component\":[\"date\"]},\"agg\":\"AGG_TYPE_TRUNC_MONTH\"}}],\"contextSpecification\":{\"sampleCount\":-1,\"sampleUnits\":\"SORT_UNITS_RECORDS\",\"normalization\":\"EXTRACT_NORMALIZATION_DENORMALIZED\"},\"name\":\"sqlproxy.0u9pq8z0nziyw1162xqaa0564ay3\",\"displayMemberAliases\":true}],\"filters\":[{\"fieldToFilter\":{\"component\":[\"sqlproxy.0u9pq8z0nziyw1162xqaa0564ay3\",\"none:item:nk\"]},\"arbitraryFilter\":{\"setFunction\":{\"type\":\"SET_FUNCTION_TYPE_MEMBER_SET_FUNCTION\",\"userAttributes\":{\"ui-marker\":\"enumerate\",\"ui-domain\":\"database\",\"ui-enumeration\":\"inclusive\"},\"indexedMemberProperties\":{}}}}],\"levelsAndMembers\":[{\"level\":{\"component\":[\"none:item:nk\"]},\"members\":[{\"special\":{\"dataType\":\"DATA_TYPE_STRING_TYPE\",\"specialType\":\"SPECIAL_TYPE_NULL\"}}]}]}}"},"minimum_granularity":"GRANULARITY_BY_DAY","benchmark_sentiment_type":"BENCHMARK_SENTIMENT_TYPE_NONE","name":""}]}}}}}}
]
```

#### POST /api/-/pulse/measurementPeriods

```json
[
  {"body":{"input":{"definition":{"datasource":{"id":"{resourceLuid}"},"basic_specification":{"measure":{"field":"balance_percent_idr2","aggregation":"AGGREGATION_SUM"},"time_dimension":{"field":"date"},"filters":[{"field":"Group 3","operator":"OPERATOR_EQUAL","categorical_values":[{"string_value":"Gross Profit"}]},{"field":"bu2","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":""},{"string_value":"CEO Office"},{"string_value":"ESG"},{"string_value":"Finance"},{"string_value":"HR"},{"string_value":"Legal"},{"string_value":"Marketing"},{"string_value":"Supply Chain"},{"string_value":"Sustain"},{"string_value":"untagged"}]},{"field":"item","operator":"OPERATOR_NOT_EQUAL","categorical_values":[{"string_value":"target 2026"}]}]},"is_running_total":true,"temporality":"TEMPORALITY_OVER_TIME"},"extension_options":{"allowed_dimensions":["bu2","product_name","category_name"],"allowed_granularities":["GRANULARITY_BY_DAY","GRANULARITY_BY_WEEK","GRANULARITY_BY_MONTH","GRANULARITY_BY_QUARTER","GRANULARITY_BY_YEAR"],"offset_from_today":0,"use_dynamic_offset":true,"dimension_links":[]}},"options":{"time_zone":"UTC","language":"LANGUAGE_EN_US","locale":"LOCALE_EN_US"}}}
]
```

#### POST /api/3.16/sites/{siteLuid}/labels

```json
[
  {"body":{"contentList":{"content":[{"id":"{resourceLuid}","contentType":"workbook"}]}}},
  {"body":{"contentList":{"content":[{"id":"{resourceLuid}","contentType":"datasource"}]}}},
  {"body":{"contentList":{"content":[{"id":"{resourceLuid}","contentType":"flow"}]}}}
]
```

#### POST /api/3.22/sites/{siteLuid}/labels

```json
[
  {"body":{"contentList":{"content":[{"id":"{resourceLuid}","contentType":"datasource"}]}}}
]
```

#### POST /services/rpc/custom_domains_service/getSiteCustomDomainSettings

```json
[
  {"body":{"site_luid":"{resourceLuid}"}}
]
```

#### POST /vizportal/api/web/v1/actorVisibleResourceTypes

```json
[
  {"body":{"method":"actorVisibleResourceTypes","params":null}}
]
```

#### POST /vizportal/api/web/v1/checkPersonalAccessTokenCreationIsAllowed

```json
[
  {"body":{"method":"checkPersonalAccessTokenCreationIsAllowed","params":{}}}
]
```

#### POST /vizportal/api/web/v1/exploreContent

```json
[
  {"body":{"method":"exploreContent","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"contentType","values":["project","workbook","datasource","flow"]}]},"order":[{"field":"contentTypeOrder","ascending":true},{"field":"tableType","ascending":true},{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"project":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/exploreFavoriteContentForUser

```json
[
  {"body":{"method":"exploreFavoriteContentForUser","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"contentType","values":["workbook","datasource","project","view","dataRole","flow","lens","collection"]}]},"page":{"startIndex":0,"maxItems":1000}}}}
]
```

#### POST /vizportal/api/web/v1/getActionableObjects

```json
[
  {"body":{"method":"getActionableObjects","params":{"authorizables":{"type":"project","ids":["{resourceId}"]}}}}
]
```

#### POST /vizportal/api/web/v1/getAdminInsightsConfiguration

```json
[
  {"body":{"method":"getAdminInsightsConfiguration","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getAdminInsightsProjectId

```json
[
  {"body":{"method":"getAdminInsightsProjectId","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getAllOIDCConfigurations

```json
[
  {"body":{"method":"getAllOIDCConfigurations","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getAllowedResourceActionsForActor

```json
[
  {"body":{"method":"getAllowedResourceActionsForActor","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getAllSAMLConfigurations

```json
[
  {"body":{"method":"getAllSAMLConfigurations","params":null}}
]
```

#### POST /vizportal/api/web/v1/getArchivedContentForUser

```json
[
  {"body":{"method":"getArchivedContentForUser","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"contentType":"workbook"}}},
  {"body":{"method":"getArchivedContentForUser","params":{"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"contentType":"workbook"}}}
]
```

#### POST /vizportal/api/web/v1/getArchivedFieldValues

```json
[
  {"body":{"method":"getArchivedFieldValues","params":{"field":"ownerId","labelMatchText":"","page":{"startIndex":0,"maxItems":50},"contentType":"workbook"}}}
]
```

#### POST /vizportal/api/web/v1/getBackgroundJobExtendedInfo

```json
[
  {"body":{"method":"getBackgroundJobExtendedInfo","params":{"backgroundJobId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getBackgroundJobs

```json
[
  {"body":{"method":"getBackgroundJobs","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"taskType","values":["Extract","Flow","Subscription","Encryption","Bridge"]},{"operator":"eq","field":"siteId","value":"{resourceId}"}]},"order":[{"field":"jobRequestedTime","ascending":false}],"page":{"startIndex":0,"maxItems":100}}}}
]
```

#### POST /vizportal/api/web/v1/getBackgroundJobStatistics

```json
[
  {"body":{"method":"getBackgroundJobStatistics","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"}]}}}}
]
```

#### POST /vizportal/api/web/v1/getContentForUser

```json
[
  {"body":{"method":"getContentForUser","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"contentType","values":["project","workbook","datasource","flow"]}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"userId":"{resourceId}"}}},
  {"body":{"method":"getContentForUser","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"contentType","values":["project","workbook","datasource","flow"]}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":600},"userId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getCustomizedViews

```json
[
  {"body":{"method":"getCustomizedViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal"]}}},
  {"body":{"method":"getCustomizedViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal"]}}},
  {"body":{"method":"getCustomizedViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal"]}}},
  {"body":{"method":"getCustomizedViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal"]}}}
]
```

#### POST /vizportal/api/web/v1/getDataAlerts

```json
[
  {"body":{"method":"getDataAlerts","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"userId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getDataAlerts","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"userId","value":"{resourceId}"}]},"order":[{"field":"title","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getDataAlerts","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getDataConnections

```json
[
  {"body":{"method":"getDataConnections","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getDataConnections","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"order":[{"field":"connectionTypeDisplayName","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getDataConnections","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getDataConnections","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"flowId","value":"{resourceId}"}]},"order":[{"field":"connectionTypeDisplayName","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}}
]
```

#### POST /vizportal/api/web/v1/getDatasource

```json
[
  {"body":{"method":"getDatasource","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getDatasourceActions

```json
[
  {"body":{"method":"getDatasourceActions","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getDatasources

```json
[
  {"body":{"method":"getDatasources","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","connectedWorkbooksCount"]}}},
  {"body":{"method":"getDatasources","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","connectedWorkbooksCount"]}}},
  {"body":{"method":"getDatasources","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"id","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getDatasources","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"repositoryUrl","values":["Odoo COA"]}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getDatasources","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"isPublished","value":true},{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","connectedWorkbooksCount"]}}},
  {"body":{"method":"getDatasources","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","connectedWorkbooksCount"]}}}
]
```

#### POST /vizportal/api/web/v1/getDatasourcesWithCaps

```json
[
  {"body":{"method":"getDatasourcesWithCaps","params":{"page":{"startIndex":0,"maxItems":50},"filter":{"operator":"and","clauses":[{"operator":"eq","field":"isPublished","value":true},{"operator":"matches","value":""},{"operator":"eq","field":"repositoryUrl","value":"Test"}]},"order":[],"statFields":[],"caps":[26,49,0]}}}
]
```

#### POST /vizportal/api/web/v1/getDependentDataSources

```json
[
  {"body":{"method":"getDependentDataSources","params":{"dataSourceId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getDestinationProjects

```json
[
  {"body":{"method":"getDestinationProjects","params":{"filter":{"operator":"and","clauses":[{"operator":"matches","value":""}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":1000},"contentType":"project","sourceIds":[]}}}
]
```

#### POST /vizportal/api/web/v1/getEffectivePermissions

```json
[
  {"body":{"method":"getEffectivePermissions","params":{"userIds":["{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}"],"authorizables":{"type":"project","ids":["{resourceId}"]}}}}
]
```

#### POST /vizportal/api/web/v1/getExistingMaskedContentMigrationInfo

```json
[
  {"body":{"method":"getExistingMaskedContentMigrationInfo","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getExplicitPermissions

```json
[
  {"body":{"method":"getExplicitPermissions","params":{"authorizables":{"type":"project","ids":["{resourceId}"]}}}}
]
```

#### POST /vizportal/api/web/v1/getExtractEncryptionStats

```json
[
  {"body":{"method":"getExtractEncryptionStats","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getExtractRefreshSchedulingForDatasource

```json
[
  {"body":{"method":"getExtractRefreshSchedulingForDatasource","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getExtractTasks

```json
[
  {"body":{"method":"getExtractTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getExtractTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getExtractTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getExtractTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"}]},"order":[{"field":"targetName","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}}
]
```

#### POST /vizportal/api/web/v1/getFlow

```json
[
  {"body":{"method":"getFlow","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getFlowActions

```json
[
  {"body":{"method":"getFlowActions","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getFlowInputSteps

```json
[
  {"body":{"method":"getFlowInputSteps","params":{"flowId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getFlowOutputSteps

```json
[
  {"body":{"method":"getFlowOutputSteps","params":{"flowId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getFlows

```json
[
  {"body":{"method":"getFlows","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1000}}}},
  {"body":{"method":"getFlows","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"id","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getFlows","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getGroup

```json
[
  {"body":{"method":"getGroup","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getGroups

```json
[
  {"body":{"method":"getGroups","params":{"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getGroups","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"id","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1},"includeUserCount":false}}},
  {"body":{"method":"getGroups","params":{"page":{"startIndex":0,"maxItems":600}}}}
]
```

#### POST /vizportal/api/web/v1/getLandingPageSiteMetadata

```json
[
  {"body":{"method":"getLandingPageSiteMetadata","params":{}}},
  {"body":{"method":"getLandingPageSiteMetadata"}}
]
```

#### POST /vizportal/api/web/v1/getLanguages

```json
[
  {"body":{"method":"getLanguages","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getLocalAuthenticationConfiguration

```json
[
  {"body":{"method":"getLocalAuthenticationConfiguration","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getLocales

```json
[
  {"body":{"method":"getLocales","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getMarkAnimationEnabledSetting

```json
[
  {"body":{"method":"getMarkAnimationEnabledSetting","params":{"user":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getMostRecentFlowOutputStepRun

```json
[
  {"body":{"method":"getMostRecentFlowOutputStepRun","params":{"flowId":"{resourceId}","completedRunsOnly":false}}},
  {"body":{"method":"getMostRecentFlowOutputStepRun","params":{"flowId":"{resourceId}","completedRunsOnly":true}}}
]
```

#### POST /vizportal/api/web/v1/getNotificationEnabledSettingsForSite

```json
[
  {"body":{"method":"getNotificationEnabledSettingsForSite","params":{"siteId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getNotificationEnabledSettingsForUser

```json
[
  {"body":{"method":"getNotificationEnabledSettingsForUser","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getOAuthClients

```json
[
  {"body":{"method":"getOAuthClients","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getOAuthCredentials

```json
[
  {"body":{"method":"getOAuthCredentials","params":{"page":{"startIndex":0,"maxItems":1000}}}}
]
```

#### POST /vizportal/api/web/v1/getPersonalAccessTokenNames

```json
[
  {"body":{"method":"getPersonalAccessTokenNames","params":{"userId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getPrivateConnections

```json
[
  {"body":{"method":"getPrivateConnections","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getProject

```json
[
  {"body":{"method":"getProject","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getProjectActions

```json
[
  {"body":{"method":"getProjectActions","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getProjectAncestors

```json
[
  {"body":{"method":"getProjectAncestors","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getProjectExplicitPermissions

```json
[
  {"body":{"method":"getProjectExplicitPermissions","params":{"authorizables":{"type":"project","ids":["{resourceId}"]}}}}
]
```

#### POST /vizportal/api/web/v1/getProjects

```json
[
  {"body":{"method":"getProjects","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"topLevelProject","value":true}]},"order":[{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getProjects","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"id","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getProjects","params":{"filter":{"operator":"and","clauses":[{"operator":"in","field":"id","values":["{resourceId}"]}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getProjects","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getRemoteRefreshSchedules

```json
[
  {"body":{"method":"getRemoteRefreshSchedules","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getRunFlowTasks

```json
[
  {"body":{"method":"getRunFlowTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"flowId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1000}}}},
  {"body":{"method":"getRunFlowTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"flowId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getRunFlowTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"},{"operator":"eq","field":"taskType","value":"FlowTask"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getRunFlowTasks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"},{"operator":"eq","field":"taskType","value":"LinkedTask"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getServerSettingsUnauthenticated

```json
[
  {"body":{"method":"getServerSettingsUnauthenticated","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getServerUsersWithToken

```json
[
  {"body":{"method":"getServerUsersWithToken","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"username","value":"<redacted-email>"},{"operator":"eq","field":"domainName","value":"{resourceLuid}"}]},"pageWithToken":"<redacted>"}}}
]
```

#### POST /vizportal/api/web/v1/getSessionInfo

```json
[
  {"body":{"method":"getSessionInfo","params":{}}},
  {"body":{"method":"getSessionInfo","params":null}},
  {"body":{"method":"getSessionInfo"}}
]
```

#### POST /vizportal/api/web/v1/getSiteLicensingConsumptionInfo

```json
[
  {"body":{"method":"getSiteLicensingConsumptionInfo","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getSiteSAMLAuthSettingForEmbeddedViews

```json
[
  {"body":{"method":"getSiteSAMLAuthSettingForEmbeddedViews","params":null}}
]
```

#### POST /vizportal/api/web/v1/getSitesAndTenantsAcrossAllPods

```json
[
  {"body":{"method":"getSitesAndTenantsAcrossAllPods","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getSiteSettingsForSiteAdmin

```json
[
  {"body":{"method":"getSiteSettingsForSiteAdmin","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getSiteUsers

```json
[
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"}]},"order":[{"field":"displayName","ascending":true}],"page":{"startIndex":0,"maxItems":99}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"ServerAdministrator"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"SiteAdministratorCreator"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"SiteAdministratorExplorer"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"SupportUser"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"Creator"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"ExplorerCanPublish"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"Explorer"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"Viewer"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteRole","value":"Unlicensed"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"username","value":"<redacted-email>"},{"operator":"eq","field":"domainName","value":"{resourceLuid}"}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"}]},"order":[{"field":"displayName","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"ServerAdministrator"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"SiteAdministratorCreator"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"SiteAdministratorExplorer"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"SupportUser"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"Creator"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"ExplorerCanPublish"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"Explorer"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"Viewer"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"},{"operator":"eq","field":"siteRole","value":"Unlicensed"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSiteUsers","params":{"filter":{"operator":"and","clauses":[{"operator":"has","field":"groupIds","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getSiteUsersWithToken

```json
[
  {"body":{"method":"getSiteUsersWithToken","params":{"order":[{"field":"displayName","ascending":true}],"pageWithToken":"<redacted>"}}}
]
```

#### POST /vizportal/api/web/v1/getSubscriptions

```json
[
  {"body":{"method":"getSubscriptions","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSubscriptions","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"order":[{"field":"subject","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getSubscriptions","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}},
  {"body":{"method":"getSubscriptions","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"order":[{"field":"subject","ascending":true}],"page":{"startIndex":0,"maxItems":100}}}},
  {"body":{"method":"getSubscriptions","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"siteId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0}}}}
]
```

#### POST /vizportal/api/web/v1/getSuspendedDataAlertNotificationSetting

```json
[
  {"body":{"method":"getSuspendedDataAlertNotificationSetting","params":{"user":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getSuspendedSubscriptionNotificationSetting

```json
[
  {"body":{"method":"getSuspendedSubscriptionNotificationSetting","params":{"user":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getSystemBannersForUser

```json
[
  {"body":{"method":"getSystemBannersForUser","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getToastAutoDismissSetting

```json
[
  {"body":{"method":"getToastAutoDismissSetting","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getTrials

```json
[
  {"body":{"method":"getTrials","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getUserConnectedDevices

```json
[
  {"body":{"method":"getUserConnectedDevices","params":{"userId":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getUserRefreshTokenCount

```json
[
  {"body":{"method":"getUserRefreshTokenCount","params":{"username":"<redacted>","domainName":"<redacted>"}}}
]
```

#### POST /vizportal/api/web/v1/getUsers

```json
[
  {"body":{"method":"getUsers","params":{"page":{"startIndex":0,"maxItems":1},"filter":{"operator":"and","clauses":[{"operator":"in","field":"luid","values":["{resourceLuid}"]}]},"order":[],"statFields":[]}}}
]
```

#### POST /vizportal/api/web/v1/getUserSelectableTimeZones

```json
[
  {"body":{"method":"getUserSelectableTimeZones","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getUserSettings

```json
[
  {"body":{"method":"getUserSettings","params":{"username":"<redacted>","domainName":"<redacted>"}}}
]
```

#### POST /vizportal/api/web/v1/getUsersGroupMembership

```json
[
  {"body":{"method":"getUsersGroupMembership","params":{"userIds":["{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}","{resourceId}"]}}}
]
```

#### POST /vizportal/api/web/v1/getView

```json
[
  {"body":{"method":"getView","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getViewByPath

```json
[
  {"body":{"method":"getViewByPath","params":{"path":"operationaldashboard/Sheet1"}}}
]
```

#### POST /vizportal/api/web/v1/getViewerControlledTheme

```json
[
  {"body":{"method":"getViewerControlledTheme","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getViewerControlledVizTheme

```json
[
  {"body":{"method":"getViewerControlledVizTheme","params":{}}}
]
```

#### POST /vizportal/api/web/v1/getViews

```json
[
  {"body":{"method":"getViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"order":[{"field":"index","ascending":true},{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","favoritesTotal"]}}},
  {"body":{"method":"getViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","favoritesTotal"]}}},
  {"body":{"method":"getViews","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","favoritesTotal"]}}}
]
```

#### POST /vizportal/api/web/v1/getWorkbook

```json
[
  {"body":{"method":"getWorkbook","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getWorkbookActions

```json
[
  {"body":{"method":"getWorkbookActions","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getWorkbookDataFreshnessPolicy

```json
[
  {"body":{"method":"getWorkbookDataFreshnessPolicy","params":{"id":"{resourceId}"}}}
]
```

#### POST /vizportal/api/web/v1/getWorkbooks

```json
[
  {"body":{"method":"getWorkbooks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"id","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":1}}}},
  {"body":{"method":"getWorkbooks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","favoritesTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","subscriptionsTotal"]}}},
  {"body":{"method":"getWorkbooks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"datasourceId","value":"{resourceId}"}]},"order":[{"field":"hitsTotal","ascending":false},{"field":"name","ascending":true}],"page":{"startIndex":0,"maxItems":100},"statFields":["hitsTotal","favoritesTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","subscriptionsTotal"]}}},
  {"body":{"method":"getWorkbooks","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"ownerId","value":"{resourceId}"}]},"page":{"startIndex":0,"maxItems":0},"statFields":["hitsTotal","favoritesTotal","hitsLastOneMonthTotal","hitsLastThreeMonthsTotal","hitsLastTwelveMonthsTotal","subscriptionsTotal"]}}}
]
```

#### POST /vizportal/api/web/v1/getWorkbookVersions

```json
[
  {"body":{"method":"getWorkbookVersions","params":{"filter":{"operator":"and","clauses":[{"operator":"eq","field":"workbookId","value":"{resourceId}"}]},"order":[{"field":"versionNumber","ascending":false}],"page":{"startIndex":0,"maxItems":1000}}}}
]
```

#### POST /vizportal/api/web/v1/hasSiteLicensingConsumptionInfo

```json
[
  {"body":{"method":"hasSiteLicensingConsumptionInfo","params":{}}}
]
```

#### POST /vizportal/api/web/v1/hasUnseenNotifications

```json
[
  {"body":{"method":"hasUnseenNotifications","params":{}}}
]
```

#### POST /vizportal/api/web/v1/isMfaEnforcedOnThisSite

```json
[
  {"body":{"method":"isMfaEnforcedOnThisSite","params":{}}}
]
```

</details>

### Remaining coverage boundaries

An enabled detail template has now been exercised for each populated resource family described above. This remains an account/version snapshot, not enumeration of every object or every UI action. Empty Favorites/Shared/My Collections/default Personal Space/Tasks, disabled Labels/Packages, and the unclassified VizQL POST surface prevent a truthful “all nested endpoints work” claim. Other users/groups, extra connector types, private connections, every workbook sheet/filter, every collection permission variant, task details without an existing LUID, and disabled setup flows remain unverified. No fixtures, licenses or settings were changed to remove those boundaries.

## Controlled workflow execution test: Test flow

On 16 December 2026, after the read-only audit, the user selected [Test flow, numeric ID 373165](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/flows/373165/overview) for an execution/data-retrieval test and identified their own run around 10:49 Asia/Jakarta. This specific test submitted one real workflow run. It is a scope change from the earlier read-only phases, not a claim that those phases ran outputs.

### Execution and terminal result

| Observation | Result |
| --- | --- |
| Cause returned by Tableau | Saved Odoo source authentication rejected: username/password combination was invalid for `odoo.jala.tech` |
| Flow / selected output | Test flow `373165`, published LUID `8df57696-0233-4214-9f05-c828c28e76d1`; single output `364991` |
| Flow-definition preservation | Published flow file SHA-256 unchanged before/after; `getFlow.updatedAt` unchanged |
| Processing | Started 10:52:20.092; completed 10:52:20.498 Asia/Jakarta |
| Queue / job | Background job `201792279`, flow run `5431256`, output run `8541217`; observed PENDING before terminal failure |
| Run permission | `getFlowActions({id: "373165"})` returned `runFlow: true` |
| Script submission | One `POST /vizportal/api/web/v1/runFlowOnOutputSteps` at 10:51:28.111 Asia/Jakarta; HTTP 200 with `{ "result": {} }` |
| Terminal outcome | FAILED, 0 rows produced; error `286003`, same as the prior user run |
| User's prior run | Flow run `5431238`, output run `8541191`; started 10:49:17.522 and failed 10:49:17.962 Asia/Jakarta; 0 rows |

The exact request came from the user's captured browser request; scripts parsed it as data rather than executing copied cURL text. It selected the same single output, full rather than incremental mode, and no parameter overrides:

```json
{
  "method": "runFlowOnOutputSteps",
  "params": {
    "flowId": "373165",
    "flowOutputStepIds": [
      "364991"
    ],
    "flowRunSpecOutputStepParams": [
      {
        "isIncremental": false,
        "flowOutputStepId": 364991
      }
    ],
    "parameterParams": []
  }
}
```

The script used the existing browser session/XSRF transport. No separate REST sign-in or PAT was created. Only one submission was sent; a failed run was not automatically retried. The empty HTTP 200 acknowledgment is **not** success: subsequent reads established PENDING and then FAILED for a new run ID distinct from the user's prior run.

Monitoring used `getMostRecentFlowOutputStepRun({flowId: "373165", completedRunsOnly: false})`, a current-site `getBackgroundJobs` list filtered to Flow tasks and sorted by descending `jobRequestedTime`, and `getBackgroundJobExtendedInfo({backgroundJobId: "201792279"})`. These private numeric job/run IDs must not be assumed interchangeable with public REST LUIDs.

### Data retrieval from the existing output

The flow's declared output datasource could be inspected with `getDatasource`. The connection-list companion ID was not a valid datasource-detail ID in the tested request, so the data read used the actual output step's `datasourceId` and the LUID returned by its successful detail read.

| Read | Result |
| --- | --- |
| Data freshness boundary | Existing output metadata was modified on 11 December 2026; this sample was **not generated by the failed test run** |
| VDS `POST /api/v1/vizql-data-service/query-datasource` | HTTP 200; 3 selected dimension fields, `options.rowLimit: 5`, 5 result rows |
| VDS `POST /api/v1/vizql-data-service/read-metadata` | HTTP 200; 45 field definitions |

Actual row values, field captions and credentials are excluded from this record. Reading old published output is independently successful even though refreshing it through this flow currently fails.

This proves the private run-submission contract, permission, asynchronous tracking and error retrieval for this flow, plus bounded reading of its existing output. **Successful end-to-end execution remains unverified** until the Odoo saved connection can authenticate. No connection changes, SQL edits, authoring saves or project-code changes were made. The workflow-definition comparison does not claim output execution is intrinsically read-only.

Sanitized temporary evidence: `/tmp/tableau-endpoint-research-d7z3z5x0/workflow-execution-test.json`. Session values and original cURL text were held in memory and cleared from the clipboard; no credentials are included in that evidence.

## Authentication and version boundaries

Tableau's supported REST sign-in returns a credentials token used in `X-Tableau-Auth`. The documented authentication choices include personal access tokens and applicable JWT flows; browser SSO and session-cookie replay are a separate mechanism. A working cookie against `/vizportal` or `/flow-editor` does not establish that it can be substituted for a REST credentials token, a SCIM bearer token, or a Cloud Manager session token. [REST authentication](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_auth.htm), [REST authentication methods](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref_authentication.htm), [SCIM authentication](https://help.tableau.com/current/api/scim-api/en-us/docs/authentication.html), [Cloud Manager authentication](https://help.tableau.com/current/api/cloud-manager/en-us/docs/authentication.html).

Classic REST paths use `/api/{api-version}/...`; many newer resource-versioned APIs use `/api/-/...` with their own version negotiation. The newer reference also includes service-specific prefixes, such as Knowledge Graph's `/api/v1/knowledge`; preserve each schema's exact path. A browser bundle's use of an old REST version does not identify the server's maximum supported version. Each reference method specifies versions, permission requirements, and, where relevant, scopes or licenses. The public reference covers both Tableau Cloud and Tableau Server. [REST API/resource versions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_versions.htm), [new REST reference](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html).

The documented instance-specific OpenAPI discovery route is `GET /services/specifications/openapi`. Anonymous and subsequent authenticated session reads of that exact path on this pod both returned **HTTP 500**. No tenant OpenAPI schema was obtained. This result alone does not show that resource-versioned APIs are unavailable: authentication or a service error could explain it. [Official discovery route](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_versions.htm).

## Official endpoint families

| Family | Host / prefix | Purpose | Authentication / availability boundary |
| --- | --- | --- | --- |
| Classic REST | Pod `/api/{api-version}` | Content, flows, projects, users, permissions, jobs, publishing, downloads, exports and administration | REST credentials token, method permissions and supported version; Cloud REST is permanently enabled. |
| Cloud Manager | `https://cloudmanager.tableau.com/api/v1` | Tenant/site administration and related integrations | Cloud administrator role and separate TCM authentication; not the target pod's browser session. |
| Metadata GraphQL | Pod `/api/metadata/graphql` | Catalog metadata, schema and lineage | REST credentials token; Cloud license boundary described below. |
| Resource-versioned / newer REST | Pod `/api/-` and schema-specific prefixes | Collections, Pulse, settings, identity pools, content exploration and other newer services | Method-specific auth, versions, scopes, license and Cloud/Server support; retired methods remain in the documentation. |
| SCIM | `https://scim.online.tableau.com/pods/{pod-id}/sites/{site-id}/scim/v2` | User and group provisioning | SCIM enabled, supported identity provider, SCIM bearer token and administrator setup. |
| VizQL Data Service | Pod `/api/v1/vizql-data-service` | Query published/composable data models and inspect datasource metadata | REST credentials for the published-source integration; workbook-session context and permissions for workbook queries. |
| Web application internal APIs | Pod `/vizportal`, `/flow-editor`, `/services/rpc`, other asset-discovered prefixes | Browser feature parity including Prep authoring | Session and XSRF, feature flags, undocumented application contracts. |

Sources: [REST reference](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm), [resource-versioned reference](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html), [Metadata API](https://help.tableau.com/current/api/metadata_api/en-us/), [VDS schema](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_openapi_schema.html), [SCIM API](https://help.tableau.com/current/api/scim-api/en-us/index.html), [TCM API](https://help.tableau.com/current/api/cloud-manager/en-us/index.html).

## Tenant web-application source inventory

This section is **tenant asset discovered**, except for the earlier live results explicitly recorded above. Static collection fetched five public JavaScript assets from this exact pod without cookies or credentials. The initial static collection did not call discovered operation endpoints. Subsequent authorized listing/metadata reads are recorded separately above; neither phase changed Tableau content or executed flow outputs. The source bundle is a first-party artifact, but shared Server/Cloud and desktop/web code prevents treating every entry as enabled here.

### Coverage and navigation

| Inventory | Count | Evidence and counting unit |
| --- | ---: | --- |
| Metadata / VDS | 1 GraphQL endpoint / 5 VDS operations | Official schemas; account access unverified |
| Named browser GraphQL queries | 302 | Compiled query templates over one experimental HTTP route; not additional HTTP endpoints |
| Official classic + resource-versioned REST | 485 | Literal signatures in current public references; tenant availability unverified |
| Other service/search/browser API routes | 22 | Direct transport call evidence, distinct from RPC methods; overlaps with official APIs are possible |
| Prep | 112 | Canonical HTTP verb/bundle-route shapes, from 130 observed templates across 1,500 webpack modules |
| Prep unresolved candidates | 24 | Literals/prefixes without a complete method contract; **not additional confirmed endpoints** |
| Separate SCIM / Cloud Manager | 12 / 78 | Official API signatures on separate services; browser login is not sufficient evidence of access |
| Service RPC | 19 | Distinct service/method POST pairs recovered from `TagRequest` |
| VizPortal | 569 | Distinct default-POST RPC method/path pairs recovered from request classes and literal generic requests |

These counts must not be added into a claim about the total server surface. Public-reference signatures preserve some aliases/placeholder spellings; Prep canonicalizes them; GraphQL fields and RPC operation names are different counting units. The supported REST tables retain historical and Server-only material for discovery rather than asserting universal Cloud support.

Start with [session recipes](#session-replay-and-identifier-rules), [VizPortal](#vizportal-rpc-methods), [service RPC](#service-rpc-methods), [Prep](#prep-editor-routes), [additional browser routes](#additional-browser-http-routes), or the [official REST inventory](#supported-rest-inventory). The long source tables are collapsible.

### Asset provenance

Collected at **2026-12-16 02:12:22 Asia/Jakarta** (2026-12-15 19:12:22 UTC). All five asset reads returned HTTP 200 and JavaScript. Fingerprints identify the exact analyzed bytes, not a backend API version.

| Asset / first-party source | Bytes | SHA-256 |
| --- | ---: | --- |
| [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2) | 440,927 | `2e4442f6ce4ea07b6d78b303761fad0aa25a5c3c97b2a2be42b96312810e899d` |
| [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0) | 6,570,089 | `00aa565bfc64eaec4e6dca1480bbb3e19353356aae5d4b4045e6b752e36fc682` |
| [prep-webapp.js](https://prod-apsoutheast-a.online.tableau.com/flow-editor/static/webApp.js?1796427869885) | 9,006,646 | `edef92fe86731289a4375b353faf955ee516fe19db7f247b1ce5828183213673` |
| [vendors-vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vendors-vizportal.js?6cddd6c179d2127e14f6) | 12,435,825 | `221e178762e80909b23215ba6f4a37750845a43b57451fd29b18b5944dd7ad86` |
| [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6) | 8,488,551 | `7d5dec6aac55408404bf1ba039f136e79891de1b816b7716ad110e395b3f09de` |

All table source positions are **zero-based UTF-16 code-unit offsets** in the decoded JavaScript string, with the webpack module ID beside them. They are not byte offsets. `Not recovered` means this extraction did not recover parameter keys; it does not mean an empty request is valid. Recovered keys are unions of observed call-site object keys, not required/optional schemas. They omit nested schemas, defaults, conditional fields and inherited/spread properties.

The referenced `vizportal.js.map` and Prep `flow-editor/static/webApp.js.map` both returned HTTP 404. Analysis parsed the minified JavaScript with Acorn; it did not execute downloaded bundles. Definitions, literal constructors, HTTP helper mappings and call sites were followed to their transport where possible. No authenticated session or data-bearing flow archive was stored with these static research assets.

### Session replay and identifier rules

The tested login handoff was Chrome's authenticated request copied as cURL, parsed as data into process memory. The copied command was **not executed**. Cookies were cleared from the clipboard after import and were not written into the repository. A parser must correctly decode shell quoting, including Bash ANSI-C Unicode escapes; an earlier incomplete decoder altered SQL punctuation. Prefer an explicit structured cookie/header export over interpreting arbitrary shell commands in a future implementation.

For tested browser POSTs, preserve `workgroup_session_id`, the `XSRF-TOKEN` cookie and matching `X-XSRF-TOKEN` header, JSON content type, origin, and route-appropriate referrer. Authentication requirements are endpoint-specific: the published-flow download worked with the session cookie alone. Browser-cookie replay does not prove a REST token exchange exists. No PAT was created. Scripts issued their own HTTP requests, but Chrome remained open during the proof; a fully quit browser, session lifetime, script-controlled refresh and revocation have not been tested.

Identifier namespaces differ: project/flow list responses can use numeric IDs, download routes use a published flow LUID, editor calls use a draft LUID, execution uses node UUIDs and flow hashes. Do not substitute one for another. “Catalogs” in the successful listing means project folders. Full Tableau Catalog database/table/column discovery is a separate capability requiring further verification.

### Reproducible contracts from the earlier session

The following are sanitized request shapes, not ready-to-run requests. They document the earlier experiments; the current inventory did not repeat writes. Use a freshly authenticated session and current identifiers rather than historical draft values.

**Project listing** — `POST /vizportal/api/web/v1/getProjects`:

```json
{
  "method": "getProjects",
  "params": {
    "filter": {
      "operator": "and",
      "clauses": [{"operator": "eq", "field": "topLevelProject", "value": true}]
    },
    "order": [{"field": "name", "ascending": true}],
    "page": {"startIndex": 0, "maxItems": 100}
  }
}
```

This returned 13 top-level projects. Omitting `filter` returned 16 including 3 nested projects. Pagination with `maxItems: 5` and start indexes 0, 5, 10 and 15 returned 5, 5, 5 and 1 items; the last response reported `totalCount: 16` and `moreItems: false`.

**Flow listing** — `POST /vizportal/api/web/v1/getFlows`:

```json
{
  "method": "getFlows",
  "params": {
    "order": [{"field": "name", "ascending": true}],
    "page": {"startIndex": 0, "maxItems": 100}
  }
}
```

This returned 16 flows and `moreItems: false`. Associated browser calls included `getFlow`, `getFlowActions`, `getFlowOutputSteps`, `getMostRecentFlowOutputStepRun` and `getRunFlowTasks`. Their appearance in browser traffic alone is not a complete script verification of each method. `getFlowOutputSteps` used `params: {"flowId": "404396"}`.

**Published document** — `GET /t/{site-content-url}/flows/{flow-luid}.tflx`. The Tier 3 response was a 165,827-byte ZIP attachment with content type `application/x-tfl`. Its `flow` JSON, `displaySettings`, `maestroMetadata` and thumbnails allow graph inspection without executing outputs. An embedded Excel member also existed; business rows were not included in this research. SQL export encoding/obfuscation can differ from the editor's representation. Preserve the native document and compare exact query strings; do not normalize operators or decode SQL by guesswork. The single `LoadSqlProxy` node refers to a published datasource whose underlying SQL was not established by this download.

**Draft read** — `GET /flow-editor/api/flows/{flowLuid}/draft`, followed by `GET /flow-editor/api/drafts/{draftLuid}?draftLuid={draftLuid}`. The draft response contains `metadata` and `doc`; `doc` is the Maestro wrapper containing `loomDoc`, `displaySettings`, `metadata` and `svgThumbnail`. Opening an authoring session can create mutable draft state even though no published content changes. Draft creation semantics were not isolated in this research.

**SQL preview** — `POST /flow-editor/api/flowOperations?draftLuid={draftLuid}`:

```json
{
  "runToSpecifiers": [{
    "runToSpecifier": ".RunToNode",
    "nodeId": "{target-node-uuid}",
    "runType": "DEFAULT",
    "parameterOverrides": null
  }],
  "prevNodeId": "{target-node-uuid}",
  "localFileName": "",
  "compMode": null,
  "includeFlowMetadata": true,
  "includeExecutionPlans": false,
  "doc": "<loomDoc object; replace this string with the actual object>",
  "fieldOrder": {"fieldOrdering": ["<existing field IDs>"]},
  "filter": null
}
```

Clone `loomDoc` and replace only `nodes[targetNodeId].relation.query`. The tested target was Custom SQL 4, UUID `708a8b02-4046-4e8c-9134-dd3a1e74e0aa`. The valid preview wrapped its original SELECT as `SELECT * FROM (<original SELECT>) AS jala_sql_preview WHERE TRUE LIMIT 5`. The invalid preview used `SELECT * FROM (SELECT FROM) AS jala_sql_preview WHERE TRUE LIMIT 5`. This is evidence for that SELECT and PostgreSQL connection, not proof any SQL can be safely wrapped or that a LIMIT bounds all upstream computation.

Inspect `flowState.status.runningStatus`, `flowState.errorInfo.nodeErrors[targetNodeId]`, and `flowState.schema.columnSchema`. The invalid request returned a PostgreSQL syntax error at `)` (position 45), including the targeted node. The valid request finished with no node errors and 14 user columns. HTTP 200 can still contain `FailedToStart`. An in-memory preview document was sent without calling draft autosave or publish; opening/editing the native UI can autosave independently, so a plugin must control which requests it issues.

**Bounded sample** — `POST /flow-editor/api/cacheOperations/runAnalyzerOnCacheRequest?draftLuid={draftLuid}`:

```json
{
  "uuid": "{new-request-uuid}",
  "flowHash": "{flowState.status.flowHash}",
  "analyzerDescriptor": {
    "name": "simpleResultAnalyzerDescriptor",
    "simpleResultAnalyzerContext": {"limit": 5, "hwmColumn": "hwmtableauinternal"}
  },
  "preAnalyzerTransforms": {"analysisFilter": null, "brushingFilter": null, "sorts": null}
}
```

Inspect `analyzerResults.simpleResultAnalyzerDescriptor.columnNames`, `rowValues` and `errors`. The result had 3 rows and 14 user columns plus the internal high-water-mark column, with no errors. Row values are excluded here. The browser also used `totalRowCountAnalyzerDescriptor`; that descriptor was not separately script-verified. Preview reads execute source queries and can consume database resources, even when no output is run.

**Save and publish, only on an explicit request** — `POST /flow-editor/api/drafts/{draftLuid}?draftLuid={draftLuid}` takes `{"doc": <full Maestro wrapper>, "draftVersion": <latest metadata.draftVersion>}`. `POST .../autosave` is a separate draft write. Publish uses `POST /flow-editor/api/drafts/{draftLuid}/publish?draftLuid={draftLuid}`:

```json
{
  "doc": "<full Maestro wrapper object>",
  "flowGraph": "<existing PNG data URL>",
  "svgThumbnail": "<existing raw SVG markup>",
  "credentialsEmbedMode": "Implicit",
  "draftVersion": "<latest draft version, preserving its native type>"
}
```

Read the latest draft version before writing; HTTP 409 requires reconciling concurrent edits rather than a blind retry. These historical payload fields are not a guarantee that future editor versions accept the same document. Preserve original thumbnails and credential metadata. `GET /flow-editor/api/flows/{flowLuid}/connectionsEmbeddingMetadata?draftLuid={draftLuid}` was used to compare embedding configuration; the similarly named setter is a write and was not needed.

The authorized harmless change inserted `WHERE TRUE AND` before the existing predicate, then restored the original. Published revisions 248 and 249 were read back; the final draft version observed was 15. All 20 query strings, all 18 output definitions, connections and credential metadata matched the original after restoration. The inventory collection made no additional authoring, publishing or output-run calls. Published revision numbers are historical evidence, not current-state checks.


### VizPortal RPC methods

Source: [pod VizPortal bundle](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6). Module `210181` constructs request `{method, params}` objects. Module `424606` sets `API_PREFIX = "vizportal/api/web/v1/"`, serializes that envelope, and defaults `sendRequest` to POST. Explicit GET support also exists in the transport; the table inventories the recovered default-POST contracts and does not assert that all GET aliases work.

For a listed method `name`, the default request is `POST /vizportal/api/web/v1/name` with `{"method":"name","params":{...}}`. The table records the complete path, request class/operation and observed keys. Much of this shared bundle concerns server initialization, identity migration, encryption, administrator settings, deletions and output runs. No such discovered operation was invoked for this inventory; a name beginning `get` is not a permission guarantee.

<details>
<summary>569 VizPortal method/path pairs</summary>

| Method | Path | Request class / operation | Observed parameter keys | Module : offset |
| --- | --- | --- | --- | --- |
| `POST` | `/vizportal/api/web/v1/acknowledgeUserIdentityConflicts` | `AcknowledgeUserIdentityConflictsRequest` | `ids` | 402841 : 342473 |
| `POST` | `/vizportal/api/web/v1/activateSiteEncryptionKey` | `ActivateSiteEncryptionKeyRequest` | `externalKeyId` | 52505 : 5507203 |
| `POST` | `/vizportal/api/web/v1/activateTrial` | `ActivateTrialRequest` | `trialType` | 919009 : 6005058 |
| `POST` | `/vizportal/api/web/v1/actorVisibleResourceTypes` | `GetActorVisibleResourceTypesRequest` | Not recovered | 62526 : 6001359 |
| `POST` | `/vizportal/api/web/v1/addFavorite` | `AddFavoriteRequest` | `objectId`, `objectType` | 695267 : 2596984 |
| `POST` | `/vizportal/api/web/v1/addKeyPairAuthCredential` | `AddKeyPairAuthCredentialRequest` | `dbClass`, `privateKey`, `privateKeyPassword`, `role`, `server`, `username` | 157026 : 2034639 |
| `POST` | `/vizportal/api/web/v1/addOAuthClients` | `AddOAuthClientsRequest` | `oauthClients` | 628547 : 2031456 |
| `POST` | `/vizportal/api/web/v1/addServiceAccountCredential` | `AddServiceAccountCredentialRequest` | `dbClass`, `text` | 264842 : 2035024 |
| `POST` | `/vizportal/api/web/v1/addTagsToDatasources` | `AddTagsToDatasourcesRequest` | `ids`, `tags` | 18527 : 2156640 |
| `POST` | `/vizportal/api/web/v1/addTagsToFlows` | `AddTagsToFlowsRequest` | `ids`, `tags` | 94858 : 2890115 |
| `POST` | `/vizportal/api/web/v1/addTagsToPublishedConnections` | `AddTagsToPublishedConnectionsRequest` | `ids`, `tags` | 364765 : 3746321 |
| `POST` | `/vizportal/api/web/v1/addTagsToPublishedConnectionTables` | `AddTagsToPublishedConnectionTablesRequest` | `ids`, `tags` | 903491 : 3793113 |
| `POST` | `/vizportal/api/web/v1/addTagsToViews` | `AddTagsToViewsRequest` | `ids`, `tags` | 31323 : 7429881 |
| `POST` | `/vizportal/api/web/v1/addTagsToWorkbooks` | `AddTagsToWorkbooksRequest` | `ids`, `tags` | 329559 : 8391403 |
| `POST` | `/vizportal/api/web/v1/addUsersToDataAlerts` | `AddUsersToDataAlertsRequest` | `dataAlertIds`, `userIds` | 438296 : 2352345 |
| `POST` | `/vizportal/api/web/v1/addUsersToSite` | `AddUsersToSiteRequest` | `siteRole`, `usernames` | 923630 : 8101294 |
| `POST` | `/vizportal/api/web/v1/approveClusterNode` | `ApproveClusterNodeRequest` | Not recovered | 114274 : 4675315 |
| `POST` | `/vizportal/api/web/v1/assignBaasClusterToPool` | `AssignClusterToPoolRequest` | Not recovered | 963619 : 4675660 |
| `POST` | `/vizportal/api/web/v1/auth/clientCertificateLogin` | `ClientCertificateLoginRequest` | Not recovered | 925995 : 342880 |
| `POST` | `/vizportal/api/web/v1/auth/kerberosLogin` | `KerberosLoginRequest` | Not recovered | 724011 : 353399 |
| `POST` | `/vizportal/api/web/v1/auth/sspiLogin` | `SspiLoginRequest` | Not recovered | 439160 : 351479 |
| `POST` | `/vizportal/api/web/v1/cancelBackgroundJob` | `CancelBackgroundJobRequest` | Not recovered | 600461 : 412528 |
| `POST` | `/vizportal/api/web/v1/cancelExtractCreation` | `CancelExtractCreationRequest` | `contentType`, `ids` | 153055 : 2564512 |
| `POST` | `/vizportal/api/web/v1/changeExtractToLiveActionOnDatasources` | `ChangeExtractToLiveActionOnDatasourcesRequest` | `ids`, `workbookId` | 818296 : 2157046 |
| `POST` | `/vizportal/api/web/v1/changeUserPassword` | `ChangeUserPasswordRequest` | `keyId`, `newEncryptedPassword`, `oldEncryptedPassword`, `userId` | 81593 : 8297658 |
| `POST` | `/vizportal/api/web/v1/checkConnection` | `CheckConnectionRequest` | `id` | 964807 : 2268746 |
| `POST` | `/vizportal/api/web/v1/checkPersonalAccessTokenCreationIsAllowed` | `CheckPersonalAccessTokenCreationRequest` | Not recovered | 819981 : 354169 |
| `POST` | `/vizportal/api/web/v1/checkUserNames` | `CheckUserNamesRequest` | `identityPoolName`, `usernames` | 911768 : 8101636 |
| `POST` | `/vizportal/api/web/v1/clearSavedPasswords` | `ClearSavedPasswordsRequest` | Not recovered | 300198 : 2035424 |
| `POST` | `/vizportal/api/web/v1/completeRemoteRefreshAgentWorkflow` | `CompleteRemoteRefreshAgentWorkflowRequest` | `workflowId` | 487035 : 2477922 |
| `POST` | `/vizportal/api/web/v1/configureSiteForCEPP` | `ActivityLogConnectionSetupRequest` | Not recovered | 686229 : 4264703 |
| `POST` | `/vizportal/api/web/v1/createActiveDirectoryIdentityforServerUser` | `CreateActiveDirectoryIdentityForServerUserRequest` | Not recovered | 714882 : 278371 |
| `POST` | `/vizportal/api/web/v1/createActiveDirectoryIdentityforUser` | `CreateActiveDirectoryIdentityForSiteUserRequest` | Not recovered | 714882 : 278042 |
| `POST` | `/vizportal/api/web/v1/createAdminProfile` | `CreateAdminProfileRequest` | Not recovered | 530210 : 163271 |
| `POST` | `/vizportal/api/web/v1/createApiToken` | `CreateApiTokenRequest` | `apiToken` | 203402 : 4158670 |
| `POST` | `/vizportal/api/web/v1/createBaasCluster` | `CreateBaasClusterRequest` | Not recovered | 855677 : 4676009 |
| `POST` | `/vizportal/api/web/v1/createBaasEdgePool` | `CreateBaasEdgePoolRequest` | Not recovered | 85523 : 4676347 |
| `POST` | `/vizportal/api/web/v1/createEdgePool` | `CreateEdgePoolRequest` | Not recovered | 286928 : 4451240 |
| `POST` | `/vizportal/api/web/v1/createExtractTasks` | `CreateExtractTasksRequest` | `scheduleId`, `targetIds`, `targetType`, `type` | 191638 : 2564887 |
| `POST` | `/vizportal/api/web/v1/createExtractTasksSelfServiceSchedules` | `CreateExtractTasksSelfServiceSchedulesRequest` | `schedule`, `scheduleName`, `targetIds`, `targetType`, `type` | 706366 : 4020598 |
| `POST` | `/vizportal/api/web/v1/createExtractTasksSelfServiceSchedulesWithExtraArgs` | `CreateSelfServiceScheduleExtractTasksWithExtraArgsRequest` | `level`, `schedule`, `scheduleName`, `startingItems`, `targetIds`, `targetType`, `type` | 216510 : 4021077 |
| `POST` | `/vizportal/api/web/v1/createExtractTasksWithExtraArgs` | `CreateExtractTasksWithExtraArgsRequest` | `level`, `scheduleId`, `startingItems`, `targetIds`, `targetType`, `type` | 656280 : 2565256 |
| `POST` | `/vizportal/api/web/v1/createGroup` | `CreateGroupRequest` | Not recovered | 740512 : 7828012 |
| `POST` | `/vizportal/api/web/v1/createIpAllowList` | `CreateIpAllowListRequest` | `allowedIPs` | 737568 : 5541139 |
| `POST` | `/vizportal/api/web/v1/createLinkedTask` | `CreateLinkedTaskRequest` | `linkedTaskItems`, `scheduleId` | 999671 : 3231698 |
| `POST` | `/vizportal/api/web/v1/createLinkedTaskSelfServiceSchedules` | `CreateLinkedTaskSelfServiceSchedulesRequest` | `linkedTaskItems`, `schedule` | 274361 : 3232069 |
| `POST` | `/vizportal/api/web/v1/createLocalIdentityForServerUser` | `CreateLocalIdentityForServerUserRequest` | Not recovered | 432565 : 279159 |
| `POST` | `/vizportal/api/web/v1/createLocalIdentityForUser` | `CreateLocalIdentityForSiteUserRequest` | Not recovered | 432565 : 278880 |
| `POST` | `/vizportal/api/web/v1/createLocalServerUser` | `CreateLocalServerUserRequest` | `displayName`, `email`, `encryptedPassword`, `identifier`, `identityPoolName`, `keyId`, `username` | 316061 : 8101969 |
| `POST` | `/vizportal/api/web/v1/createLocalServerUserWithoutPassword` | `CreateLocalServerUserWithoutPasswordRequest` | `displayName`, `email`, `identifier`, `identityPoolName`, `username` | 980355 : 8102360 |
| `POST` | `/vizportal/api/web/v1/createLocalUser` | `CreateLocalUserRequest` | `admin`, `displayName`, `email`, `encryptedPassword`, `identifier`, `identityPoolName`, `keyId`, `siteRole`, `username` | 950837 : 8102769 |
| `POST` | `/vizportal/api/web/v1/createLocalUserWithSiteSamlAuth` | `CreateLocalUserWithSiteSamlAuthRequest` | `admin`, `authSetting`, `displayName`, `email`, `identifier`, `identityPoolName`, `siteRole`, `username` | 608393 : 8103126 |
| `POST` | `/vizportal/api/web/v1/createOrUpdateSiteOIDCConfiguration` | `CreateOrUpdateSiteOIDCConfigurationRequest` | `siteOIDCConfiguration` | 797970 : 5768189 |
| `POST` | `/vizportal/api/web/v1/createOrUpdateSiteScimConfiguration` | `CreateOrUpdateSiteScimConfigurationRequest` | `siteScimConfiguration` | 1080 : 5768632 |
| `POST` | `/vizportal/api/web/v1/createPersonalAccessToken` | `CreatePersonalAccessTokenRequest` | `clientId` | 280650 : 343258 |
| `POST` | `/vizportal/api/web/v1/createProject` | `CreateProjectRequest` | `description`, `name`, `parentProjectId` | 466851 : 3540965 |
| `POST` | `/vizportal/api/web/v1/createRemoteRefreshSchedule` | `CreateRemoteRefreshScheduleRequest` | `definition`, `refreshType`, `schedule`, `targetId` | 936936 : 2478347 |
| `POST` | `/vizportal/api/web/v1/createRoutingRule` | `CreateRoutingFilterRequest` | Not recovered | 944803 : 4451569 |
| `POST` | `/vizportal/api/web/v1/createRunFlowTask` | `CreateRunFlowTaskRequest` | Not recovered | 472614 : 2890453 |
| `POST` | `/vizportal/api/web/v1/createRunFlowTaskSelfServiceSchedules` | `CreateRunFlowTaskSelfServiceSchedulesRequest` | Not recovered | 18421 : 2890829 |
| `POST` | `/vizportal/api/web/v1/createSchedule` | `CreateScheduleRequest` | `enabledForLinkedTasks`, `name`, `parallel`, `priority`, `scheduleDetails`, `scheduleType`, `scheduledAction` | 20650 : 4042716 |
| `POST` | `/vizportal/api/web/v1/createSite` | `CreateSiteRequest` | Not recovered | 373895 : 6000729 |
| `POST` | `/vizportal/api/web/v1/createSubscriptions` | `CreateSubscriptionsRequest` | `groupIds`, `scheduleId`, `subject`, `subscriptionFlowDetails`, `subscriptionMessage`, `targetId`, `targetType`, `userIds` | 539335 : 7399526 |
| `POST` | `/vizportal/api/web/v1/createVirtualConnectionDraftFromVersion` | `CreateDraftFromPublishedConnectionVersionRequest` | `id`, `version` | 791496 : 3746767 |
| `POST` | `/vizportal/api/web/v1/deactivateSiteEncryptionDataKey` | `DeactivateSiteEncryptionDataKeyRequest` | `dataKeyId` | 392259 : 5432727 |
| `POST` | `/vizportal/api/web/v1/deactivateSiteEncryptionKey` | `DeactivateSiteEncryptionKeyRequest` | `externalKeyId` | 455737 : 5507592 |
| `POST` | `/vizportal/api/web/v1/deleteAdminProfiles` | `DeleteAdminProfilesRequest` | `profileLuids` | 567822 : 163616 |
| `POST` | `/vizportal/api/web/v1/deleteAllVersionContentOnSite` | `DeleteAllVersionContentOnSiteRequest` | Not recovered | 812202 : 4301317 |
| `POST` | `/vizportal/api/web/v1/deleteApiToken` | `DeleteApiTokenRequest` | `apiToken` | 392277 : 4159013 |
| `POST` | `/vizportal/api/web/v1/deleteBaasCluster` | `DeleteBaasClusterRequest` | Not recovered | 19844 : 4676687 |
| `POST` | `/vizportal/api/web/v1/deleteBaasEdgePool` | `DeleteBaasEdgePoolRequest` | Not recovered | 461843 : 4677026 |
| `POST` | `/vizportal/api/web/v1/deleteBroadcastView` | `DeleteBroadcastRequest` | `viewLuid` | 219029 : 552001 |
| `POST` | `/vizportal/api/web/v1/deleteClusterNode` | `DeleteClusterNodeRequest` | Not recovered | 636662 : 4677367 |
| `POST` | `/vizportal/api/web/v1/deleteContentMigrationByMigrationLuid` | `DeleteContentMigrationPublicKeyRequest` | Not recovered | 932820 : 4826414 |
| `POST` | `/vizportal/api/web/v1/deleteCredential` | `DeleteCredentialRequest` | `luid`, `targetClass` | 978305 : 2035767 |
| `POST` | `/vizportal/api/web/v1/deleteCustomizedViews` | `DeleteCustomizedViewsRequest` | `ids` | 711563 : 8334522 |
| `POST` | `/vizportal/api/web/v1/deleteDataAlerts` | `DeleteDataAlertsRequest` | `ids` | 45059 : 2352691 |
| `POST` | `/vizportal/api/web/v1/deleteDatabases` | `DeleteDatabasesRequest` | `ids` | 901321 : 695150 |
| `POST` | `/vizportal/api/web/v1/deleteDataRoles` | `DeleteDataRolesRequest` | `ids` | 321177 : 2140271 |
| `POST` | `/vizportal/api/web/v1/deleteDatasources` | `DeleteDatasourcesRequest` | `ids` | 177290 : 2157871 |
| `POST` | `/vizportal/api/web/v1/deleteDatasourceVersions` | `DeleteDataSourceVersionsRequest` | `ids` | 198457 : 2157500 |
| `POST` | `/vizportal/api/web/v1/deleteEdgePools` | `DeleteEdgePoolsRequest` | Not recovered | 235028 : 4451908 |
| `POST` | `/vizportal/api/web/v1/deleteExtractTasks` | `DeleteExtractTasksRequest` | `ids` | 607346 : 2565651 |
| `POST` | `/vizportal/api/web/v1/deleteFlowDrafts` | `DeleteFlowDraftsRequest` | `ids` | 290947 : 2891244 |
| `POST` | `/vizportal/api/web/v1/deleteFlows` | `DeleteFlowsRequest` | `ids` | 200370 : 2891920 |
| `POST` | `/vizportal/api/web/v1/deleteFlowVersions` | `DeleteFlowVersionsRequest` | `ids` | 822436 : 2891585 |
| `POST` | `/vizportal/api/web/v1/deleteGroups` | `DeleteGroupsRequest` | `ids` | 17407 : 7828314 |
| `POST` | `/vizportal/api/web/v1/deleteIpAllowList` | `DeleteIpAllowListRequest` | Not recovered | 626819 : 5541495 |
| `POST` | `/vizportal/api/web/v1/deleteLenses` | `DeleteLensesRequest` | `ids` | 421476 : 3167630 |
| `POST` | `/vizportal/api/web/v1/deleteLinkedTasks` | `DeleteLinkedTasksRequest` | `ids` | 367316 : 3232482 |
| `POST` | `/vizportal/api/web/v1/deleteMySavedPasswordsAndCredentials` | `DeleteMySavedPasswordsAndCredentialsRequest` | Not recovered | 147028 : 2036157 |
| `POST` | `/vizportal/api/web/v1/deleteNotificationForUser` | `DeleteUserNotificationRequest` | `id` | 89971 : 8178702 |
| `POST` | `/vizportal/api/web/v1/deleteOAuthClients` | `DeleteOAuthClientsRequest` | `ids` | 448156 : 2031787 |
| `POST` | `/vizportal/api/web/v1/deleteOAuthCredentials` | `DeleteOAuthCredentialsRequest` | `ids` | 389391 : 2032144 |
| `POST` | `/vizportal/api/web/v1/deleteOrphanedManagedKeychainsForSite` | `DeleteOrphanedManagedKeychainRequest` | Not recovered | 706651 : 2038270 |
| `POST` | `/vizportal/api/web/v1/deleteProjects` | `DeleteProjectsRequest` | `ids` | 938146 : 3541280 |
| `POST` | `/vizportal/api/web/v1/deletePublishedConnectionDraft` | `DeletePublishedConnectionDraftRequest` | `luid` | 954267 : 3747224 |
| `POST` | `/vizportal/api/web/v1/deletePublishedConnections` | `DeletePublishedConnectionsRequest` | `ids` | 302869 : 3748070 |
| `POST` | `/vizportal/api/web/v1/deletePublishedConnectionVersions` | `DeletePublishedConnectionVersionsRequest` | `ids` | 824769 : 3747645 |
| `POST` | `/vizportal/api/web/v1/deleteRemoteRefreshSchedules` | `DeleteRemoteRefreshSchedulesRequest` | `schedules`, `targetId` | 690157 : 2478746 |
| `POST` | `/vizportal/api/web/v1/deleteRoutingRule` | `DeleteRoutingFilterRequest` | Not recovered | 252142 : 4452241 |
| `POST` | `/vizportal/api/web/v1/deleteRunFlowTasks` | `DeleteRunFlowTasksRequest` | `ids` | 872720 : 2892241 |
| `POST` | `/vizportal/api/web/v1/deleteSchedules` | `DeleteSchedulesRequest` | `ids` | 171888 : 4043037 |
| `POST` | `/vizportal/api/web/v1/deleteServerUsers` | `DeleteServerUsersRequest` | `ids` | 958160 : 8103519 |
| `POST` | `/vizportal/api/web/v1/deleteSiteEncryptionKey` | `DeleteSiteEncryptionKeyRequest` | Not recovered | 951496 : 3119544 |
| `POST` | `/vizportal/api/web/v1/deleteSiteFromCEPP` | `ActivityLogDeleteSiteRequest` | Not recovered | 879710 : 4265077 |
| `POST` | `/vizportal/api/web/v1/deleteSiteOIDCConfiguration` | `DeleteOIDCConfigurationRequest` | `idpConfigurationId` | 390610 : 5770344 |
| `POST` | `/vizportal/api/web/v1/deleteSites` | `DeleteSitesRequest` | `ids` | 787520 : 6001026 |
| `POST` | `/vizportal/api/web/v1/deleteSiteSAMLConfiguration` | `DeleteSAMLConfigurationRequest` | `idpConfigurationId` | 307618 : 5770721 |
| `POST` | `/vizportal/api/web/v1/deleteSmbVolumeForPool` | `DeleteSmbVolumeRequest` | Not recovered | 704526 : 4677700 |
| `POST` | `/vizportal/api/web/v1/deleteSubscriptions` | `DeleteSubscriptionsRequest` | `ids` | 822078 : 7399875 |
| `POST` | `/vizportal/api/web/v1/deleteTables` | `DeleteTablesRequest` | `ids` | 970842 : 695469 |
| `POST` | `/vizportal/api/web/v1/deleteUserConnectedDevices` | `DeleteUserConnectedDevicesRequest` | Not recovered | 663201 : 8103874 |
| `POST` | `/vizportal/api/web/v1/deleteUserRemoteAgents` | `DeleteUserRemoteAgentsRequest` | Not recovered | 990022 : 8104257 |
| `POST` | `/vizportal/api/web/v1/deleteUsers` | `DeleteUsersRequest` | `ids` | 931192 : 8104602 |
| `POST` | `/vizportal/api/web/v1/deleteWorkbooks` | `DeleteWorkbooksRequest` | `ids` | 62419 : 8392124 |
| `POST` | `/vizportal/api/web/v1/deleteWorkbookVersions` | `DeleteWorkbookVersionsRequest` | `ids` | 78311 : 8391766 |
| `POST` | `/vizportal/api/web/v1/disableDatabaseControlledPermissions` | `DisableDatabaseControlledPermissionsRequest` | `ids` | 163371 : 697834 |
| `POST` | `/vizportal/api/web/v1/doesActorHaveInflightRevisionForVConn` | `DoesActorHaveInflightRevisionForVconnRequest` | `id` | 523016 : 3748489 |
| `POST` | `/vizportal/api/web/v1/editRoutingRule` | `EditRoutingFilterRequest` | Not recovered | 265143 : 4452584 |
| `POST` | `/vizportal/api/web/v1/enableDatabaseControlledPermissions` | `EnableDatabaseControlledPermissionsRequest` | `ids` | 163371 : 697521 |
| `POST` | `/vizportal/api/web/v1/expandUserQuota` | `ExpandUserQuotaRequest` | `userOrderIncrease` | 752509 : 8104917 |
| `POST` | `/vizportal/api/web/v1/exploreContent` | `ExploreContentRequest` | Not recovered | 691297 : 7060597 |
| `POST` | `/vizportal/api/web/v1/exploreFavoriteContentForUser` | `ExploreFavoriteContentForUserRequest` | Not recovered | 476897 : 2597321 |
| `POST` | `/vizportal/api/web/v1/fetchAllClusters` | `FetchAllClusterstRequest` | Not recovered | 807778 : 4678036 |
| `POST` | `/vizportal/api/web/v1/forcePasswordUpdate` | `ForcePasswordUpdateRequest` | `systemUserIds` | 276045 : 343631 |
| `POST` | `/vizportal/api/web/v1/forcePasswordUpdateOnSiteUsers` | `ForcePasswordUpdateOnSiteUsersRequest` | `siteUserIds` | 77572 : 8105291 |
| `POST` | `/vizportal/api/web/v1/generateDestinationCredentialMigrationEncryptionKeys` | `GenerateDestinationCredentialMigrationEncryptionKeysRequest` | Not recovered | 932820 : 4826111 |
| `POST` | `/vizportal/api/web/v1/generatePasswordResetToken` | `GeneratePasswordResetTokenRequest` | Not recovered | 223866 : 343994 |
| `POST` | `/vizportal/api/web/v1/generatePublicKey` | `GeneratePublicKeyRequest` | Not recovered | 786632 : 344386 |
| `POST` | `/vizportal/api/web/v1/getActionableObjects` | `GetActionableObjectsRequest` | `authorizables` | 584130 : 3440768 |
| `POST` | `/vizportal/api/web/v1/getActionInfo` | `GetActionInfoRequest` | `actionId` | 975160 : 3449286 |
| `POST` | `/vizportal/api/web/v1/getAdminInsightsConfiguration` | `AdminInsightsGetConfigurationRequest` | Not recovered | 763936 : 4266242 |
| `POST` | `/vizportal/api/web/v1/getAdminInsightsProjectId` | `AdminInsightsGetProjectIdRequest` | Not recovered | 798388 : 4266643 |
| `POST` | `/vizportal/api/web/v1/getAdminProfileDetails` | `GetAdminProfileDetailsRequest` | `luid` | 579232 : 163971 |
| `POST` | `/vizportal/api/web/v1/getAdminProfileForUser` | `GetAdminProfileForUserRequest` | `userLuid` | 705533 : 8105690 |
| `POST` | `/vizportal/api/web/v1/getAdminProfilesForSite` | `GetAdminProfilesForSiteRequest` | `siteId` | 762536 : 8106059 |
| `POST` | `/vizportal/api/web/v1/getAdminProfileTemplate` | `GetAdminProfileTemplateRequest` | Not recovered | 68507 : 164339 |
| `POST` | `/vizportal/api/web/v1/getAlert` | `GetAlertRequest` | `targetId`, `targetType` | 436717 : 2353102 |
| `POST` | `/vizportal/api/web/v1/getAllOIDCConfigurations` | `GetAllOIDCConfigurationsRequest` | Not recovered | 767974 : 5772229 |
| `POST` | `/vizportal/api/web/v1/getAllowedClasses` | `GetAllowedClassesRequest` | Not recovered | 425341 : 694438 |
| `POST` | `/vizportal/api/web/v1/getAllowedResourceActionsForActor` | `GetAllowedResourceActionsForActorRequest` | Not recovered | 932743 : 3859198 |
| `POST` | `/vizportal/api/web/v1/getAllSAMLConfigurations` | `GetAllSAMLConfigurationsRequest` | Not recovered | 168219 : 5772608 |
| `POST` | `/vizportal/api/web/v1/getAllWorkbookTemplates` | `GetAllWorkbookStartersRequest` | Not recovered | 959873 : 8398408 |
| `POST` | `/vizportal/api/web/v1/getApiTokens` | `GetApiTokenRequest` | Not recovered | 634452 : 4159361 |
| `POST` | `/vizportal/api/web/v1/getArchivedContentForUser` | `GetArchivedContentRequest` | Not recovered | 765537 : 3828843 |
| `POST` | `/vizportal/api/web/v1/getArchivedFieldValues` | `GetArchivedFieldValuesRequest` | Not recovered | 309412 : 3829201 |
| `POST` | `/vizportal/api/web/v1/getBaasClusterDetails` | `GetBaasClusterDetailsRequest` | `clusterIds` | 110313 : 4678380 |
| `POST` | `/vizportal/api/web/v1/getBaasEdgePoolsAndClusters` | `GetBaasEdgePoolsRequest` | Not recovered | 618423 : 4678731 |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobExtendedInfo` | `GetBackgroundJobExtendedInfoRequest` | `backgroundJobId` | 60754 : 412894 |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobs` | `GetBackgroundJobsRequest` | Not recovered | 36753 : 413665 |
| `POST` | `/vizportal/api/web/v1/getBackgroundJobStatistics` | `GetBackgroundJobStatisticsRequest` | `filter` | 150180 : 413293 |
| `POST` | `/vizportal/api/web/v1/getBroadcastView` | `GetDetailOfABroadcastRequest` | `viewLuid` | 82094 : 552679 |
| `POST` | `/vizportal/api/web/v1/getCommonUserOAuthCredential` | `GetCommonUserOAuthCredentialRequest` | `ids` | 459898 : 2032529 |
| `POST` | `/vizportal/api/web/v1/getContainerForContent` | `GetContainerForContentRequest` | Not recovered | 806824 : 695796 |
| `POST` | `/vizportal/api/web/v1/getContentForUser` | `GetContentForUserRequest` | Not recovered | 215897 : 7936839 |
| `POST` | `/vizportal/api/web/v1/getContentLineageRelationships` | `GetContentLineageRelationshipsRequest` | `contentType`, `id`, `lineageRelationshipType` | 123697 : 3232845 |
| `POST` | `/vizportal/api/web/v1/getCustomizedViewActions` | `GetCustomizedViewActionsRequest` | `id` | 913866 : 8334895 |
| `POST` | `/vizportal/api/web/v1/getCustomizedViews` | `GetCustomizedViewsRequest` | Not recovered | 771270 : 8335267 |
| `POST` | `/vizportal/api/web/v1/getDataAlerts` | `GetDataAlertsRequest` | Not recovered | 240244 : 2353387 |
| `POST` | `/vizportal/api/web/v1/getDatabaseActions` | `GetDatabaseActionsRequest` | `id` | 789422 : 696155 |
| `POST` | `/vizportal/api/web/v1/getDatabases` | `GetDatabasesRequest` | Not recovered | 286492 : 696491 |
| `POST` | `/vizportal/api/web/v1/getDataConnectionAuthInfo` | `GetDataConnectionAuthInfoRequest` | Not recovered | 146487 : 2269091 |
| `POST` | `/vizportal/api/web/v1/getDataConnectionIdsFromDatasources` | `GetDataConnectionIdsFromDatasourcesRequest` | `datasourceIds` | 208988 : 2158250 |
| `POST` | `/vizportal/api/web/v1/getDataConnections` | `GetDataConnectionsRequest` | Not recovered | 524008 : 2269828 |
| `POST` | `/vizportal/api/web/v1/getDataConnectionTypes` | `GetDataConnectionTypesRequest` | Not recovered | 94180 : 2269469 |
| `POST` | `/vizportal/api/web/v1/getDataRole` | `WebClientDetailFetcher` | Not recovered | 706942 : 2138538 |
| `POST` | `/vizportal/api/web/v1/getDataRoleActions` | `GetDataRoleActionsRequest` | `id` | 644741 : 2140608 |
| `POST` | `/vizportal/api/web/v1/getDataRoles` | `GetDataRolesRequest` | Not recovered | 576108 : 2140944 |
| `POST` | `/vizportal/api/web/v1/getDatasource` | `WebClientDetailFetcher` | Not recovered | 846873 : 2285027 |
| `POST` | `/vizportal/api/web/v1/getDatasourceActions` | `GetDatasourceActionsRequest` | `id` | 653325 : 2158681 |
| `POST` | `/vizportal/api/web/v1/getDatasources` | `GetDatasourcesRequest` | Not recovered | 864788 : 2159029 |
| `POST` | `/vizportal/api/web/v1/getDatasourceVersions` | `GetDatasourceVersionsRequest` | Not recovered | 455460 : 3892356 |
| `POST` | `/vizportal/api/web/v1/getDefaultIdentityPoolDescription` | `GetDefaultIdentityPoolDescriptionRequest` | Not recovered | 910978 : 279599 |
| `POST` | `/vizportal/api/web/v1/getDependentDataSources` | `GetDependentDataSourcesRequest` | `dataSourceId` | 513628 : 2159366 |
| `POST` | `/vizportal/api/web/v1/getDestinationProjects` | `GetDestinationProjectsRequest` | Not recovered | 727867 : 3541621 |
| `POST` | `/vizportal/api/web/v1/getDetailedRecents` | `GetDetailedRecentsRequest` | Not recovered | 333045 : 3798946 |
| `POST` | `/vizportal/api/web/v1/getDockerRegistryInfo` | `GetDockerRegistryRequest` | Not recovered | 892522 : 4679075 |
| `POST` | `/vizportal/api/web/v1/getEdgePools` | `GetEdgePoolsRequest` | Not recovered | 205479 : 4452909 |
| `POST` | `/vizportal/api/web/v1/getEffectivePermissions` | `GetEffectivePermissionsRequest` | `authorizables`, `userIds` | 363729 : 3441129 |
| `POST` | `/vizportal/api/web/v1/getExistingMaskedContentMigrationInfo` | `GetExistingContentMigrationPublicKeysRequest` | Not recovered | 932820 : 4825833 |
| `POST` | `/vizportal/api/web/v1/getExplicitPermissions` | `GetExplicitPermissionsRequest` | `authorizables` | 635443 : 3441552 |
| `POST` | `/vizportal/api/web/v1/getExtensionsServerSettings` | `GetExtensionsServerSettingsRequest` | Not recovered | 397779 : 4770743 |
| `POST` | `/vizportal/api/web/v1/getExtensionsSiteSettings` | `GetDashExtSiteSettingsRequest` | `path` | 643807 : 4771130 |
| `POST` | `/vizportal/api/web/v1/getExtractDraftId` | `GetExtractDraftIdRequest` | `id` | 210174 : 2566824 |
| `POST` | `/vizportal/api/web/v1/getExtractEncryptionStats` | `GetExtractEncryptionStatsRequest` | `id` | 997709 : 2569777 |
| `POST` | `/vizportal/api/web/v1/getExtractRefreshSchedulingForDatasource` | `GetExtractRefreshSchedulingForDatasourceRequest` | `id` | 479757 : 2159773 |
| `POST` | `/vizportal/api/web/v1/getExtractTasks` | `GetExtractTasksRequest` | Not recovered | 244326 : 2567162 |
| `POST` | `/vizportal/api/web/v1/getFeatureValue` | `GetFeatureValueRequest` | `defaultValue`, `featureName` | 46092 : 1729236 |
| `POST` | `/vizportal/api/web/v1/getFieldValues` | `GetFieldValuesRequest` | Not recovered | 60856 : 3097170 |
| `POST` | `/vizportal/api/web/v1/getFieldValuesForMixedContent` | `GetFieldValuesForMixedContentRequest` | Not recovered | 60856 : 3097386 |
| `POST` | `/vizportal/api/web/v1/getFlow` | `WebClientDetailFetcher` | Not recovered | 147902 : 2869093 |
| `POST` | `/vizportal/api/web/v1/getFlowActions` | `GetFlowActionsRequest` | `id` | 874081 : 2892582 |
| `POST` | `/vizportal/api/web/v1/getFlowDraft` | `GetFlowDraftRequest` | `id` | 60838 : 2893255 |
| `POST` | `/vizportal/api/web/v1/getFlowDraftActions` | `GetFlowDraftActionsRequest` | `id` | 813787 : 2892916 |
| `POST` | `/vizportal/api/web/v1/getFlowInputSteps` | `GetFlowInputStepsRequest` | `flowId` | 847840 : 2893572 |
| `POST` | `/vizportal/api/web/v1/getFlowOutputStepRuns` | `GetFlowOutputStepRunsRequest` | Not recovered | 273110 : 2893917 |
| `POST` | `/vizportal/api/web/v1/getFlowOutputSteps` | `GetFlowOutputStepsRequest` | `flowId` | 964347 : 2894272 |
| `POST` | `/vizportal/api/web/v1/getFlows` | `GetFlowsRequest` | Not recovered | 924284 : 2894595 |
| `POST` | `/vizportal/api/web/v1/getFlowsWithRunPermissions` | `GetFlowsWithRunPermissionsRequest` | Not recovered | 998529 : 2894914 |
| `POST` | `/vizportal/api/web/v1/getFlowVersions` | `GetFlowVersionsRequest` | Not recovered | 256308 : 3894230 |
| `POST` | `/vizportal/api/web/v1/getGeocodingTasks` | `GetGeocodingTasksRequest` | Not recovered | 976362 : 2976335 |
| `POST` | `/vizportal/api/web/v1/getGroup` | `GetGroupDetailsRequest` | Not recovered | 461696 : 7828633 |
| `POST` | `/vizportal/api/web/v1/getGroups` | `GetGroupsRequest` | Not recovered | 433621 : 7828939 |
| `POST` | `/vizportal/api/web/v1/getHasAnalyticsExtensionTable` | `GetHasAnalyticsExtensionTableRequest` | Not recovered | 157993 : 7564571 |
| `POST` | `/vizportal/api/web/v1/getHasScriptCalc` | `GetHasScriptCalcRequest` | Not recovered | 914718 : 7564954 |
| `POST` | `/vizportal/api/web/v1/getIndexingStatus` | `GetFieldConceptIndexingStatusRequest` | `field_concept_uri` | 443244 : 2141285 |
| `POST` | `/vizportal/api/web/v1/getIpAllowList` | `GetIpAllowListRequest` | Not recovered | 769410 : 5541845 |
| `POST` | `/vizportal/api/web/v1/getJobHistoryForTask` | `GetJobHistoryForTaskRequest` | Not recovered | 326675 : 7438001 |
| `POST` | `/vizportal/api/web/v1/getLandingPageSiteMetadata` | `GetSiteMetadataRequest` | Not recovered | 716095 : 6001735 |
| `POST` | `/vizportal/api/web/v1/getLanguages` | `GetLanguagesRequest` | Not recovered | 256970 : 5343857 |
| `POST` | `/vizportal/api/web/v1/getLastActiveDirectoryGroupsSyncTime` | `GetLastActiveDirectoryGroupsSyncTimeRequest` | Not recovered | 469632 : 7832441 |
| `POST` | `/vizportal/api/web/v1/getLens` | `WebClientDetailFetcher` | Not recovered | 787129 : 3166108 |
| `POST` | `/vizportal/api/web/v1/getLensActions` | `GetLensActionsRequest` | `id` | 201622 : 3167947 |
| `POST` | `/vizportal/api/web/v1/getLicensingInfo` | `GetLicensingInfoRequest` | Not recovered | 106236 : 3174172 |
| `POST` | `/vizportal/api/web/v1/getLinkedTask` | `GetLinkedTaskRequest` | `id` | 846794 : 3233277 |
| `POST` | `/vizportal/api/web/v1/getLinkedTaskActions` | `GetLinkedTaskActionsRequest` | `id` | 228442 : 2895293 |
| `POST` | `/vizportal/api/web/v1/getLinkedTaskForServer` | `GetLinkedTaskRequestForServerRequest` | `id` | 846794 : 3233489 |
| `POST` | `/vizportal/api/web/v1/getLocalAuthenticationConfiguration` | `GetLocalAuthConfigurationRequest` | Not recovered | 325757 : 353760 |
| `POST` | `/vizportal/api/web/v1/getLocales` | `GetLocalesRequest` | Not recovered | 32323 : 5344178 |
| `POST` | `/vizportal/api/web/v1/getMarkAnimationEnabledSetting` | `GetMarkAnimationSettingRequest` | Not recovered | 753056 : 8298011 |
| `POST` | `/vizportal/api/web/v1/getMobileSecuritySettingsForServer` | `GetMobileSecuritySettingsForServerRequest` | Not recovered | 27894 : 5383704 |
| `POST` | `/vizportal/api/web/v1/getMobileSecuritySettingsForSite` | `GetMobileSecuritySettingsForSiteRequest` | `siteId` | 786750 : 5384140 |
| `POST` | `/vizportal/api/web/v1/getMostRecentFlowOutputStepRun` | `GetMostRecentFlowOutputStepRunRequest` | `completedRunsOnly`, `flowId` | 137613 : 2895673 |
| `POST` | `/vizportal/api/web/v1/getNumExcessRevisions` | `GetNumExcessRevisionsRequest` | Not recovered | 566637 : 3878220 |
| `POST` | `/vizportal/api/web/v1/getNumManagedKeychainsForSite` | `GetNumManagedKeychainsRequest` | Not recovered | 69517 : 2038672 |
| `POST` | `/vizportal/api/web/v1/getOAuthClients` | `GetOAuthClientsRequest` | Not recovered | 564339 : 2032906 |
| `POST` | `/vizportal/api/web/v1/getOAuthCredentials` | `GetOAuthCredentialsRequest` | Not recovered | 310892 : 2033285 |
| `POST` | `/vizportal/api/web/v1/getOrCreateSiteOIDCConfigurationViewModel` | `GetOrCreateSiteOIDCConfigurationViewModelRequest` | Not recovered | 135395 : 5773633 |
| `POST` | `/vizportal/api/web/v1/getOrCreateSiteSAMLConfiguration` | `GetSiteSAMLConfigurationRequest` | Not recovered | 791284 : 5774866 |
| `POST` | `/vizportal/api/web/v1/getPersonalAccessTokenNames` | `GetPersonalAccessTokenClientIdsRequest` | Not recovered | 653882 : 354603 |
| `POST` | `/vizportal/api/web/v1/getPostLoginNotifications` | `GetPostLoginNotificationsRequest` | Not recovered | 598213 : 8483139 |
| `POST` | `/vizportal/api/web/v1/getPreferredRefreshOption` | `GetPreferredRefreshOptionRequest` | `id` | 524065 : 2160274 |
| `POST` | `/vizportal/api/web/v1/getPreferredRefreshOptionByUrlName` | `GetPreferredRefreshOptionByUrlNameRequest` | `urlNames` | 524065 : 2160539 |
| `POST` | `/vizportal/api/web/v1/getPrepExtensionsServerSettings` | `GetPrepExtensionsServerSettingsRequest` | Not recovered | 778181 : 4772336 |
| `POST` | `/vizportal/api/web/v1/getPrepExtensionsSiteSettings` | `GetPrepExtensionsSiteSettingsRequest` | `path` | 311407 : 4772753 |
| `POST` | `/vizportal/api/web/v1/getPrivateConnections` | `GetPrivateConnectionsRequest` | Not recovered | 151269 : 5398470 |
| `POST` | `/vizportal/api/web/v1/getProject` | `WebClientDetailFetcher` | Not recovered | 804592 : 3623195 |
| `POST` | `/vizportal/api/web/v1/getProjectActions` | `GetProjectActionsRequest` | `id` | 200739 : 3541978 |
| `POST` | `/vizportal/api/web/v1/getProjectAncestors` | `GetProjectAncestorsRequest` | `id` | 315512 : 3542716 |
| `POST` | `/vizportal/api/web/v1/getProjectAncestorsByLuid` | `GetProjectAncestorsByLuidRequest` | `luid` | 729962 : 3542336 |
| `POST` | `/vizportal/api/web/v1/getProjectExplicitPermissions` | `GetExplicitPermissionsProjectsRequest` | `authorizables` | 635443 : 3441801 |
| `POST` | `/vizportal/api/web/v1/getProjectNames` | `GetProjectNamesRequest` | Not recovered | 965938 : 3543062 |
| `POST` | `/vizportal/api/web/v1/getProjects` | `GetProjectsRequest` | Not recovered | 322791 : 3543379 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnection` | `WebClientDetailFetcher` | Not recovered | 301151 : 3734373 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnectionActions` | `GetPublishedConnectionActionsRequest` | `id` | 717957 : 3748930 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnectionColumns` | `GetPublishedConnectionColumnsRequest` | Not recovered | 307953 : 3749344 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnections` | `GetPublishedConnectionsRequest` | Not recovered | 241797 : 3749741 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnectionTable` | `WebClientDetailFetcher` | Not recovered | 34165 : 3785782 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnectionTableActions` | `GetPublishedConnectionTableActionsRequest` | `id` | 904802 : 3793565 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnectionTables` | `GetPublishedConnectionTablesRequest` | Not recovered | 273865 : 3793997 |
| `POST` | `/vizportal/api/web/v1/getPublishedConnectionVersions` | `GetPublishedConnectionVersionsRequest` | Not recovered | 450210 : 3895904 |
| `POST` | `/vizportal/api/web/v1/getRecommendations` | `GetRecommendedViewsRequest` | Not recovered | 133999 : 3823585 |
| `POST` | `/vizportal/api/web/v1/getRemainingUserQuota` | `GetRemainingUserQuotaRequest` | Not recovered | 112680 : 8106427 |
| `POST` | `/vizportal/api/web/v1/getRemoteRefreshAgents` | `GetRemoteRefreshAgentsRequest` | `withContent` | 489677 : 2479137 |
| `POST` | `/vizportal/api/web/v1/getRemoteRefreshSchedules` | `GetRemoteRefreshSchedulesRequest` | Not recovered | 142007 : 2479608 |
| `POST` | `/vizportal/api/web/v1/getResourceGovernanceServerSettings` | `GetResourceGovernanceServerSettingsRequest` | Not recovered | 760311 : 4050551 |
| `POST` | `/vizportal/api/web/v1/getResourceGovernanceSiteSettings` | `GetResourceGovernanceSiteSettingsRequest` | Not recovered | 760311 : 4049943 |
| `POST` | `/vizportal/api/web/v1/getRoutingRules` | `GetRoutingFiltersRequest` | Not recovered | 199695 : 4453390 |
| `POST` | `/vizportal/api/web/v1/getRunFlowTasks` | `GetRunFlowTasksRequest` | Not recovered | 90187 : 2896527 |
| `POST` | `/vizportal/api/web/v1/getRunFlowTasksForServer` | `GetRunFlowTasksForServerRequest` | Not recovered | 90187 : 2896742 |
| `POST` | `/vizportal/api/web/v1/getRunFlowTaskSubscriptionFlow` | `GetRunFlowTaskSubscriptionFlowRequest` | `taskId` | 379298 : 2896088 |
| `POST` | `/vizportal/api/web/v1/getScheduledNotifications` | `GetTabcldNotificationsRequest` | `location`, `scope` | 187429 : 7411998 |
| `POST` | `/vizportal/api/web/v1/getSchedules` | `GetSchedulesRequest` | Not recovered | 821370 : 4043362 |
| `POST` | `/vizportal/api/web/v1/getScimContext` | `GetScimContextRequest` | Not recovered | 325441 : 5774060 |
| `POST` | `/vizportal/api/web/v1/getServerAdminProfiles` | `GetServerAdminProfilesRequest` | Not recovered | 149655 : 164710 |
| `POST` | `/vizportal/api/web/v1/getServerInfo` | `GetServerInfoRequest` | Not recovered | 79694 : 4124306 |
| `POST` | `/vizportal/api/web/v1/getServerLicensingConsumptionInfo` | `GetServerLicensingConsumptionInfoRequest` | Not recovered | 611516 : 3174536 |
| `POST` | `/vizportal/api/web/v1/getServerSettings` | `GetServerSettingsRequest` | Not recovered | 13036 : 4297242 |
| `POST` | `/vizportal/api/web/v1/getServerSettingsUnauthenticated` | `GetServerSettingsUnauthenticatedRequest` | Not recovered | 533808 : 4297628 |
| `POST` | `/vizportal/api/web/v1/getServerUserMaxSiteRoleCounts` | `GetServerUserMaxSiteRoleCountsRequest` | Not recovered | 249448 : 8106826 |
| `POST` | `/vizportal/api/web/v1/getServerUsers` | `GetServerUsersRequest` | Not recovered | 579182 : 8107209 |
| `POST` | `/vizportal/api/web/v1/getServerUsersWithToken` | `GetServerUsersWithTokenRequest` | Not recovered | 705078 : 8107565 |
| `POST` | `/vizportal/api/web/v1/getServerWelcomeChannelInfo` | `GetServerWelcomeChannelInfoRequest` | Not recovered | 243106 : 3042541 |
| `POST` | `/vizportal/api/web/v1/getSessionInfo` | `GetSessionInfoRequest` | Not recovered | 806339 : 4159668 |
| `POST` | `/vizportal/api/web/v1/getShareActivity` | `GetShareActivityRequest` | `viewId` | 256930 : 5909110 |
| `POST` | `/vizportal/api/web/v1/getSharedWithMe` | `GetSharedWithMeRequest` | Not recovered | 601377 : 5909439 |
| `POST` | `/vizportal/api/web/v1/getShouldSuppressDataOrientationAutoOpen` | `GetShouldSuppressDataOrientationAutoOpenRequest` | Not recovered | 4494 : 8306452 |
| `POST` | `/vizportal/api/web/v1/getSiteAdminProfiles` | `GetSiteAdminProfilesRequest` | Not recovered | 503533 : 8107951 |
| `POST` | `/vizportal/api/web/v1/getSiteBridgeSettingsForSiteAdmin` | `GetSiteBridgeSettingsForSiteAdminRequest` | `id` | 65776 : 4453748 |
| `POST` | `/vizportal/api/web/v1/getSiteCEPPStatus` | `ActivityLogGetSiteStatusRequest` | Not recovered | 299369 : 4265441 |
| `POST` | `/vizportal/api/web/v1/getSiteDataConnectSettingsForSiteAdmin` | `GetSiteDataConnectSettingsForSiteAdminRequest` | `siteId` | 428177 : 4679458 |
| `POST` | `/vizportal/api/web/v1/getSiteEncryptionDataKey` | `GetSiteEncryptionDataKeyRequest` | Not recovered | 787245 : 5433134 |
| `POST` | `/vizportal/api/web/v1/getSiteEncryptionKey` | `GetSiteEncryptionKeyRequest` | Not recovered | 506113 : 3120354 |
| `POST` | `/vizportal/api/web/v1/getSiteEncryptionKeyHistory` | `GetSiteEncryptionKeyHistoryRequest` | Not recovered | 415161 : 3119924 |
| `POST` | `/vizportal/api/web/v1/getSiteEncryptionSingleKeyHistory` | `GetSiteEncryptionSingleKeyHistoryRequest` | `keyId` | 924718 : 5508356 |
| `POST` | `/vizportal/api/web/v1/getSiteExternalEncryptionKeyPolicy` | `GetSiteEncryptionKeyPolicyRequest` | `externalKeyId` | 278945 : 5508775 |
| `POST` | `/vizportal/api/web/v1/getSiteLevelAuthValues` | `GetSiteSAMLSiteLevelAuthValuesRequest` | Not recovered | 909573 : 5775691 |
| `POST` | `/vizportal/api/web/v1/getSiteLicensingConsumptionInfo` | `GetSiteLicensingConsumptionInfoRequest` | Not recovered | 469190 : 3174965 |
| `POST` | `/vizportal/api/web/v1/getSiteNames` | `GetSiteNamesRequest` | Not recovered | 406096 : 6002451 |
| `POST` | `/vizportal/api/web/v1/getSiteNamesAcrossAllPods` | `GetSiteNamesAcrossAllPodsRequest` | `page` | 494172 : 6002092 |
| `POST` | `/vizportal/api/web/v1/getSiteRemoteAgentsConnectionStatus` | `GetSiteRemoteAgentsConnectionStatusRequest` | Not recovered | 507384 : 4454185 |
| `POST` | `/vizportal/api/web/v1/getSites` | `GetSitesRequest` | `page` | 859511 : 6003171 |
| `POST` | `/vizportal/api/web/v1/getSiteSAMLAuthSettingForEmbeddedViews` | `GetSiteSAMLAuthSettingForEmbeddedViewsRequest` | Not recovered | 543035 : 5774429 |
| `POST` | `/vizportal/api/web/v1/getSiteSAMLConfiguration` | `GetSiteSAMLConfigurationViewModelRequest` | Not recovered | 738822 : 5775274 |
| `POST` | `/vizportal/api/web/v1/getSiteSamlLoginInfo` | `GetSiteSamlLoginInfoRequest` | Not recovered | 709073 : 350676 |
| `POST` | `/vizportal/api/web/v1/getSitesAndTenantsAcrossAllPods` | `GetSitesAndTenantsAcrossAllPodsRequest` | Not recovered | 894773 : 6002795 |
| `POST` | `/vizportal/api/web/v1/getSiteScimConfiguration` | `GetSiteScimConfigurationRequest` | Not recovered | 103328 : 5776088 |
| `POST` | `/vizportal/api/web/v1/getSiteSettingsForServerAdmin` | `GetSiteSettingsForServerAdminRequest` | `id` | 754239 : 4301726 |
| `POST` | `/vizportal/api/web/v1/getSiteSettingsForSiteAdmin` | `GetSiteSettingsForSiteAdminRequest` | `id` | 272469 : 4302131 |
| `POST` | `/vizportal/api/web/v1/getSiteUsers` | `GetSiteUsersRequest` | Not recovered | 658213 : 8108290 |
| `POST` | `/vizportal/api/web/v1/getSiteUsersWithToken` | `GetSiteUsersWithTokenRequest` | Not recovered | 404528 : 8108634 |
| `POST` | `/vizportal/api/web/v1/getSmbVolumeDetails` | `GetSmbVolumeDetailsRequest` | Not recovered | 607683 : 4679883 |
| `POST` | `/vizportal/api/web/v1/getSubscriptions` | `GetSubscriptionsRequest` | Not recovered | 672744 : 7400224 |
| `POST` | `/vizportal/api/web/v1/getSuspendedDataAlertNotificationSetting` | `GetSuspendedDataAlertSettingRequest` | Not recovered | 470485 : 2353730 |
| `POST` | `/vizportal/api/web/v1/getSuspendedSubscriptionNotificationSetting` | `GetSuspendedSubscriptionSettingRequest` | Not recovered | 548034 : 7400585 |
| `POST` | `/vizportal/api/web/v1/getTableActions` | `GetTableActionsRequest` | `id` | 197750 : 696804 |
| `POST` | `/vizportal/api/web/v1/getTables` | `GetTablesRequest` | Not recovered | 717229 : 697122 |
| `POST` | `/vizportal/api/web/v1/getTags` | `GetTagsRequest` | Not recovered | 245806 : 7425702 |
| `POST` | `/vizportal/api/web/v1/getTaskDetails` | `GetTaskDetailsRequest` | `taskLuid` | 915478 : 7474728 |
| `POST` | `/vizportal/api/web/v1/getToastAutoDismissSetting` | `GetToastAutoDismissSettingRequest` | Not recovered | 962479 : 8298397 |
| `POST` | `/vizportal/api/web/v1/getTotalRefreshTokenCount` | `GetTotalRefreshTokenCountRequest` | Not recovered | 437186 : 345166 |
| `POST` | `/vizportal/api/web/v1/getTrials` | `GetTrialsRequest` | Not recovered | 205159 : 6005363 |
| `POST` | `/vizportal/api/web/v1/getUserAlertCount` | `GetUserAlertCountRequest` | Not recovered | 372665 : 2354142 |
| `POST` | `/vizportal/api/web/v1/getUserAlertList` | `GetUserAlertListRequest` | Not recovered | 310978 : 2354496 |
| `POST` | `/vizportal/api/web/v1/getUserConnectedDevices` | `GetUserConnectedDevicesRequest` | Not recovered | 431449 : 8108999 |
| `POST` | `/vizportal/api/web/v1/getUserIdentityConflicts` | `GetUserIdentityConflictsRequest` | Not recovered | 792363 : 345977 |
| `POST` | `/vizportal/api/web/v1/getUserIdentityConflictTotals` | `GetUserIdentityConflictTotalsRequest` | Not recovered | 708900 : 345578 |
| `POST` | `/vizportal/api/web/v1/getUserIdentityMigrationBackgroundJob` | `GetUserIdentityMigrationBackgroundJobRequest` | Not recovered | 723263 : 346401 |
| `POST` | `/vizportal/api/web/v1/getUserIdentityMigrationProgress` | `GetUserIdentityMigrationProgressRequest` | Not recovered | 595977 : 346867 |
| `POST` | `/vizportal/api/web/v1/getUserNames` | `GetUserNamesRequest` | Not recovered | 682119 : 8109350 |
| `POST` | `/vizportal/api/web/v1/getUserNotifications` | `GetUserNotificationsRequest` | Not recovered | 111255 : 8179752 |
| `POST` | `/vizportal/api/web/v1/getUserRefreshTokenCount` | `GetUserRefreshTokenCountRequest` | Not recovered | 663910 : 8109681 |
| `POST` | `/vizportal/api/web/v1/getUsers` | `GetUsersRequest` | Not recovered | 413970 : 8110028 |
| `POST` | `/vizportal/api/web/v1/getUserSelectableTimeZones` | `GetUserSelectableTimeZonesRequest` | Not recovered | 358677 : 8298807 |
| `POST` | `/vizportal/api/web/v1/getUserSettings` | `GetUserSettingsRequest` | Not recovered | 822567 : 8299176 |
| `POST` | `/vizportal/api/web/v1/getUsersForDataAlert` | `GetUsersForDataAlertRequest` | Not recovered | 457870 : 2354835 |
| `POST` | `/vizportal/api/web/v1/getUsersGroupMembership` | `GetUsersGroupMembershipRequest` | `userIds` | 378233 : 7829256 |
| `POST` | `/vizportal/api/web/v1/getUsersSiteRoles` | `GetUsersSiteRolesRequest` | `ids` | 901701 : 8110329 |
| `POST` | `/vizportal/api/web/v1/getValidOAuthCredentials` | `GetValidOAuthCredentialsRequest` | Not recovered | 310892 : 2033516 |
| `POST` | `/vizportal/api/web/v1/getView` | `WebClientDetailFetcher` | Not recovered | 560609 : 8348749 |
| `POST` | `/vizportal/api/web/v1/getViewActions` | `GetViewActionsRequest` | `id` | 397056 : 8335993 |
| `POST` | `/vizportal/api/web/v1/getViewByPath` | `GetViewByPathRequest` | `path` | 294838 : 8336315 |
| `POST` | `/vizportal/api/web/v1/getViewerControlledTheme` | `GetViewerControlledThemeRequest` | Not recovered | 668098 : 8299519 |
| `POST` | `/vizportal/api/web/v1/getViewerControlledVizTheme` | `GetViewerControlledVizThemeRequest` | Not recovered | 40233 : 8299903 |
| `POST` | `/vizportal/api/web/v1/getViews` | `GetViewsRequest` | `filter`, `order` | 848231 : 8336625 |
| `POST` | `/vizportal/api/web/v1/getWorkbook` | `WebClientDetailFetcher` | Not recovered | 355822 : 8447663 |
| `POST` | `/vizportal/api/web/v1/getWorkbookActions` | `GetWorkbookActionsRequest` | `id` | 654527 : 8392461 |
| `POST` | `/vizportal/api/web/v1/getWorkbookDataFreshnessPolicy` | `WebClientDetailFetcher` | Not recovered | 355822 : 8447766 |
| `POST` | `/vizportal/api/web/v1/getWorkbooks` | `GetWorkbooksRequest` | `filter`, `page` | 227177 : 8392797 |
| `POST` | `/vizportal/api/web/v1/getWorkbookVersions` | `GetWorkbookVersionsRequest` | Not recovered | 695596 : 3897877 |
| `POST` | `/vizportal/api/web/v1/hasSiteLicensingConsumptionInfo` | `HasSiteLicensingConsumptionInfoRequest` | Not recovered | 826434 : 3175386 |
| `POST` | `/vizportal/api/web/v1/hasUnseenNotifications` | `CheckHasUnseenUserNotificationsRequest` | Not recovered | 338601 : 8178308 |
| `POST` | `/vizportal/api/web/v1/hideRecommendation` | `HideRecommendationRequest` | `objectId`, `objectType` | 65275 : 3823930 |
| `POST` | `/vizportal/api/web/v1/hideViews` | `HideViewsRequest` | `ids` | 628614 : 8336910 |
| `POST` | `/vizportal/api/web/v1/importExternalUsers` | `ImportExternalSiteUsersRequest` | `authSetting`, `idpConfigurationId`, `idpConfigurationName`, `siteRole`, `userNames` | 108119 : 8110678 |
| `POST` | `/vizportal/api/web/v1/importServerUsersFromActiveDirectory` | `ImportServerUsersFromActiveDirectoryRequest` | `identityPoolName`, `usernames` | 662846 : 8111426 |
| `POST` | `/vizportal/api/web/v1/importUsersFromActiveDirectory` | `ImportSiteUsersFromActiveDirectoryRequest` | `admin`, `identityPoolName`, `siteRole`, `usernames` | 662846 : 8111127 |
| `POST` | `/vizportal/api/web/v1/initializeServerWithActiveDirectoryUser` | `InitializeServerWithActiveDirectoryUserRequest` | `encryptedPassword`, `keyId`, `username` | 677517 : 4160038 |
| `POST` | `/vizportal/api/web/v1/initializeServerWithExternalUser` | `InitializeServerWithExternalUserRequest` | `encryptedPassword`, `keyId`, `username` | 669911 : 4160493 |
| `POST` | `/vizportal/api/web/v1/initializeServerWithLocalUser` | `InitializeServerWithLocalUserRequest` | `displayName`, `encryptedPassword`, `keyId`, `username` | 227001 : 4160914 |
| `POST` | `/vizportal/api/web/v1/isMfaEnforcedOnThisSite` | `IsMfaEnforcedOnThisSiteRequest` | Not recovered | 693535 : 5776467 |
| `POST` | `/vizportal/api/web/v1/isWorkbookServerRefreshable` | `IIsWorkbookServerRefreshableRequest` | `id` | 755117 : 8393136 |
| `POST` | `/vizportal/api/web/v1/listBroadcastViews` | `GetBroadcastViewsRequest` | Not recovered | 988031 : 552334 |
| `POST` | `/vizportal/api/web/v1/listCredentialModels` | `ListCredentialModelsRequest` | `targetClass` | 599543 : 2037206 |
| `POST` | `/vizportal/api/web/v1/login` | `LoginRequest` | Not recovered | 116480 : 347240 |
| `POST` | `/vizportal/api/web/v1/logout` | `LogoutRequest` | Not recovered | 776037 : 347506 |
| `POST` | `/vizportal/api/web/v1/markRecentlyViewed` | `MarkRecentlyViewedRequest` | `objectId`, `objectType` | 224228 : 3799461 |
| `POST` | `/vizportal/api/web/v1/markViewed` | `MarkViewedRequest` | `objectId`, `objectType` | 714229 : 7061004 |
| `POST` | `/vizportal/api/web/v1/moveContentToContainer` | `MoveContentToContainerRequest` | `containerId`, `containerType`, `contentItems` | 581090 : 3543841 |
| `POST` | `/vizportal/api/web/v1/moveDataRolesToProject` | `MoveDataRolesToProjectRequest` | `ids`, `projectId` | 730875 : 2141668 |
| `POST` | `/vizportal/api/web/v1/moveDatasourcesToProject` | `MoveDatasourcesToProjectRequest` | `ids`, `projectId` | 305845 : 2160950 |
| `POST` | `/vizportal/api/web/v1/moveLensesToProject` | `MoveLensesToProjectRequest` | `ids`, `projectId` | 593739 : 3168281 |
| `POST` | `/vizportal/api/web/v1/moveProjectsToProject` | `MoveProjectsToProjectRequest` | `ids`, `projectId` | 260089 : 3544198 |
| `POST` | `/vizportal/api/web/v1/moveWorkbooksToProject` | `MoveWorkbooksToProjectRequest` | `ids`, `projectId` | 92549 : 8393525 |
| `POST` | `/vizportal/api/web/v1/optInToExtractFailureNotificationsForContent` | `ExtractFailureNotificationOptInRequest` | `contentType`, `id` | 883857 : 2566082 |
| `POST` | `/vizportal/api/web/v1/optOutOfExtractFailureNotificationsForContent` | `ExtractFailureNotificationOptOutRequest` | `contentType`, `id` | 883857 : 2566403 |
| `POST` | `/vizportal/api/web/v1/orderFavorites` | `OrderFavoritesRequest` | `orderings` | 251629 : 2597700 |
| `POST` | `/vizportal/api/web/v1/performExtractEncryptionActionOnDatasources` | `PerformExtractEncryptionActionOnDatasourcesRequest` | `ids`, `type` | 17750 : 2161368 |
| `POST` | `/vizportal/api/web/v1/performExtractEncryptionActionOnFlowDrafts` | `PerformExtractEncryptionActionOnFlowDraftsRequest` | `ids`, `type` | 472400 : 2570198 |
| `POST` | `/vizportal/api/web/v1/performExtractEncryptionActionOnFlows` | `PerformExtractEncryptionActionOnFlowsRequest` | `ids`, `type` | 944726 : 2570690 |
| `POST` | `/vizportal/api/web/v1/performExtractEncryptionActionOnWorkbooks` | `PerformExtractEncryptionActionOnWorkbooksRequest` | `ids`, `type` | 88902 : 8393931 |
| `POST` | `/vizportal/api/web/v1/pkceGetAuthorizationCode` | `PKCEGetAuthorizationCodeRequest` | `codeChallenge`, `codeChallengeMethod` | 283596 : 3538714 |
| `POST` | `/vizportal/api/web/v1/pollExtractActionStatus` | `PollExtractActionStatusRequest` | `actionType`, `contentType`, `id` | 302479 : 2567503 |
| `POST` | `/vizportal/api/web/v1/putBroadcastView` | `CreateBroadcastViewRequest` | `acceptTermsOfUse`, `overwrite`, `showTabs`, `showWatermark`, `viewId` | 447759 : 551663 |
| `POST` | `/vizportal/api/web/v1/recordNavigationTiming` | `RecordNavigationTimingRequest` | `timing` | 158043 : 4161309 |
| `POST` | `/vizportal/api/web/v1/reevaluateUserIdentityConflicts` | `ReevaluateUserIdentityConflictsRequest` | `ids` | 542315 : 347828 |
| `POST` | `/vizportal/api/web/v1/refreshBaseImage` | `RefreshBaseImageRequest` | Not recovered | 851897 : 4680226 |
| `POST` | `/vizportal/api/web/v1/refreshSession` | `RefreshSessionRequest` | Not recovered | 732134 : 4161659 |
| `POST` | `/vizportal/api/web/v1/registerSiteEncryptionKey` | `RegisterSiteEncryptionKeyRequest` | `keyMetadata` | 910933 : 5509172 |
| `POST` | `/vizportal/api/web/v1/rejectPoolNode` | `RejectPoolNodeRequest` | Not recovered | 874543 : 4680553 |
| `POST` | `/vizportal/api/web/v1/removeFavorite` | `RemoveFavoriteRequest` | `objectId`, `objectType` | 681350 : 2598019 |
| `POST` | `/vizportal/api/web/v1/removeIdentityProvider` | `RemoveIdentityProviderRequest` | Not recovered | 52944 : 5776838 |
| `POST` | `/vizportal/api/web/v1/removeTagsFromDatasources` | `RemoveTagsFromDatasourcesRequest` | `ids`, `tags` | 107144 : 2162458 |
| `POST` | `/vizportal/api/web/v1/removeTagsFromFlows` | `RemoveTagsFromFlowsRequest` | `ids`, `tags` | 346864 : 2897214 |
| `POST` | `/vizportal/api/web/v1/removeTagsFromPublishedConnections` | `RemoveTagsFromPublishedConnectionsRequest` | `ids`, `tags` | 417713 : 3750247 |
| `POST` | `/vizportal/api/web/v1/removeTagsFromPublishedConnectionTables` | `RemoveTagsFromPublishedConnectionTablesRequest` | `ids`, `tags` | 117176 : 3794533 |
| `POST` | `/vizportal/api/web/v1/removeTagsFromViews` | `RemoveTagsFromViewsRequest` | `ids`, `tags` | 256365 : 7430334 |
| `POST` | `/vizportal/api/web/v1/removeTagsFromWorkbooks` | `RemoveTagsFromWorkbooksRequest` | `ids`, `tags` | 404235 : 8394983 |
| `POST` | `/vizportal/api/web/v1/removeUsersFromDataAlerts` | `RemoveUsersFromDataAlertsRequest` | `dataAlertIds`, `userIds` | 783034 : 2355200 |
| `POST` | `/vizportal/api/web/v1/removeUsersFromProfile` | `RemoveUsersFromProfileRequest` | `adminProfileLuid`, `userLuids` | 551169 : 165077 |
| `POST` | `/vizportal/api/web/v1/renameDatasource` | `RenameDatasourceRequest` | `id`, `name` | 886575 : 2162838 |
| `POST` | `/vizportal/api/web/v1/renameView` | `RenameViewRequest` | `id`, `name` | 379609 : 8337209 |
| `POST` | `/vizportal/api/web/v1/renameWorkbook` | `RenameWorkbookRequest` | `id`, `name` | 228336 : 8395353 |
| `POST` | `/vizportal/api/web/v1/requestAccessForContent` | `RequestAccessForContentRequest` | Not recovered | 66316 : 3851988 |
| `POST` | `/vizportal/api/web/v1/resetLoginRateLimiting` | `ResetLoginRateLimitingRequest` | `systemUserIds` | 183482 : 348664 |
| `POST` | `/vizportal/api/web/v1/resetLoginRateLimitingOnSiteUsers` | `ResetLoginRateLimitingOnSiteUsersRequest` | `siteUserIds` | 717087 : 348253 |
| `POST` | `/vizportal/api/web/v1/resetPassword` | `ResetPasswordRequest` | Not recovered | 726461 : 349013 |
| `POST` | `/vizportal/api/web/v1/resetServerSettings` | `ResetServerSettingsRequest` | Not recovered | 486208 : 4298048 |
| `POST` | `/vizportal/api/web/v1/resolveAmbiguousUserIdentityConflict` | `ResolveAmbiguousUserIdentityConflictRequest` | `dataRecordId`, `id` | 900641 : 349372 |
| `POST` | `/vizportal/api/web/v1/restoreArchivedContentToContainer` | `RestoreContentToContainerRequest` | `containerId`, `containerType`, `contentItems` | 268043 : 3829574 |
| `POST` | `/vizportal/api/web/v1/restoreSiteEncryptionDataKey` | `RestoreSiteEncryptionDataKeyRequest` | `dataKeyId` | 417993 : 5433521 |
| `POST` | `/vizportal/api/web/v1/resumeDataAlerts` | `ResumeDataAlertsRequest` | `ids` | 682368 : 2355567 |
| `POST` | `/vizportal/api/web/v1/resumeLinkedTasks` | `ResumeLinkedTasksRequest` | `ids` | 626703 : 3233859 |
| `POST` | `/vizportal/api/web/v1/resumeRunFlowTasks` | `ResumeRunFlowTasksRequest` | `ids` | 501312 : 2897574 |
| `POST` | `/vizportal/api/web/v1/resumeSubscription` | `ResumeSubscriptionRequest` | `id` | 877447 : 7400992 |
| `POST` | `/vizportal/api/web/v1/resumeTask` | `ResumeExtractTasksRequest` | `ids` | 523231 : 2567866 |
| `POST` | `/vizportal/api/web/v1/retryUserIdentityMigration` | `RetryUserIdentityMigrationRequest` | `ids` | 890758 : 349803 |
| `POST` | `/vizportal/api/web/v1/revertFlow` | `RevertFlowRequest` | `encryptedPasswordKeyId`, `id`, `keychains`, `version` | 572557 : 2897907 |
| `POST` | `/vizportal/api/web/v1/revertWorkbook` | `RevertWorkbookRequest` | `encryptedPasswordKeyId`, `id`, `keychains`, `version` | 611169 : 8395684 |
| `POST` | `/vizportal/api/web/v1/revokePersonalAccessToken` | `RevokePersonalAccessTokenRequest` | `refreshToken` | 229542 : 355449 |
| `POST` | `/vizportal/api/web/v1/revokePersonalAccessTokenByName` | `RevokePersonalAccessTokenByClientIdRequest` | Not recovered | 954349 : 355028 |
| `POST` | `/vizportal/api/web/v1/rotateSiteEncryptionDataKey` | `RotateSiteEncryptionDataKeyRequest` | Not recovered | 968234 : 5433922 |
| `POST` | `/vizportal/api/web/v1/rotateSiteEncryptionKey` | `RotateSiteEncryptionKeyRequest` | Not recovered | 304724 : 3120715 |
| `POST` | `/vizportal/api/web/v1/runActiveDirectoryGroupsSyncTask` | `RunActiveDirectoryGroupsSyncRequest` | Not recovered | 263534 : 7829658 |
| `POST` | `/vizportal/api/web/v1/runCreateExtractsOnDatasources` | `RunCreateExtractsOnDatasourcesRequest` | `encrypt`, `ids` | 797832 : 2163199 |
| `POST` | `/vizportal/api/web/v1/runCreateExtractsOnWorkbooks` | `RunCreateExtractsOnWorkbooksRequest` | `dsIds`, `encrypt`, `ids` | 213199 : 8397564 |
| `POST` | `/vizportal/api/web/v1/runExtractRefreshesOnDatasources` | `RunExtractRefreshesOnDatasourcesRequest` | `ids`, `type` | 686048 : 2163636 |
| `POST` | `/vizportal/api/web/v1/runExtractRefreshesOnPublishedConnection` | `RunExtractRefreshesOnPublishedConnectionRequest` | `level`, `startingItems`, `targetId`, `type` | 333366 : 3750711 |
| `POST` | `/vizportal/api/web/v1/runExtractRefreshesOnWorkbooks` | `RunExtractRefreshesOnWorkbooksRequest` | `ids`, `type` | 209657 : 8397997 |
| `POST` | `/vizportal/api/web/v1/runExtractTasks` | `RunExtractTasksRequest` | `ids` | 541219 : 2568201 |
| `POST` | `/vizportal/api/web/v1/runFlowOnOutputSteps` | `RunFlowOnOutputStepsRequest` | `flowId`, `flowOutputStepIds`, `flowRunSpecOutputStepParams`, `parameterParams` | 672668 : 2898535 |
| `POST` | `/vizportal/api/web/v1/runFlows` | `RunFlowsRequest` | `ids`, `isRunAllIncremental`, `runFlowParams` | 683547 : 2898870 |
| `POST` | `/vizportal/api/web/v1/runFlowTasks` | `RunFlowTasksRequest` | `ids` | 665532 : 2898206 |
| `POST` | `/vizportal/api/web/v1/runLinkedTasks` | `RunLinkedTasksRequest` | `ids` | 650929 : 3234190 |
| `POST` | `/vizportal/api/web/v1/runSchedules` | `RunSchedulesRequest` | `ids` | 369580 : 4021537 |
| `POST` | `/vizportal/api/web/v1/runServerSchedules` | `RunServerSchedulesRequest` | `ids` | 190839 : 4021862 |
| `POST` | `/vizportal/api/web/v1/runUserIdentityMigrationBackgroundJobNow` | `RunUserIdentityMigrationBackgroundJobNowRequest` | Not recovered | 151626 : 350241 |
| `POST` | `/vizportal/api/web/v1/runViewRecommendationsTrainerTask` | `RunViewRecommendationsTrainerRequest` | Not recovered | 306083 : 3824314 |
| `POST` | `/vizportal/api/web/v1/searchActiveDirectoryGroupName` | `SearchActiveDirectoryGroupNameRequest` | `name` | 584685 : 7830069 |
| `POST` | `/vizportal/api/web/v1/searchActiveDirectoryUserName` | `SearchActiveDirectoryUserNameRequest` | `name` | 281685 : 281228 |
| `POST` | `/vizportal/api/web/v1/sendImpactAnalysisEmails` | `SendImpactAnalysisEmailsRequest` | Not recovered | 160474 : 694789 |
| `POST` | `/vizportal/api/web/v1/setContentControlledPermissions` | `SetContentControlledPermissionsRequest` | Not recovered | 763804 : 3439948 |
| `POST` | `/vizportal/api/web/v1/setCustomizedViewsOwner` | `SetCustomizedViewsOwnerRequest` | `ids`, `ownerId` | 741406 : 8335622 |
| `POST` | `/vizportal/api/web/v1/setDataAlertsOwner` | `SetDataAlertsOwnerRequest` | `ids`, `ownerId` | 354669 : 2355910 |
| `POST` | `/vizportal/api/web/v1/setDatabasesContact` | `SetDatabasesContactRequest` | Not recovered | 725050 : 698249 |
| `POST` | `/vizportal/api/web/v1/setDataRolesOwner` | `SetDataRolesOwnerRequest` | `ids`, `ownerId` | 873791 : 2142027 |
| `POST` | `/vizportal/api/web/v1/setDatasourceAskDataSettings` | `SetDatasourceAskDataSettingsRequest` | Not recovered | 807649 : 2164068 |
| `POST` | `/vizportal/api/web/v1/setDatasourceDescription` | `SetDatasourceDescriptionRequest` | `description`, `id` | 276428 : 2164465 |
| `POST` | `/vizportal/api/web/v1/setDatasourceRefreshMode` | `SetDatasourceRefreshModeRequest` | `id`, `refreshMode` | 990208 : 2164863 |
| `POST` | `/vizportal/api/web/v1/setDatasourceRemoteAgent` | `SetDatasourceRemoteAgentRequest` | Not recovered | 447962 : 2165242 |
| `POST` | `/vizportal/api/web/v1/setDatasourceRemoteAgentReservation` | `SetDatasourceRemoteAgentReservationRequest` | Not recovered | 565175 : 2165643 |
| `POST` | `/vizportal/api/web/v1/setDatasourceRemoteExpectedRefreshDuration` | `UpdateRemoteRefreshExpectedDurationRequest` | `expectedRefreshDuration`, `id` | 62078 : 2480004 |
| `POST` | `/vizportal/api/web/v1/setDatasourceRemoteQueryAgent` | `SetDatasourceRemoteQueryAgentRequest` | Not recovered | 206799 : 2166076 |
| `POST` | `/vizportal/api/web/v1/setDatasourcesOwner` | `SetDatasourcesOwnerRequest` | `ids`, `ownerId` | 446752 : 2166905 |
| `POST` | `/vizportal/api/web/v1/setDatasourceUsingRemoteQueryAgent` | `SetDatasourceUsingRemoteQueryAgentRequest` | `id` | 58105 : 2166494 |
| `POST` | `/vizportal/api/web/v1/setDisplayTabs` | `SetDisplayTabsRequest` | `displayTabs`, `ids` | 147256 : 8397213 |
| `POST` | `/vizportal/api/web/v1/setEnabledLinkedTaskStatusForSchedules` | `SetEnabledLinkedTaskStatusForSchedulesRequest` | `enabled`, `ids` | 609596 : 3234559 |
| `POST` | `/vizportal/api/web/v1/setEnabledStatusForSchedules` | `SetEnabledStatusForSchedulesRequest` | `enabled`, `ids` | 386914 : 4022233 |
| `POST` | `/vizportal/api/web/v1/setExplicitPermissions` | `SetExplicitPermissionsRequest` | `permissions` | 150170 : 3442419 |
| `POST` | `/vizportal/api/web/v1/setExtractTaskPconnAttributes` | `SetExtractTaskPublishedConnectionAttributesRequest` | `id`, `level`, `startingItems`, `type` | 896010 : 3751192 |
| `POST` | `/vizportal/api/web/v1/setExtractTasksPriority` | `SetExtractTasksPriorityRequest` | `ids`, `priority` | 181074 : 2568550 |
| `POST` | `/vizportal/api/web/v1/setExtractTasksSchedule` | `SetExtractTasksScheduleRequest` | `ids`, `scheduleId` | 828846 : 2568942 |
| `POST` | `/vizportal/api/web/v1/setExtractTasksSelfServiceSchedule` | `SetExtractTasksSelfServiceScheduleRequest` | `ids`, `schedule`, `scheduleName`, `type` | 851067 : 2569356 |
| `POST` | `/vizportal/api/web/v1/setFlowDescription` | `SetFlowDescriptionRequest` | `description`, `id` | 544250 : 2899219 |
| `POST` | `/vizportal/api/web/v1/setFlowDraftName` | `SetFlowDraftNameRequest` | `id`, `name` | 774849 : 2899577 |
| `POST` | `/vizportal/api/web/v1/setFlowName` | `SetFlowNameRequest` | `id`, `name` | 579670 : 2899898 |
| `POST` | `/vizportal/api/web/v1/setFlowsOwner` | `SetFlowsOwnerRequest` | `ids`, `ownerId` | 487435 : 2900205 |
| `POST` | `/vizportal/api/web/v1/setLensesOwner` | `SetLensesOwnerRequest` | `ids`, `ownerId` | 951290 : 3168622 |
| `POST` | `/vizportal/api/web/v1/setLinkedTasksAllowed` | `SetLinkedTasksAllowedRequest` | `scheduleIds`, `shouldAllowLinkedTasks` | 371509 : 3235004 |
| `POST` | `/vizportal/api/web/v1/setLinkedTasksPriority` | `UpdateLinkedTasksPriorityRequest` | `ids`, `priority` | 983269 : 3236155 |
| `POST` | `/vizportal/api/web/v1/setMobileSecuritySettingsForServer` | `SetMobileSecuritySettingsForServerRequest` | Not recovered | 380525 : 5384571 |
| `POST` | `/vizportal/api/web/v1/setMobileSecuritySettingsForSite` | `SetMobileSecuritySettingsForSiteRequest` | Not recovered | 534188 : 5385006 |
| `POST` | `/vizportal/api/web/v1/setProjectControlledPermissions` | `SetProjectControlledPermissionsRequest` | Not recovered | 879183 : 3440369 |
| `POST` | `/vizportal/api/web/v1/setProjectDescription` | `SetProjectDescriptionRequest` | `description`, `id` | 268360 : 3544561 |
| `POST` | `/vizportal/api/web/v1/setProjectName` | `SetProjectNameRequest` | `id`, `name` | 273373 : 3544929 |
| `POST` | `/vizportal/api/web/v1/setProjectsOwner` | `SetProjectsOwnerRequest` | `ids`, `ownerId` | 485995 : 3545266 |
| `POST` | `/vizportal/api/web/v1/setPublishedConnectionDescription` | `SetPublishedConnectionDescriptionRequest` | Not recovered | 826235 : 3751651 |
| `POST` | `/vizportal/api/web/v1/setPublishedConnectionName` | `SetPublishedConnectionNameRequest` | `id`, `name` | 765569 : 3752070 |
| `POST` | `/vizportal/api/web/v1/setPublishedConnectionsOwner` | `SetPublishedConnectionsOwnerRequest` | `ids`, `ownerId` | 895249 : 3752467 |
| `POST` | `/vizportal/api/web/v1/setPublishedConnectionTableDescription` | `SetPublishedConnectionTableDescriptionRequest` | Not recovered | 389143 : 3795013 |
| `POST` | `/vizportal/api/web/v1/setPublishedConnectionTableName` | `SetPublishedConnectionTableNameRequest` | `id`, `name` | 333874 : 3795462 |
| `POST` | `/vizportal/api/web/v1/setRunFlowTaskOutputSteps` | `SetRunFlowTaskOutputStepsRequest` | `flowOutputStepIds`, `flowRunSpecOutputStepParams`, `id`, `isRunAllIncremental`, `parameterParams`, `runAllOutputs` | 204453 : 2900558 |
| `POST` | `/vizportal/api/web/v1/setRunFlowTasksPriority` | `SetRunFlowTasksPriorityRequest` | `ids`, `priority` | 874054 : 2900941 |
| `POST` | `/vizportal/api/web/v1/setRunFlowTasksSchedule` | `SetRunFlowTasksScheduleRequest` | `ids`, `scheduleId` | 837154 : 2901333 |
| `POST` | `/vizportal/api/web/v1/setRunFlowTasksSelfServiceSchedule` | `SetRunFlowTasksSelfServiceScheduleRequest` | `ids`, `schedule` | 445125 : 2901747 |
| `POST` | `/vizportal/api/web/v1/setRunNowForSites` | `SetRunNowForSitesRequest` | `shouldEnable`, `sites` | 432904 : 4298393 |
| `POST` | `/vizportal/api/web/v1/setSandboxSettingsForAllSites` | `SetSandboxSettingsForAllSitesRequest` | Not recovered | 950509 : 4298754 |
| `POST` | `/vizportal/api/web/v1/setScheduleName` | `SetScheduleNameRequest` | `id`, `name` | 469860 : 4022628 |
| `POST` | `/vizportal/api/web/v1/setShowWelcomeScreen` | `SetShowWelcomeScreenRequest` | `showWelcomeScreen` | 886677 : 3043396 |
| `POST` | `/vizportal/api/web/v1/setSiteAttributeMapping` | `SetSiteAttributeMappingRequest` | `idpConfigurationId`, `idpConfigurationName`, `siteSAMLAttributeMapping` | 616420 : 5777207 |
| `POST` | `/vizportal/api/web/v1/setSiteLevelEmbeddingConfiguration` | `SetSiteLevelEmbeddingConfigurationRequest` | `allow`, `idpConfigurationId` | 285098 : 5777602 |
| `POST` | `/vizportal/api/web/v1/setSiteSAMLAllowEmbeddedAuthentication` | `SetSiteSAMLAllowEmbeddedAuthenticationRequest` | `allow`, `idpConfigurationId` | 55754 : 5778048 |
| `POST` | `/vizportal/api/web/v1/setSiteSAMLAuthSettingForEmbeddedViews` | `SetSiteSAMLAuthSettingForEmbeddedViewsRequest` | `authSetting`, `idpConfigurationId` | 929800 : 5778511 |
| `POST` | `/vizportal/api/web/v1/setSiteSAMLEnabled` | `SetSiteSAMLEnabledRequest` | `enable`, `idpConfigurationId` | 710998 : 5778934 |
| `POST` | `/vizportal/api/web/v1/setSmbVolumeForPool` | `SetSmbVolumesRequest` | Not recovered | 240503 : 4680870 |
| `POST` | `/vizportal/api/web/v1/setSubscriptionsDataCondition` | `SetSubscriptionsDataConditionRequest` | `dataConditionType`, `ids` | 838707 : 7401812 |
| `POST` | `/vizportal/api/web/v1/setSubscriptionsFormat` | `SetSubscriptionsFormatRequest` | Not recovered | 757774 : 7402591 |
| `POST` | `/vizportal/api/web/v1/setSubscriptionsSchedule` | `SetSubscriptionsFrequencyRequest` | `ids`, `scheduleId` | 437873 : 7402964 |
| `POST` | `/vizportal/api/web/v1/setSubscriptionsSelfServiceSchedule` | `SetSelfServiceSubscriptionsFrequencyRequest` | `ids`, `schedule` | 701418 : 7401376 |
| `POST` | `/vizportal/api/web/v1/setSubscriptionSubject` | `SetSubscriptionSubjectRequest` | `id`, `subject` | 929079 : 7402209 |
| `POST` | `/vizportal/api/web/v1/setTablesContact` | `SetTablesContactRequest` | Not recovered | 494315 : 698592 |
| `POST` | `/vizportal/api/web/v1/setUserAdminProfileBySites` | `SetUserAdminProfileBySitesRequest` | Not recovered | 469563 : 165452 |
| `POST` | `/vizportal/api/web/v1/setUsersAdminProfile` | `SetUsersAdminProfileRequest` | `adminProfileLuid`, `userLuids` | 32846 : 8111836 |
| `POST` | `/vizportal/api/web/v1/setWorkbookDescription` | `SetWorkbookDescriptionRequest` | `description`, `id` | 612708 : 8396488 |
| `POST` | `/vizportal/api/web/v1/setWorkbooksOwner` | `SetWorkbooksOwnerRequest` | `ids`, `ownerId` | 948974 : 8396866 |
| `POST` | `/vizportal/api/web/v1/shareCluster` | `ShareClusterToTenantSitesRequest` | Not recovered | 263399 : 4681213 |
| `POST` | `/vizportal/api/web/v1/shouldShowIdentityMigrationInfoToast` | `ShouldShowIdentityMigrationInfoToastRequest` | Not recovered | 379003 : 351082 |
| `POST` | `/vizportal/api/web/v1/switchSite` | `SwitchSiteRequest` | `urlName` | 240512 : 6003458 |
| `POST` | `/vizportal/api/web/v1/syncActiveDirectoryGroup` | `SyncActiveDirectoryGroupRequest` | `domainName`, `grantLicenseMode`, `name`, `siteRole` | 126184 : 7830611 |
| `POST` | `/vizportal/api/web/v1/syncActiveDirectoryGroups` | `SyncActiveDirectoryGroupsRequest` | `groups` | 133663 : 7830984 |
| `POST` | `/vizportal/api/web/v1/testAuthCredential` | `TestAuthCredentialRequest` | `id` | 482910 : 2037900 |
| `POST` | `/vizportal/api/web/v1/testExternalKeyConnection` | `TestEncryptionKeyConnectionRequest` | `externalKeyId` | 179869 : 5509561 |
| `POST` | `/vizportal/api/web/v1/unhideRecommendation` | `UndoHideRecommendationRequest` | `objectId`, `objectType` | 400577 : 3824713 |
| `POST` | `/vizportal/api/web/v1/updateAdminProfile` | `UpdateAdminProfileRequest` | Not recovered | 960542 : 165827 |
| `POST` | `/vizportal/api/web/v1/updateAdminProfileSites` | `UpdateAdminProfileSitesRequest` | Not recovered | 131776 : 166180 |
| `POST` | `/vizportal/api/web/v1/updateBaasClusterName` | `UpdateBaasClusterNameRequest` | Not recovered | 534136 : 4681577 |
| `POST` | `/vizportal/api/web/v1/updateBaasEdgePool` | `UpdateBaasEdgePoolRequest` | Not recovered | 180489 : 4682056 |
| `POST` | `/vizportal/api/web/v1/updateBaasPoolServiceTokens` | `UpdateBaasPoolServiceTokensRequest` | Not recovered | 358655 : 4682409 |
| `POST` | `/vizportal/api/web/v1/updateBooleanServerSetting` | `UpdateBooleanServerSettingRequest` | `setting`, `value` | 311088 : 4299787 |
| `POST` | `/vizportal/api/web/v1/updateConnections` | `UpdateConnectionsRequest` | Not recovered | 732222 : 2270625 |
| `POST` | `/vizportal/api/web/v1/updateConnectionsOAuth` | `UpdateConnectionsOAuthRequest` | `clearWorkgroupAuthMode`, `ids`, `keychainEntryId`, `usingRemoteQueryAgent` | 833693 : 2033883 |
| `POST` | `/vizportal/api/web/v1/updateConnectionUsingRemoteQueryAgent` | `UpdateConnectionUsingRemoteQueryAgentRequest` | Not recovered | 41196 : 2270208 |
| `POST` | `/vizportal/api/web/v1/updateDisplayMode` | `UpdateDisplayModeRequest` | `displayMode` | 301045 : 7061305 |
| `POST` | `/vizportal/api/web/v1/updateEdgePool` | `UpdateEdgePoolRequest` | Not recovered | 974316 : 4454777 |
| `POST` | `/vizportal/api/web/v1/updateExpiredPassword` | `UpdateExpiredPasswordRequest` | Not recovered | 574776 : 351797 |
| `POST` | `/vizportal/api/web/v1/updateExtensionsServerSettings` | `UpdateExtensionsServerSettingsRequest` | Not recovered | 551206 : 4771516 |
| `POST` | `/vizportal/api/web/v1/updateExtensionsSiteSettings` | `UpdateExtensionsSiteSettingsRequest` | Not recovered | 350499 : 4771927 |
| `POST` | `/vizportal/api/web/v1/updateGroup` | `UpdateGroupRequest` | Not recovered | 886927 : 7831675 |
| `POST` | `/vizportal/api/web/v1/updateGroupName` | `UpdateGroupNameRequest` | Not recovered | 620082 : 7831358 |
| `POST` | `/vizportal/api/web/v1/updateGroupsMinimumSiteRole` | `UpdateGroupsMinimumSiteRoleRequest` | `grantLicenseMode`, `groupIds`, `minimumSiteRole` | 14290 : 7832007 |
| `POST` | `/vizportal/api/web/v1/updateLastSeenUserNotification` | `UpdateLastSeenUserNotificationRequest` | `id` | 865875 : 8180127 |
| `POST` | `/vizportal/api/web/v1/updateLinkedTask` | `UpdateLinkedTaskRequest` | `id`, `linkedTaskItems`, `scheduleId` | 328631 : 3235355 |
| `POST` | `/vizportal/api/web/v1/updateLinkedTaskSelfServiceSchedules` | `UpdateLinkedTaskSelfServiceSchedulesRequest` | `id`, `linkedTaskItems`, `schedule` | 512703 : 3235726 |
| `POST` | `/vizportal/api/web/v1/updateLinkedTasksSchedule` | `UpdateLinkedTasksScheduleRequest` | `ids`, `scheduleId` | 563616 : 3236537 |
| `POST` | `/vizportal/api/web/v1/updateMarkAnimationEnabledSetting` | `UpdateMarkAnimationSettingRequest` | Not recovered | 738958 : 8301429 |
| `POST` | `/vizportal/api/web/v1/updateNotificationSetting` | `UpdateNotificationSettingRequest` | Not recovered | 348749 : 8301825 |
| `POST` | `/vizportal/api/web/v1/updateNotificationsReadStateForUser` | `UpdateUserNotificationReadStateRequest` | Not recovered | 66031 : 8181223 |
| `POST` | `/vizportal/api/web/v1/updatePrepExtensionsServerSettings` | `UpdatePrepExtensionsServerSettingsRequest` | Not recovered | 985367 : 4773172 |
| `POST` | `/vizportal/api/web/v1/updatePrepExtensionsSiteSettings` | `UpdatePrepExtensionsSiteSettingsRequest` | Not recovered | 888563 : 4773607 |
| `POST` | `/vizportal/api/web/v1/updateRemoteRefreshSchedule` | `UpdateRemoteRefreshScheduleRequest` | `final`, `initial`, `targetId` | 986512 : 2480440 |
| `POST` | `/vizportal/api/web/v1/updateResourceGovernanceServerSettings` | `UpdateResourceGovernanceServerSettingsRequest` | `resourceGovernanceServerSettings` | 760311 : 4050861 |
| `POST` | `/vizportal/api/web/v1/updateResourceGovernanceSiteSettings` | `UpdateResourceGovernanceSiteSettingsRequest` | Not recovered | 760311 : 4050242 |
| `POST` | `/vizportal/api/web/v1/updateSchedule` | `UpdateScheduleRequest` | `enabledForLinkedTasks`, `id`, `name`, `parallel`, `priority`, `scheduleDetails`, `scheduleType` | 362745 : 426136 |
| `POST` | `/vizportal/api/web/v1/updateScheduleFrequencyServerSetting` | `UpdateScheduleFrequencyServerSettingRequest` | `setting`, `value` | 434714 : 425737 |
| `POST` | `/vizportal/api/web/v1/updateSelfServiceScheduleForLinkedTasks` | `UpdateSelfServiceScheduleForLinkedTasksRequest` | `ids`, `schedule` | 410355 : 3236950 |
| `POST` | `/vizportal/api/web/v1/updateServerUsersAdminStatus` | `UpdateServerUsersAdminStatusRequest` | `admin`, `userIds` | 542753 : 8112207 |
| `POST` | `/vizportal/api/web/v1/updateServerUsersSiteMembership` | `UpdateServerUsersSiteMembershipRequest` | `addToSiteRoles`, `removeFromSiteIds`, `userIds` | 496421 : 8112616 |
| `POST` | `/vizportal/api/web/v1/updateServerWelcomeChannelInfo` | `UpdateServerWelcomeChannelInfoRequest` | `welcomeChannelEnabledForServer`, `welcomeChannelServerFooter` | 797671 : 3043771 |
| `POST` | `/vizportal/api/web/v1/updateShouldSuppressDataOrientationAutoOpen` | `UpdateShouldSuppressDataOrientationAutoOpenRequest` | Not recovered | 189204 : 8306933 |
| `POST` | `/vizportal/api/web/v1/updateShowDataManagementAwareness` | `UpdateDataManagementAwarenessRequest` | `catalogAwarenessEnabled`, `prepConductorAwarenessEnabled`, `user` | 822909 : 8301022 |
| `POST` | `/vizportal/api/web/v1/updateShowPrepConductorAwareness` | `UpdateShowPrepConductorAwarenessRequest` | `enabled` | 502192 : 2902182 |
| `POST` | `/vizportal/api/web/v1/updateSiteAvailability` | `UpdateSiteAvailabilityRequest` | `availability`, `ids` | 811066 : 6003777 |
| `POST` | `/vizportal/api/web/v1/updateSiteBridgeSettingsForSiteAdmin` | `UpdateSiteBridgeSettingsForSiteAdminRequest` | Not recovered | 265793 : 6004172 |
| `POST` | `/vizportal/api/web/v1/updateSiteDataConnectSettingsForSiteAdmin` | `UpdateSiteDataConnectSettingsForSiteAdminRequest` | Not recovered | 852359 : 6004633 |
| `POST` | `/vizportal/api/web/v1/updateSiteSettingsForServerAdmin` | `UpdateSiteSettingsForServerAdminRequest` | Not recovered | 238870 : 4302538 |
| `POST` | `/vizportal/api/web/v1/updateSiteSettingsForSiteAdmin` | `UpdateSiteSettingsForSiteAdminRequest` | `id`, `siteAdminSettings`, `subscriptionSettings` | 371354 : 4302961 |
| `POST` | `/vizportal/api/web/v1/updateSiteStartPage` | `UpdateSiteStartPageRequest` | `siteId`, `startPage` | 716994 : 8302198 |
| `POST` | `/vizportal/api/web/v1/updateStringServerSetting` | `UpdateStringServerSettingRequest` | `encrypt`, `setting`, `value` | 173244 : 4300524 |
| `POST` | `/vizportal/api/web/v1/updateSuspendedDataAlertNotificationSetting` | `UpdateSuspendedDataAlertSettingRequest` | Not recovered | 536246 : 2356295 |
| `POST` | `/vizportal/api/web/v1/updateSuspendedSubscriptionNotificationSetting` | `UpdateSuspendedSubscriptionSettingRequest` | Not recovered | 689064 : 7404211 |
| `POST` | `/vizportal/api/web/v1/updateToastAutoDismissSetting` | `UpdateToastAutoDismissRequest` | Not recovered | 272405 : 8302553 |
| `POST` | `/vizportal/api/web/v1/updateUserAuthSettings` | `UpdateUserAuthSettingsRequest` | `authSetting`, `idpConfigurationId`, `idpConfigurationName`, `userIds` | 924120 : 8302945 |
| `POST` | `/vizportal/api/web/v1/updateUserDisplayName` | `UpdateUserDisplayNameRequest` | Not recovered | 806446 : 8303498 |
| `POST` | `/vizportal/api/web/v1/updateUserEmail` | `UpdateUserEmailRequest` | Not recovered | 881023 : 8303847 |
| `POST` | `/vizportal/api/web/v1/updateUserLanguage` | `UpdateUserLanguageRequest` | Not recovered | 724556 : 8304178 |
| `POST` | `/vizportal/api/web/v1/updateUserLocale` | `UpdateUserLocaleRequest` | Not recovered | 220369 : 8304914 |
| `POST` | `/vizportal/api/web/v1/updateUserLocalTimeZoneData` | `UpdateUserLocalTimeZoneDataRequest` | Not recovered | 737343 : 8304539 |
| `POST` | `/vizportal/api/web/v1/updateUsersAdminStatus` | `UpdateUsersAdminStatusRequest` | `admin`, `userIds` | 54539 : 8113018 |
| `POST` | `/vizportal/api/web/v1/updateUsersGroupMembership` | `UpdateUsersGroupMembershipRequest` | `addToGroupIds`, `removeFromGroupIds`, `userIds` | 921447 : 8113393 |
| `POST` | `/vizportal/api/web/v1/updateUsersSiteRole` | `UpdateUsersSiteRoleRequest` | `siteRole`, `userIds` | 515677 : 8113770 |
| `POST` | `/vizportal/api/web/v1/updateUserStartPage` | `UpdateUserStartPageRequest` | Not recovered | 491789 : 8305251 |
| `POST` | `/vizportal/api/web/v1/updateViewerControlledTheme` | `UpdateViewerControlledThemeRequest` | Not recovered | 797152 : 8305616 |
| `POST` | `/vizportal/api/web/v1/updateViewerControlledVizTheme` | `UpdateViewerControlledVizThemeRequest` | Not recovered | 873365 : 8306019 |
| `POST` | `/vizportal/api/web/v1/updateWorkbookDataFreshnessPolicy` | `UpdateDataFreshnessPolicyRequest` | `cachingPolicyType`, `daysStringCsv`, `deletePolicy`, `intervalInMinutes`, `refreshTimeOfDay`, `timezoneId`, `workbookId` | 985534 : 2085057 |
| `POST` | `/vizportal/api/web/v1/validateApiKey` | `VerifyCloudIntegrationApiKeyRequest` | `apiKey`, `apiKeySettingName`, `tsId` | 407768 : 4300907 |
| `POST` | `/vizportal/api/web/v1/validateCustomOAuthConfig` | `ValidateCustomOAuthConfigRequest` | `customOAuthConfig`, `dbClass` | 817029 : 2034256 |
| `POST` | `/vizportal/api/web/v1/validatePasswordResetToken` | `ValidatePasswordResetTokenRequest` | Not recovered | 652960 : 352168 |
| `POST` | `/vizportal/api/web/v1/verifySecurityFileContentActivateConfig` | `ActivityLogVerifySecurityFileRequest` | `fileContent` | 881272 : 4265824 |

</details>

### Service RPC methods

Source: the same [VizPortal bundle](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6). Modules `671837` and `326399` build `/services/rpc/{service}/{method}` and POST the request parameters directly. This transport differs from the VizPortal `{method, params}` envelope. Feature/permission/deployment access remains unverified.

| Method | Path | Request class | Observed parameter keys | Module : offset |
| --- | --- | --- | --- | --- |
| `POST` | `/services/rpc/analyticsextensions/addAnalyticsExtensionsConnection` | `AddAnalyticsExtConnectionSettingsRequest` | Not recovered | 687031 : 4767096 |
| `POST` | `/services/rpc/analyticsextensions/deleteAnalyticsExtensionsConnection` | `DeleteAnalyticsExtConnectionSettingsRequest` | Not recovered | 847817 : 4767559 |
| `POST` | `/services/rpc/analyticsextensions/deleteConnectionFromWorkbook` | `RemoveAnalyticsExtConnectionForWorkbookRequest` | `workbook_luid` | 753491 : 8394421 |
| `POST` | `/services/rpc/analyticsextensions/getAnalyticsExtensionsConnections` | `GetAnalyticsExtConnectionSettingsRequest` | Not recovered | 573819 : 4768518 |
| `POST` | `/services/rpc/analyticsextensions/getAnalyticsExtensionsServerSettings` | `GetExtsvcServerSettingsRequest` | Not recovered | 103370 : 4766664 |
| `POST` | `/services/rpc/analyticsextensions/getAnalyticsExtensionsSiteSettings` | `GetAnalyticsExtSiteSettingsRequest` | Not recovered | 756809 : 4768964 |
| `POST` | `/services/rpc/analyticsextensions/getConnectionOptionsForWorkbook` | `GetAnalyticsConnectionOptionsForWorkbookRequest` | `workbook_luid` | 983916 : 4768042 |
| `POST` | `/services/rpc/analyticsextensions/updateAnalyticsExtensionsConnection` | `UpdateAnalyticsExtConnectionSettingsRequest` | Not recovered | 642156 : 4769412 |
| `POST` | `/services/rpc/analyticsextensions/updateAnalyticsExtensionsServerSettings` | `UpdateExtsvcServerSettingsRequest` | Not recovered | 375953 : 4770312 |
| `POST` | `/services/rpc/analyticsextensions/updateAnalyticsExtensionsSiteSettings` | `UpdateAnalyticsExtSiteSettingsRequest` | Not recovered | 6826 : 4769873 |
| `POST` | `/services/rpc/analyticsextensions/updateWorkbookWithConnection` | `SetAnalyticsExtConnectionForWorkbookRequest` | Not recovered | 75388 : 8396046 |
| `POST` | `/services/rpc/authn/ListIdentityPools` | `ListIdentityPoolsRequest` | Not recovered | 148580 : 352565 |
| `POST` | `/services/rpc/custom_domains_service/createSiteCustomDomainSettings` | `AddCustomDomainTagRequest` | Not recovered | 845643 : 4872760 |
| `POST` | `/services/rpc/custom_domains_service/deleteSiteCustomDomainSettings` | `DeleteCustomDomainTagRequest` | `site_luid` | 49564 : 4873413 |
| `POST` | `/services/rpc/custom_domains_service/getSiteCustomDomain` | `GetCustomDomainTagRequest` | `site_luid` | 680208 : 4874220 |
| `POST` | `/services/rpc/custom_domains_service/getSiteCustomDomainSettings` | `GetCustomDomainSettingTagRequest` | `site_luid` | 143407 : 4873819 |
| `POST` | `/services/rpc/custom_domains_service/updateSiteCustomDomainSettings` | `UpdateCustomDomainTagRequest` | Not recovered | 845643 : 4873024 |
| `POST` | `/services/rpc/monolith_grpc/deleteSiteSMTPCredential` | `DeleteSiteSMTPCredentialRequest` | `site_luid` | 163721 : 4988603 |
| `POST` | `/services/rpc/monolith_grpc/setSiteSMTPCredential` | `SetSiteSMTPCredentialRequest` | Not recovered | 169156 : 4989093 |

### Prep editor routes

Source: [pod Prep web application](https://prod-apsoutheast-a.online.tableau.com/flow-editor/static/webApp.js?1796427869885). Module `37994` maps `Yz` to GET, `jp` to POST, `P3` to PUT and `$5` to DELETE. It JSON-serializes POST/PUT and sets the XSRF header from the cookie.

**Read the paths as bundle route templates.** Module `86377`, offset `8745165`, strips one leading slash before issuing the request. Thus `/api/foo` becomes relative `api/foo`; it resolves to `/flow-editor/api/foo` when the document base directory is `/flow-editor/`. This is not a universal prefix mapping for desktop-only candidates. Module `37994`, offset `7642220`, merges global query parameters before relative URL conversion. Keep the current `draftLuid` context as observed in the live web examples; the static code does not prove that every route requires identical query parameters.

Placeholder names such as `{e}` retain unresolved source variables. `{projectId}` and other semantic names normalize equivalent obvious path variants. The table omits query strings when grouping route shapes. Flow-operation polling additionally constructs `version`, `excludeStats=true` and, after a schema exists, `excludeSchema=true`. The separate relative literal `api/querycache/refresh` is retained as written.

Other recovered query keys, kept separately from body fields:

| Bundle route / family | Observed query keys |
| --- | --- |
| `/api/connections/{connectionId}/schemas` and `/schemas/{databaseId}/tables` | `q`, `t` |
| `/api/flows/search` | `name`, `projectLuid` |
| `/api/vizportalApi/checkCompatibility` | `serverHost` |
| `/api/vizportalApi/trials` | `trialType` |
| GET and POST `/api/flows/versioning` | `localFile` |
| Versioning `downgrade`, `forceDowngrade`, `incompatibleNodeIdsAndFeatureNames`, `softwareVersionCompatibility`, `softwareVersionCompatibleFeatures` | `softwareVersion` |

CRMA folder/dataset callers also use a conditional query builder whose keys were not resolved. Polling's `traceLabel` is a client logging option, not a GET body or query field. These keys are call-site observations, not complete schemas.

`Explicit Desktop` means the operation/path names Desktop directly. `Native candidate` means local/native semantics suggest that deployment; it is an inference, not a Cloud exclusion test. `Shared / unknown` means the extraction cannot establish deployment applicability. Static operation names explain caller intent; they do not establish safe query validation or execution semantics. In particular, batches, publishing, credential changes and delete routes are not read-only probes.

HTTP method alone does not establish safety: the shared bundle's GET `/api/prepPerfRecording/startPerfRecording` starts recording state. Do not execute discovered GETs indiscriminately.

<details>
<summary>112 canonical Prep method/route shapes</summary>

| Method | Bundle route | Caller operation | Observed body keys | Deployment evidence | Module : offset |
| --- | --- | --- | --- | --- | --- |
| `POST` | `/api/autosave/getAvailableDrafts` | `sendGetDraftsRequest` | `openPrepWindowUuids` | Native candidate | 11349 : 6845990 |
| `POST` | `/api/autosave/removeDraft` | `sendDeleteDraftRequest` | `sessionIdentifier` | Native candidate | 11349 : 6845737 |
| `POST` | `/api/autosave/saveDraft` | `sendSaveDraftRequest` | Not recovered | Native candidate | 11349 : 6847286 |
| `POST` | `/api/batches/flows` | `createFullScheduleBatchModeRunRequest` | `flowLuid`, `runType`, `parameterParams` | Shared / unknown | 77281 : 8306373 |
| `POST` | `/api/batches/outputs` | `createScheduleBatchModeRunOnEndpointRequest` | `flowLuid`, `outputEndpoints`, `runType`, `parameterParams` | Shared / unknown | 77281 : 8305315 |
| `POST` | `/api/cacheOperations` | `getDomainInfo` | `flowHash`, `analyzerDescriptor`, `fallbackWhenCacheResourceNotFound`, `filter` | Shared / unknown | 92950 : 7763415 |
| `GET` | `/api/cacheOperations/getSemanticRoles` | `handleRequestSemanticRoles` | Not recovered | Shared / unknown | 79248 : 7920703 |
| `GET` | `/api/cacheOperations/getSemanticRolesPreview` | `handleRequestSemanticRolePreviews` | Not recovered | Shared / unknown | 79248 : 7921310 |
| `POST` | `/api/cacheOperations/runAnalyzerOnCacheRequest` | `AnalyzerOps_requestSingleCacheAnalyzer` | `uuid`, `flowHash`, `analyzerDescriptor`, `preAnalyzerTransforms` | Shared / unknown | 69465 : 5685791 |
| `POST` | `/api/cacheOperations/runCompositeAnalyzer` | `AnalyzerOps_requestCompositeCacheAnalyzer` | `uuid`, `flowHash`, `analyzerDescriptors`, `preAnalyzerTransforms` | Shared / unknown | 69465 : 5686969 |
| `POST` | `/api/connections/cloneConnection` | `callCloneConnection` | Not recovered | Shared / unknown | 79039 : 6540170 |
| `POST` | `/api/connections/connect` | `callConnectToServer` | `connectionId`, `connectionAttributes`, `parameterScope` | Shared / unknown | 79039 : 6539984 |
| `POST` | `/api/connections/connectDialog` | `callConnectDialogToServer` | Not recovered | Shared / unknown | 79039 : 6539800 |
| `POST` | `/api/connections/connectDialogWithServerKeychain` | `callConnectDialogWithServerKeychain` | Not recovered | Shared / unknown | 79039 : 6539900 |
| `POST` | `/api/connections/connectToServerWithServerKeychain` | `callConnectToServerWithServerKeychain` | Not recovered | Shared / unknown | 79039 : 6540086 |
| `POST` | `/api/connections/getConnectionSettings` | `callGetConnectionDialogSettings` | `connectionType`, `id`, `name`, `connectionAttributes` | Shared / unknown | 79039 : 6539710 |
| `POST` | `/api/connections/getOauthKeychainAttrs` | `callGetOauthKeychainAttrs` | Not recovered | Shared / unknown | 79039 : 6539528 |
| `POST` | `/api/connections/listServerObjects` | `callListServerObjects` | `params`, `connectionInfo`, `parameterScope` | Shared / unknown | 79039 : 6539614 |
| `POST` | `/api/connections/loadAllConnections` | `callLoadAllConnections` | Not recovered | Shared / unknown | 79039 : 6540447 |
| `POST` | `/api/connections/loadAllConnectionsAndGetDocConnections` | `callLoadAllConnectionsAndGetDocConnections` | `request body forwarded from argument e; shape not resolved here` | Shared / unknown | 79039 : 6540486 |
| `POST` | `/api/connections/loadAllConnectionsAndGetDocConnections/{flowLuid}` | `callLoadAllConnectionsAndGetDocConnections` | `request body forwarded from argument e; shape not resolved here` | Shared / unknown | 79039 : 6540486 |
| `POST` | `/api/connections/removeConnections` | `callRemoveConnections` | Not recovered | Shared / unknown | 79039 : 6540380 |
| `DELETE` | `/api/connections/{connectionId}` | `handleUserRemoveConnectionAction` | Not recovered | Shared / unknown | 87574 : 6529066 |
| `POST` | `/api/connections/{connectionId}/getPromptDialogVariablesInfo` | `getLoadInputNodePayloadFromTableSpec` | `connectionAttrs`, `connectionId`, `tableName` | Shared / unknown | 8291 : 6547104 |
| `POST` | `/api/connections/{connectionId}/listFields` | `handleOutputColumnsRequested` | `connectionAttributes`, `relation`, `parameterScope` | Shared / unknown | 69465 : 5675930 |
| `GET` | `/api/connections/{connectionId}/schemas` | `handleUserAddThenSelectHierarchyAction` | Not recovered | Shared / unknown | 87574 : 6530003 |
| `GET` | `/api/connections/{connectionId}/schemas/{databaseId}/tables` | `handleUserSearchTablesAction` | Not recovered | Shared / unknown | 87574 : 6531915 |
| `POST` | `/api/connectivity-utils/connectors/2` | `getServerConnectors` | Not recovered | Shared / unknown | 85121 : 6502981 |
| `POST` | `/api/convertAndPublishDatasource` | `convertAndPublishDatasource` | `filePath`, `loomDoc`, `nodeId`, `projectName`, `projectLuid`, `datasourceName`, `datasourceDescription`, `embedSavedCredentialInfo` | Shared / unknown | 49602 : 8473079 |
| `POST` | `/api/crashReporting/handleCrashDumps` | `confirmCrashReporting` | `uploadCrashDumps`, `disableCrashReporting` | Native candidate | 11349 : 6844479 |
| `GET` | `/api/crashReporting/newCrashDumpExists` | `showCrashReporting` | Not recovered | Native candidate | 11349 : 6844746 |
| `POST` | `/api/drafts` | `createDraftsRequest` | `projectLuid`, `doc` | Shared / unknown | 18134 : 8290308 |
| `GET` | `/api/drafts/{draftLuid}` | `getDraftRequest` | Not recovered | Shared / unknown | 18134 : 8290402 |
| `POST` | `/api/drafts/{draftLuid}` | `performDraftSave` | `doc`, `draftVersion` | Shared / unknown | 18134 : 8291289 |
| `POST` | `/api/drafts/{draftLuid}/autosave` | `performDraftAutoSave` | `doc`, `draftVersion` | Shared / unknown | 18134 : 8291474 |
| `GET` | `/api/drafts/{draftLuid}/downloadUrl` | `performDraftDownload` | Not recovered | Shared / unknown | 18134 : 8290533 |
| `POST` | `/api/drafts/{draftLuid}/publish` | `publishDraft` | `draftVersion`, `doc`, `flowGraph`, `svgThumbnail`, `credentialsEmbedMode` | Shared / unknown | 18134 : 8290887 |
| `POST` | `/api/drafts/{draftLuid}/publishAs` | `draftsPublishAs` | `draftVersion`, `doc`, `flowGraph`, `svgThumbnail`, `projectLuid`, `flowName`, `description`, `shouldOverride`, `credentialsEmbedMode` | Shared / unknown | 18134 : 8291102 |
| `POST` | `/api/drafts/{draftLuid}/rename` | `renameDraft` | `name` | Shared / unknown | 18134 : 8290692 |
| `POST` | `/api/drafts/{e}/files` | `uploadSingleFileOrChunk` | Not recovered | Shared / unknown | 22438 : 8662038 |
| `GET` | `/api/extensibility/credentials/{e}` | `getCredentials` | Not recovered | Shared / unknown | 54785 : 8313248 |
| `POST` | `/api/extensibility/credentials/{r}` | `updateConnectionState` | `regular`, `sensitive` | Shared / unknown | 54785 : 8317318 |
| `POST` | `/api/flowOperations` | `retrieveFullDomainForPivot` | `runToSpecifiers`, `prevNodeId`, `localFileName`, `compMode`, `includeFlowMetadata`, `includeExecutionPlans`, `doc`, `filter`, `defaultBinStrategy`, `binStrategies`, `binSelector` | Shared / unknown | 69465 : 5449897 |
| `POST` | `/api/flowOperations/compileFlow` | `runOrCompileFlowRequest` | Not recovered | Shared / unknown | 42005 : 7864132 |
| `POST` | `/api/flowOperations/flows` | `getFlows` | Not recovered | Shared / unknown | 92950 : 7762627 |
| `DELETE` | `/api/flowOperations/{e}` | `handleAbortFlowRuns` | Not recovered | Shared / unknown | 92950 : 7762922 |
| `GET` | `/api/flowOperations/{uuid}` | `runTillFlowFinishes` | Not recovered | Shared / unknown | 166 : 7911670 |
| `POST` | `/api/flows/reportPltMetrics` | `reportPltMetrics` | Not recovered | Shared / unknown | 41013 : 8293006 |
| `GET` | `/api/flows/search` | `getMatchingFlowOrNull` | Not recovered | Shared / unknown | 14593 : 8293896 |
| `GET` | `/api/flows/versioning` | `doLoadFile` | Not recovered | Native candidate | 13097 : 7903332 |
| `POST` | `/api/flows/versioning` | `saveMaestroDocumentToFile` | `maestroDocument`, `sourceFilePath`, `shouldSwitchToDestFile`, `svgThumbnail`, `encodedFlowImage` | Native candidate | 13097 : 7903871 |
| `POST` | `/api/flows/versioning/downgrade` | `getMaestroDocumentToPublish` | `loomDoc`, `displaySettings`, `metadata`, `svgThumbnail` | Shared / unknown | 49602 : 8469547 |
| `POST` | `/api/flows/versioning/forceDowngrade` | `getMaestroDocumentToPublish` | Not recovered | Shared / unknown | 49602 : 8469985 |
| `POST` | `/api/flows/versioning/incompatibleNodeIdsAndFeatureNames` | `getIncompatibleNodes` | Not recovered | Shared / unknown | 69465 : 5657986 |
| `POST` | `/api/flows/versioning/minimumSoftwareVersion` | `handleRequestRefreshDocVersion` | `loomDoc` | Shared / unknown | 98738 : 7882172 |
| `POST` | `/api/flows/versioning/softwareVersionCompatibility` | `validateDocCompatibleWithSoftwareVersion` | Not recovered | Shared / unknown | 49602 : 8470732 |
| `POST` | `/api/flows/versioning/softwareVersionCompatibleFeatures` | `getCompatibleFeatureSet` | Not recovered | Shared / unknown | 54273 : 8482110 |
| `GET` | `/api/flows/{flowLuid}/associatedDraft` | `getAssociatedDraft` | Not recovered | Shared / unknown | 83236 : 8292312 |
| `GET` | `/api/flows/{flowLuid}/connectionsEmbeddingMetadata` | `refreshPublishFlowConnectionsMetadata` | Not recovered | Shared / unknown | 72329 : 6826117 |
| `GET` | `/api/flows/{flowLuid}/draft` | `getMaestroDocumentToInsertWeb` | Not recovered | Shared / unknown | 49602 : 8473731 |
| `PUT` | `/api/flows/{flowLuid}/setConnectionEmbeddingMode` | `handleSetConnectionsEmbeddingMetadata` | `flowLuid`, `embeddingModeChoice` | Shared / unknown | 3160 : 7574460 |
| `GET` | `/api/functions` | `handleRequestExpressionFunctions` | Not recovered | Shared / unknown | 858 : 7886685 |
| `POST` | `/api/galleryConnector/getTacoFile/{galleryConnectorId}` | `downloadGalleryConnector` | `tacoFileName` | Shared / unknown | 80291 : 6497737 |
| `POST` | `/api/inputUnion/matches` | `requestInputUnionMatches` | `node`, `connectionAttrs`, `avoidNewSelection`, `parameterScope` | Shared / unknown | 40058 : 7743517 |
| `GET` | `/api/licensing/licenses` | `anonymous` | Not recovered | Native candidate | 39638 : 8015640 |
| `DELETE` | `/api/licensing/licenses/{productKey}` | `anonymous` | Not recovered | Native candidate | 39638 : 8015702 |
| `POST` | `/api/loomDocValidation` | `issueFlowMetadataRequest` | `filePath`, `loomDoc`, `validateOutputOverwriteStatus`, `outputNodesToValidate`, `parameterOverrides` | Shared / unknown | 66117 : 7883916 |
| `GET` | `/api/mruFlows` | `issueGetMruFlowsListRequest` | Not recovered | Native candidate | 91374 : 7932913 |
| `POST` | `/api/mruFlows` | `issuePersistMruFlowsListRequest` | Not recovered | Native candidate | 91374 : 7932739 |
| `POST` | `/api/nodes/load` | `loadInputNodeWithSpinner` | `parameterScope`, `baseConnectionId`, `node`, `connectionAttrs`, `avoidNewSelection`, `localFlowFilePath` | Shared / unknown | 40058 : 7740367 |
| `POST` | `/api/nodeValidation` | `issueNodeValidationRequest` | `filePath`, `nodePath`, `loomDoc` | Shared / unknown | 79248 : 7925006 |
| `POST` | `/api/oauth/authenticate` | `callAuthenticate` | `connectionClass`, `connectionAttrs`, `shouldReturnAccessToken` | Shared / unknown | 79039 : 6539373 |
| `DELETE` | `/api/oauth/cancelAuthenticationDesktop` | `callCancelAuthenticationDesktop` | Not recovered | Explicit Desktop | 79039 : 6539460 |
| `GET` | `/api/oauth/listOAuthCredentialsDesktop` | `getServerSavedCredentials` | Not recovered | Explicit Desktop | 49602 : 8471187 |
| `GET` | `/api/predictions/salesforce/connection` | `connectSalesforcePredictionHelper` | Not recovered | Shared / unknown | 58617 : 8006587 |
| `POST` | `/api/predictions/salesforce/connection/signin` | `signin` | Not recovered | Shared / unknown | 58617 : 8006314 |
| `POST` | `/api/predictions/salesforce/connection/signin/cancel` | `cancelSalesforceAuth` | Not recovered | Shared / unknown | 58617 : 8007836 |
| `POST` | `/api/predictions/salesforce/connection/signout` | `SalesforcePredictionOps_signoutSalesforce` | Not recovered | Shared / unknown | 58617 : 8007681 |
| `GET` | `/api/predictions/salesforce/definitions` | `requestSalesforcePredictionDefinitions` | Not recovered | Shared / unknown | 58617 : 8005850 |
| `POST` | `/api/predictions/salesforce/definitions` | `callDefinitionsV2` | Not recovered | Shared / unknown | 58617 : 8003429 |
| `GET` | `/api/predictions/salesforce/definitions/{predictionDefinition}` | `requestSalesforcePredictionDefinitions` | Not recovered | Shared / unknown | 58617 : 8006101 |
| `POST` | `/api/predictions/salesforce/definitions/{predictionDefinition}` | `requestSalesforcePredictionDefinitionsV2` | Not recovered | Shared / unknown | 58617 : 8005464 |
| `GET` | `/api/prepPerfRecording/startPerfRecording` | `handleStartPerfRecordingAction` | Not recovered | Native candidate | 69465 : 5472991 |
| `POST` | `/api/prepPerfRecording/stopPerfRecording` | `handleStopPerfRecordingAction` | Not recovered | Native candidate | 69465 : 5473351 |
| `GET` | `/api/projects/default` | `getDefaultProject` | Not recovered | Shared / unknown | 14593 : 8293604 |
| `GET` | `/api/projects/id/{projectId}` | `getProjectById` | Not recovered | Shared / unknown | 14593 : 8293519 |
| `POST` | `/api/salesforce/crma/datasets/{folderId}` | `getAllDatasetsHandler` | `connectionId`, `attributes` | Shared / unknown | 69465 : 5476475 |
| `POST` | `/api/salesforce/crma/folders` | `getAllFolders` | `connectionId`, `attributes` | Shared / unknown | 69465 : 5475889 |
| `GET` | `/api/startupTimings` | `startupTimingsSaga` | Not recovered | Shared / unknown | 21286 : 8376927 |
| `POST` | `/api/tableauGPTResource/copilot` | `completeChat` | Not recovered | Shared / unknown | 94548 : 6726234 |
| `POST` | `/api/tableauGPTResource/copilot/sendFeedback` | `handleUserFeedbackRequest` | Not recovered | Shared / unknown | 94548 : 6724734 |
| `POST` | `/api/telemetry/emitEndeavourTelemetry` | `postEndeavourTelemetry` | Not recovered | Shared / unknown | 53361 : 8504116 |
| `POST` | `/api/telemetry/emitTelemetry` | `postTelemetry` | `eventType`, `payload` | Shared / unknown | 92018 : 8492567 |
| `POST` | `/api/user/updateShowPrepConductorAwareness` | `disablePrepConductorAwarenessMessagingWeb` | `enabled` | Shared / unknown | 55657 : 8310248 |
| `GET` | `/api/vizportalApi/checkCompatibility` | `checkServerCompatibility` | Not recovered | Shared / unknown | 49602 : 8469181 |
| `GET` | `/api/vizportalApi/detailedDatasources` | `getDatasources` | Not recovered | Shared / unknown | 8381 : 8484930 |
| `GET` | `/api/vizportalApi/downloadFlow/{e}` | `getMaestroDocumentToInsertDesktop` | Not recovered | Explicit Desktop | 49602 : 8473228 |
| `GET` | `/api/vizportalApi/flow/{e}/permissions/write` | `userHasCurrentFlowOverwritePermissions` | Not recovered | Shared / unknown | 15388 : 8681743 |
| `GET` | `/api/vizportalApi/flows` | `getFlows` | Not recovered | Shared / unknown | 54273 : 8479815 |
| `GET` | `/api/vizportalApi/getRemoteServerSettings` | `getRemoteServerSettings` | Not recovered | Shared / unknown | 49602 : 8470817 |
| `GET` | `/api/vizportalApi/getServerProductVersion` | `getServerProductVersion` | Not recovered | Shared / unknown | 8381 : 8484676 |
| `GET` | `/api/vizportalApi/isSignedIn` | `anonymous` | Not recovered | Shared / unknown | 3160 : 7564795 |
| `GET` | `/api/vizportalApi/prepConductorSoftwareVersion` | `getPrepConductorMaestroSoftwareVersion` | Not recovered | Shared / unknown | 54273 : 8482338 |
| `GET` | `/api/vizportalApi/project/{e}/ancestors` | `getProjectAncestors` | Not recovered | Shared / unknown | 6975 : 6373422 |
| `GET` | `/api/vizportalApi/projectsAndFlows` | `getDestinationProjects` | Not recovered | Shared / unknown | 14593 : 8293780 |
| `POST` | `/api/vizportalApi/publishFlow` | `publishFlow` | `projectLuid`, `flowName`, `flowDescription`, `flowTags`, `selectedPermission`, `includeExternalFiles`, `maestroDoc`, `encodedFlowGraphImage`, `svgThumbnail`, `connectionAuthenticationInfo`, `fileConnectionMap`, `serverConnectionMap` | Shared / unknown | 49602 : 8467777 |
| `POST` | `/api/vizportalApi/publishFlowPreCheck` | `doFlowPublishPrecheck` | `loomDoc` | Shared / unknown | 49602 : 8470882 |
| `POST` | `/api/vizportalApi/setCredentials` | `storeAuthInfoFromSetCredentialsRequest` | `workgroupSessionId`, `serverHostUrl`, `xsrfToken` | Shared / unknown | 49602 : 8451792 |
| `POST` | `/api/vizportalApi/signOut` | `signOutOfTableauServer` | Not recovered | Shared / unknown | 49602 : 8450549 |
| `GET` | `/api/vizportalApi/tableauServerInfo` | `doGetTableauServerInfoAndAttemptAutoSignIn` | Not recovered | Shared / unknown | 79248 : 7919405 |
| `GET` | `/api/vizportalApi/trials` | `handleLoadTableauAITrial` | Not recovered | Shared / unknown | 94548 : 6723817 |
| `POST` | `api/querycache/refresh` | `doRefreshQueryCache` | Not recovered | Shared / unknown | 46395 : 7753718 |

</details>

#### Prep unresolved literals and prefixes

These are recorded to preserve discovery leads, not counted as established routes. Some are prefixes used to build routes already in the canonical table. Other analyses can establish a method independently—for example, the browser's GraphQL transport below—but this Prep literal evidence alone cannot.

<details>
<summary>24 unresolved candidates</summary>

| Literal / partial template | Source operation | Module : offset |
| --- | --- | --- |
| `/api/autosave/` | `constant` | 4716 : 7876518 |
| `/api/batches` | `constant` | 77281 : 8304379 |
| `/api/connections` | `constant` | 79039 : 6538915 |
| `/api/connections/{e}/listFields` | `handleOutputColumnsRequested` | 69465 : 5675956 |
| `/api/crashReporting` | `constant` | 11349 : 6844415 |
| `/api/dataCatalogApi` | `constant` | 382 : 3680475 |
| `/api/exp/metadata/graphql` | `constant` | 382 : 3680545 |
| `/api/extensibility/credentials` | `constant` | 54785 : 8313155 |
| `/api/flows` | `constant` | 41013 : 8292560 |
| `/api/flows/versioning/downgrade?softwareVersion=` | `constant` | 49602 : 8441992 |
| `/api/flows/versioning/forceDowngrade?softwareVersion=` | `constant` | 49602 : 8442046 |
| `/api/flows/versioning/incompatibleNodeIdsAndFeatureNames?softwareVersion=` | `getIncompatibleNodes` | 69465 : 5657861 |
| `/api/flows/versioning/softwareVersionCompatibility?softwareVersion=` | `constant` | 49602 : 8442105 |
| `/api/flows/versioning/softwareVersionCompatibleFeatures?softwareVersion=` | `constant` | 54273 : 8478832 |
| `/api/oauth` | `constant` | 79039 : 6538936 |
| `/api/prepPerfRecording` | `constant` | 69465 : 5472843 |
| `/api/projects` | `constant` | 14593 : 8293372 |
| `/api/salesforce/crma/datasets/{e}{optionalQuery}` | `constant` | 69465 : 5476253 |
| `/api/salesforce/crma/folders` | `constant` | 69465 : 5475244 |
| `/api/tableauGPTResource` | `constant` | 94548 : 6723596 |
| `/api/vizportalApi/checkCompatibility?serverHost=` | `constant` | 49602 : 8442423 |
| `/api/vizportalApi/downloadFlow` | `constant` | 49602 : 8442265 |
| `/api/vizportalApi/projectDatasources` | `constant` | 8381 : 8484264 |
| `/api/vizportalApi/projects` | `constant` | 8381 : 8484233 |

</details>

### Additional browser HTTP routes

The following **22 HTTP method/path pairs** were recovered from direct transport calls, URL builders, form submissions and an Apollo HTTP link. They were not invoked for this inventory. Symbolic path variables such as `{e}`/`{t}` retain minified argument names and need a verified caller/schema before use. Omnibox's REST/search calls prepend a configurable `apiHost`; its value must be checked in the active application rather than assuming every configured host is this pod. Hard-coded API versions here describe the client, not the pod's maximum REST version.

The VizPortal `TAG` transport (module `893645`) prepends `/services/` and provides GET/POST/PUT/PATCH/DELETE. Form routes use their own upload or HTML-form contracts; do not send the VizPortal JSON-RPC envelope to them. Old lens/admin routes and analytics-assistant model configuration remain subject to retirement, deployment and feature flags. Personalization refresh is a write despite its search-related namespace. No upload, PKCE, model configuration or permissions operation was tested.

| Method | Path pattern | Observed query keys | Observed body keys | First-party source; module : offset |
| --- | --- | --- | --- | --- |
| `GET` | `/api/3.16/sites/{e}/users/{t}` | Not recovered | Not recovered | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); 19 : 59589 |
| `GET` | `/api/3.16/sites/{e}/workbooks/{t}` | Not recovered | Not recovered | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); 19 : 59206 |
| `GET` | `/api/3.9/sites/{dynamic}/workbookdrafts` | Not recovered | Not recovered | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); 19 : 56589 |
| `POST` | `/api/exp/metadata/graphql` | Not recovered | `query`, `variables`, `operationName`, `extensions` | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); 575 : 1855873 |
| `POST` | `/content-exploration/analytics-assistant/models` | Not recovered | `provider`, `parameters` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 131696 : 5223536 |
| `POST` | `/content-exploration/analytics-assistant/test-models` | Not recovered | `provider`, `usage`, `modelName`, `parameters` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 131696 : 5225486 |
| `GET` | `/content-exploration/content` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 554065 : 6909714 |
| `GET` | `/content-exploration/facets` | `facet`, `terms`, `filter` | Not recovered | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); 372 : 1591608 |
| `POST` | `/content-exploration/personalization/refresh` | Not recovered | Not recovered | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); 19 : 58134 |
| `GET` | `/content-exploration/search` | `page`, `limit`, `includeDiagnostics`, `terms`, `filter`, `order_by`, `fields`, `template` | Not recovered | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); 372 : 1590350 |
| `GET` | `/content-exploration/suggestions` | Not recovered | Not recovered | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); 19 : 53544 |
| `POST` | `/services/internal-lens/lenses` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 381212 : 3146095 |
| `GET` | `/services/monolith-lens/lenses/permissions` | `lensId` | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 381212 : 3145363 |
| `PATCH` | `/services/monolith-lens/lenses/{n}` | Not recovered | `lens` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 381212 : 3145724 |
| `PATCH` | `/services/semantic-model/data-roles/{e}` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 928645 : 2094135 |
| `GET` | `/services/semantic-model/data-roles/{e}/value-concepts` | `next_page_token`, `page_size` | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 48112 : 2093699 |
| `PUT` | `/services/semantic-model/data-roles/{e}/value-concepts` | Not recovered | `value_concepts` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 165823 : 2094389 |
| `POST` | `/vizportal/api/clientxml/auth/pkce` | Not recovered | `authorization_code`, `code_verifier` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 240339 : 3534446 |
| `POST` | `/vizportal/api/rest/v1/createOrUpdateSAMLConfiguration` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 679607 : 4152331 |
| `POST` | `/vizportal/api/rest/v1/updateIdentityProvider` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 679607 : 4150976 |
| `POST` | `/vizportal/api/rest/v1/updateSiteLogo` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 673410 : 5151254 |
| `POST` | `/vizportal/api/rest/v1/updateUserImage` | Not recovered | Not recovered | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 626457 : 8309219 |

Additional caller behavior not fully expressed by the table's keys: `/content-exploration/content` constructs administrative search parameters including sorting/pagination and `admin=true`; suggestions build a query string from caller input. Exact defaults and permission filtering need runtime confirmation. A `Not recovered` body can still be mandatory or multipart. Do not infer a no-argument API.

#### Browser GraphQL query inventory

The source configures **`POST /api/exp/metadata/graphql`**, distinct from the supported public **`POST /api/metadata/graphql`**. In the [search microfrontend](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0), module `575`, offset `1855873`, configures the URI and same-origin credentials/XSRF; module `278`, offset `1307082`, supplies Apollo's default POST transport. This proves source intent, not account execution or schema equivalence. Public Metadata documentation does not guarantee access to this experimental route.

The bundle contains **302 distinct named compiled GraphQL query operations**. These are operation templates, not 302 HTTP endpoints. All recovered `OperationDefinition` entries were queries; that does not prove the backend has no mutations. Variables and top-level selection names are recorded without nested selection sets or types. The bundle includes queries for Catalog database/table/column lineage, workbooks, datasources, flows, virtual connections, warnings and certification. Bounded listings and targeted datasource lineage, column metadata and SQL-text metadata were subsequently probed, as recorded above; complete visibility, license entitlement and full schema remain unestablished.

<details>
<summary>302 named browser GraphQL queries</summary>

| Query operation name | Variables observed | Root fields observed | Source; module : offset |
| --- | --- | --- | --- |
| `CatalogSelectorDropdownCounts` | `textSearch`, `hasActiveWarning`, `isCertified` | `databasesConnection`, `databaseTablesConnection` | `content-search.js`; 1008 : 3545482 |
| `ColumnDetails` | `columnId` | `columns` | `content-search.js`; 1008 : 3547663 |
| `ColumnFields` | `columnId`, `first`, `offset` | `columns` | `content-search.js`; 1008 : 3554271 |
| `ColumnFlows` | `columnId`, `first`, `offset` | `columns` | `content-search.js`; 1008 : 3557428 |
| `ColumnLineageLabels` | `id` | `columns` | `content-search.js`; 1008 : 4420872 |
| `ColumnsReferencingField` | `fieldId`, `first`, `offset` | `fields` | `content-search.js`; 1008 : 3559839 |
| `ConnectToDatabases` | `databaseFilterText`, `first`, `offset`, `connectionTypeFilterText`, `hasActiveWarningFilter`, `isCertifiedFilter`, `orderBy` | `databasesConnection`, `databasesConnection` | `content-search.js`; 1008 : 3566231 |
| `ConnectToDatabasesConnectionParams` | `databaseId` | `databasesConnection` | `content-search.js`; 1008 : 3562686 |
| `ConnectToDatabasesDescription` | `databaseId` | `databasesConnection` | `content-search.js`; 1008 : 3565185 |
| `ConnectToDatabasesTotalCount` | `connectionTypeFilterText`, `databaseFilterText`, `hasActiveWarningFilter`, `isCertifiedFilter` | `databasesConnection` | `content-search.js`; 1008 : 3576809 |
| `ConnectToTables` | `first`, `offset`, `tableFilterText`, `connectionTypeFilterText`, `hasActiveWarningFilter`, `isCertifiedFilter`, `orderBy` | `databaseTablesConnection`, `databaseTablesConnection`, `databaseTablesConnection` | `content-search.js`; 1008 : 3583829 |
| `ConnectToTablesConnectionParams` | `tableId` | `tablesConnection` | `content-search.js`; 1008 : 3578700 |
| `ConnectToTablesDescription` | `tableId` | `tablesConnection` | `content-search.js`; 1008 : 3582227 |
| `ConnectToTablesTotalCount` | `tableFilterText`, `connectionTypeFilterText`, `hasActiveWarningFilter`, `isCertifiedFilter` | `databaseTablesConnection` | `content-search.js`; 1008 : 3596766 |
| `Database` | `databaseId` | `databases` | `content-search.js`; 1008 : 3790851 |
| `DatabaseDownstreamDashboards` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3625157 |
| `DatabaseDownstreamDashboardsFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3621813 |
| `DatabaseDownstreamDatabases` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3639260 |
| `DatabaseDownstreamDatabasesFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3628023 |
| `DatabaseDownstreamDatasources` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3654016 |
| `DatabaseDownstreamDatasourcesFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3650022 |
| `DatabaseDownstreamFlows` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3660755 |
| `DatabaseDownstreamFlowsFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3657527 |
| `DatabaseDownstreamLenses` | `id`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3666853 |
| `DatabaseDownstreamLensesFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3663507 |
| `DatabaseDownstreamMetricDefinitions` | `databaseId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `databases` | `content-search.js`; 1008 : 3672943 |
| `DatabaseDownstreamMetricDefinitionsFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `databases` | `content-search.js`; 1008 : 3669717 |
| `DatabaseDownstreamMetrics` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3679326 |
| `DatabaseDownstreamMetricsFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3675682 |
| `DatabaseDownstreamOwnerIds` | `databaseId`, `first`, `offset` | `databases` | `content-search.js`; 1008 : 3684888 |
| `DatabaseDownstreamOwnerIdsFilteredByTable` | `databaseId`, `tableId`, `first`, `offset` | `databases` | `content-search.js`; 1008 : 3682494 |
| `DatabaseDownstreamOwners` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3690461 |
| `DatabaseDownstreamOwnersFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3686803 |
| `DatabaseDownstreamSheets` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3696852 |
| `DatabaseDownstreamSheetsFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3693536 |
| `DatabaseDownstreamTables` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3713273 |
| `DatabaseDownstreamTablesFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3699691 |
| `DatabaseDownstreamVirtualConnections` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3762774 |
| `DatabaseDownstreamVirtualConnectionsFilteredByTable` | `databseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3753797 |
| `DatabaseDownstreamVirtualConnectionTables` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3740337 |
| `DatabaseDownstreamVirtualConnectionTablesFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3726395 |
| `DatabaseDownstreamWorkbooks` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3774683 |
| `DatabaseDownstreamWorkbooksFilteredByTable` | `databaseId`, `tableId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3771267 |
| `DatabaseLineageCounts` | `databaseId`, `pulseInDataCatalogEnabled` | `databases` | `content-search.js`; 1008 : 3786217 |
| `DatabaseLineageCountsFilteredByTable` | `databaseId`, `tableId`, `pulseInDataCatalogEnabled` | `databases` | `content-search.js`; 1008 : 3777616 |
| `DatabaseLineageLabels` | `luid` | `databases` | `content-search.js`; 1008 : 4395710 |
| `DatabaseQueryWithCertifications` | `databaseId` | `databases` | `content-search.js`; 1008 : 3798784 |
| `Databases` | `first`, `offset`, `textSearch`, `orderBy`, `hasActiveWarning`, `isCertified` | `databasesConnection`, `databasesConnection`, `databasesConnection` | `content-search.js`; 1008 : 3908509 |
| `DatabasesByIds` | `first`, `offset`, `databaseIds` | `databasesConnection` | `content-search.js`; 1008 : 3920870 |
| `DatabasesByTag` | `tagName`, `first`, `offset`, `textSearch`, `orderBy`, `hasActiveWarning`, `isCertified` | `tags` | `content-search.js`; 1008 : 3895667 |
| `DatabaseTable` | `tableId` | `databaseTables` | `content-search.js`; 1008 : 3810576 |
| `DatabaseTableLineageLabels` | `luid`, `excludeInherited` | `databaseTables` | `content-search.js`; 1008 : 4400184 |
| `DatabaseTablesById` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3822516 |
| `DatabaseUpstreamDatabases` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3846272 |
| `DatabaseUpstreamDatabasesFilteredByTable` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 3835531 |
| `DatabaseUpstreamDatasources` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3860526 |
| `DatabaseUpstreamDatasourcesFilteredByTable` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 3857024 |
| `DatabaseUpstreamFlows` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3866767 |
| `DatabaseUpstreamFlowsFilteredByTable` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 3864031 |
| `DatabaseUpstreamTables` | `databaseId`, `first`, `offset`, `orderBy` | `databases` | `content-search.js`; 1008 : 3882597 |
| `DatabaseUpstreamTablesFilteredByTable` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 3869513 |
| `DataQualityWarningsInWebAuthoring` | `workbookIds`, `flowIds`, `publishedDatasourceIds`, `databaseServerIds`, `databaseTableIds` | `databaseServersConnection`, `databaseTablesConnection`, `flowsConnection`, `publishedDatasourcesConnection`, `workbooksConnection` | `content-search.js`; 1008 : 3609851 |
| `Datasource` | `vizportalUrlId` | `publishedDatasources` | `content-search.js`; 1008 : 4016289 |
| `DatasourceDownstreamDashboards` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3922820 |
| `DatasourceDownstreamDatabases` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3925710 |
| `DatasourceDownstreamDatasources` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3936470 |
| `DatasourceDownstreamFlows` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3940005 |
| `DatasourceDownstreamLenses` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3945782 |
| `DatasourceDownstreamLensesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 3942796 |
| `DatasourceDownstreamMetricDefinitions` | `vizportalUrlId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `publishedDatasources` | `content-search.js`; 1008 : 3948686 |
| `DatasourceDownstreamMetrics` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3951449 |
| `DatasourceDownstreamOwnerIds` | `datasourceVizportalUrlId`, `first`, `offset` | `publishedDatasources` | `content-search.js`; 1008 : 3954641 |
| `DatasourceDownstreamOwners` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3956600 |
| `DatasourceDownstreamSheets` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3959699 |
| `DatasourceDownstreamTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3962562 |
| `DatasourceDownstreamWorkbooks` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3978540 |
| `DatasourceDownstreamWorkbooksFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 3975709 |
| `DatasourceFieldsById` | `vizportalUrlId`, `first`, `offset`, `orderBy`, `searchText` | `publishedDatasources` | `content-search.js`; 1008 : 3981494 |
| `DatasourceFieldsWithInheritanceById` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 3994547 |
| `DatasourceLineageCounts` | `vizportalUrlId`, `pulseInDataCatalogEnabled` | `publishedDatasources` | `content-search.js`; 1008 : 4011411 |
| `DatasourceLineageCountsFilteredByField` | `vizportalUrlId`, `selectedFieldId`, `pulseInDataCatalogEnabled` | `publishedDatasources` | `content-search.js`; 1008 : 4002554 |
| `DatasourceUpstreamDatabases` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 4017237 |
| `DatasourceUpstreamDatasources` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 4027935 |
| `DatasourceUpstreamFlows` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 4031464 |
| `DatasourceUpstreamTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 4034234 |
| `DatasourceUpstreamVirtualConnections` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 4060842 |
| `DatasourceUpstreamVirtualConnectionTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `publishedDatasources` | `content-search.js`; 1008 : 4047368 |
| `DownstreamDashboardsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4077842 |
| `DownstreamDatabasesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4080820 |
| `DownstreamDatasourcesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4091694 |
| `DownstreamFlowsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4095317 |
| `DownstreamMetricDefinitionsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `fieldsConnection` | `content-search.js`; 1008 : 4098192 |
| `DownstreamMetricsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4101043 |
| `DownstreamOwnerIdsFilteredByField` | `fieldId`, `first`, `offset` | `fields` | `content-search.js`; 1008 : 4104323 |
| `DownstreamOwnersFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4106228 |
| `DownstreamSheetsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4109415 |
| `DownstreamTablesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4112366 |
| `DownstreamWorkbooksFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4125586 |
| `EmbeddedDatasourceLineageLabels` | `id` | `embeddedDatasources` | `content-search.js`; 1008 : 4437084 |
| `FieldDetails` | `fieldId` | `fields` | `content-search.js`; 1008 : 4128615 |
| `FieldLineageLabels` | `id` | `fields` | `content-search.js`; 1008 : 4451701 |
| `FieldsReferencedByField` | `fieldId`, `first`, `offset` | `fields` | `content-search.js`; 1008 : 4137857 |
| `Flow` | `flowVizportalUrlId` | `flows` | `content-search.js`; 1008 : 4284859 |
| `FlowColumnFieldLineageLabels` | `id` | `flowColumnOutputFields` | `content-search.js`; 1008 : 4456548 |
| `FlowCustomSql` | `vizportalUrlId`, `selectedOutputStepId` | `flows` | `content-search.js`; 1008 : 3605123 |
| `FlowDownstreamDashboards` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4144798 |
| `FlowDownstreamDashboardsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4141276 |
| `FlowDownstreamDatabases` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4159109 |
| `FlowDownstreamDatabasesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4147694 |
| `FlowDownstreamDatasources` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4174073 |
| `FlowDownstreamDatasourcesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4169901 |
| `FlowDownstreamFlows` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4181020 |
| `FlowDownstreamFlowsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4177614 |
| `FlowDownstreamLenses` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4187318 |
| `FlowDownstreamLensesFilteredByFlowOutputField` | `vizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4183802 |
| `FlowDownstreamMetricDefinitions` | `flowVizportalUrlId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `flows` | `content-search.js`; 1008 : 4193624 |
| `FlowDownstreamMetricDefinitionsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `flows` | `content-search.js`; 1008 : 4190220 |
| `FlowDownstreamMetrics` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4200215 |
| `FlowDownstreamMetricsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4196393 |
| `FlowDownstreamOwnerIds` | `flowVizportalUrlId`, `first`, `offset` | `flows` | `content-search.js`; 1008 : 4205879 |
| `FlowDownstreamOwnerIdsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset` | `flows` | `content-search.js`; 1008 : 4203413 |
| `FlowDownstreamOwners` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4211554 |
| `FlowDownstreamOwnersFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4207824 |
| `FlowDownstreamSheets` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4218153 |
| `FlowDownstreamSheetsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4214659 |
| `FlowDownstreamTables` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4234782 |
| `FlowDownstreamTablesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4221022 |
| `FlowDownstreamWorkbooks` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4251514 |
| `FlowDownstreamWorkbooksFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4247920 |
| `FlowFieldDetails` | `flowOutputStepId`, `flowFieldId` | `flowOutputSteps` | `content-search.js`; 1008 : 4254451 |
| `FlowFieldLineageLabels` | `id` | `flowFieldOutputFields` | `content-search.js`; 1008 : 4461952 |
| `FlowFieldsById` | `flowVizportalUrlId`, `selectedOutputStepId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4257609 |
| `FlowLineageCounts` | `flowVizportalUrlId`, `pulseInDataCatalogEnabled` | `flows` | `content-search.js`; 1008 : 4280436 |
| `FlowLineageCountsFilteredByField` | `flowVizportalUrlId`, `outputStepId`, `selectedFieldId`, `pulseInDataCatalogEnabled` | `flows` | `content-search.js`; 1008 : 4271536 |
| `FlowLineageLabels` | `luid`, `excludeInherited` | `flows` | `content-search.js`; 1008 : 4425776 |
| `FlowUpstreamDatabases` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4299054 |
| `FlowUpstreamDatabasesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4287649 |
| `FlowUpstreamDatasources` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4314002 |
| `FlowUpstreamDatasourcesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4309836 |
| `FlowUpstreamFlows` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4320937 |
| `FlowUpstreamFlowsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4317537 |
| `FlowUpstreamTables` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4337461 |
| `FlowUpstreamTablesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4323713 |
| `FlowUpstreamVirtualConnections` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4387246 |
| `FlowUpstreamVirtualConnectionsFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4378123 |
| `FlowUpstreamVirtualConnectionTables` | `flowVizportalUrlId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4364677 |
| `FlowUpstreamVirtualConnectionTablesFilteredByFlowOutputField` | `flowVizportalUrlId`, `selectedFlowOutputFieldId`, `first`, `offset`, `orderBy` | `flows` | `content-search.js`; 1008 : 4350601 |
| `LabelValueDeleteCounts` | `labelValueName` | `dataQualityWarningsConnection`, `genericLabelsConnection` | `content-search.js`; 1008 : 4471442 |
| `Lens` | `vizportalUrlId` | `lenses` | `content-search.js`; 1008 : 4505524 |
| `LensDownstreamDashboards` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4472637 |
| `LensDownstreamMetrics` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4475499 |
| `LensDownstreamOwnerIds` | `vizportalUrlId`, `first`, `offset` | `lenses` | `content-search.js`; 1008 : 4478665 |
| `LensDownstreamOwners` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4480578 |
| `LensDownstreamWorkbooks` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4483654 |
| `LensFieldDetails` | `lensFieldId` | `lensFields` | `content-search.js`; 1008 : 4486584 |
| `LensFieldsById` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4496350 |
| `LensLineageCounts` | `vizportalUrlId` | `lenses` | `content-search.js`; 1008 : 4502661 |
| `LensUpstreamDatabases` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4506446 |
| `LensUpstreamDatasources` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4517196 |
| `LensUpstreamFlows` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4520699 |
| `LensUpstreamTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4523443 |
| `LensUpstreamVirtualConnections` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4549938 |
| `LensUpstreamVirtualConnectionTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `lenses` | `content-search.js`; 1008 : 4536490 |
| `MetricLineageLabels` | `luid` | `metrics` | `content-search.js`; 1008 : 4466931 |
| `PublishedDatasourceCustomSql` | `vizportalUrlId` | `publishedDatasources` | `content-search.js`; 1008 : 3601235 |
| `PublishedDatasourceLineageLabels` | `luid`, `excludeInherited` | `publishedDatasources` | `content-search.js`; 1008 : 4431603 |
| `PublishedDSDescriptionInheritanceForWebAuth` | `luid` | `publishedDatasources` | `content-search.js`; 1008 : 4070440 |
| `PublishedDSFieldCount` | `luid` | `publishedDatasources` | `content-search.js`; 1008 : 4069343 |
| `PublishedWBDescriptionInheritanceForWebAuthQueryGql` | `vizportalUrlId`, `graphqlTableIds` | `workbooks` | `content-search.js`; 1008 : 4073862 |
| `PublishedWBFieldCount` | `vizportalUrlId` | `workbooks` | `content-search.js`; 1008 : 4072571 |
| `Site` | Not recovered | `tableauSites` | `content-search.js`; 1008 : 4558717 |
| `Table` | `tableId` | `tables` | `content-search.js`; 1008 : 4733593 |
| `TableColumnsById` | `tableId`, `first`, `offset`, `orderBy` | `tablesConnection` | `content-search.js`; 1008 : 4559098 |
| `TableDownstreamDashboards` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4570762 |
| `TableDownstreamDashboardsFilteredByColumn` | `columnId`, `first`, `offset`, `orderBy` | `columns` | `content-search.js`; 1008 : 4567906 |
| `TableDownstreamDatabases` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4584840 |
| `TableDownstreamDatabasesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4573614 |
| `TableDownstreamFlows` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4598799 |
| `TableDownstreamFlowsFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4595582 |
| `TableDownstreamLenses` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4604872 |
| `TableDownstreamLensesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4601537 |
| `TableDownstreamMetricDefinitions` | `tableId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `databaseTables` | `content-search.js`; 1008 : 4610476 |
| `TableDownstreamMetricDefinitionsFilteredByColumn` | `columnId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `columns` | `content-search.js`; 1008 : 4607738 |
| `TableDownstreamMetrics` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4616365 |
| `TableDownstreamMetricsFilteredByColumn` | `columnId`, `first`, `offset`, `orderBy` | `columns` | `content-search.js`; 1008 : 4613209 |
| `TableDownstreamOwnerIds` | `tableId`, `first`, `offset` | `tables` | `content-search.js`; 1008 : 4621425 |
| `TableDownstreamOwnerIdsFilteredByColumn` | `columnId`, `first`, `offset` | `columns` | `content-search.js`; 1008 : 4619519 |
| `TableDownstreamOwners` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4626390 |
| `TableDownstreamOwnersFilteredByColumn` | `columnId`, `first`, `offset`, `orderBy` | `columns` | `content-search.js`; 1008 : 4623326 |
| `TableDownstreamPublishedDatasources` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4632989 |
| `TableDownstreamPublishedDatasourcesFilteredByColumn` | `columnId`, `first`, `offset`, `orderBy` | `columns` | `content-search.js`; 1008 : 4629465 |
| `TableDownstreamSheets` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4639324 |
| `TableDownstreamSheetsFilteredByColumn` | `columnId`, `first`, `offset`, `orderBy` | `columns` | `content-search.js`; 1008 : 4636496 |
| `TableDownstreamTables` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4655720 |
| `TableDownstreamTablesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4642149 |
| `TableDownstreamVirtualConnections` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4705081 |
| `TableDownstreamVirtualConnectionsFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4696137 |
| `TableDownstreamVirtualConnectionTables` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4682725 |
| `TableDownstreamVirtualConnectionTablesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4668828 |
| `TableDownstreamWorkbooks` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4716941 |
| `TableDownstreamWorkbooksFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4713536 |
| `TableLineageCounts` | `tableId`, `pulseInDataCatalogEnabled` | `tables` | `content-search.js`; 1008 : 4728735 |
| `TableLineageCountsFilteredByColumn` | `tableId`, `columnId`, `pulseInDataCatalogEnabled` | `tables` | `content-search.js`; 1008 : 4719860 |
| `Tables` | `first`, `offset`, `textSearch`, `orderBy`, `hasActiveWarning`, `isCertified` | `databaseTablesConnection`, `databaseTablesConnection`, `databaseTablesConnection` | `content-search.js`; 1008 : 4819863 |
| `TablesByTag` | `tagName`, `first`, `offset`, `textSearch`, `orderBy`, `hasActiveWarning`, `isCertified` | `tags` | `content-search.js`; 1008 : 4804332 |
| `TableUpstreamDatabases` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4753569 |
| `TableUpstreamDatabasesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4742353 |
| `TableUpstreamDatasources` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4768284 |
| `TableUpstreamDatasourcesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4764307 |
| `TableUpstreamFlows` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4774986 |
| `TableUpstreamFlowsFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4771775 |
| `TableUpstreamTables` | `tableId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4791277 |
| `TableUpstreamTablesFilteredByColumn` | `tableId`, `columnId`, `first`, `offset`, `orderBy` | `tables` | `content-search.js`; 1008 : 4777718 |
| `TagsQueryWithFilters` | `first`, `connectionTypeFilter`, `hasActiveWarningFilter`, `isCertifiedFilter`, `isEmbeddedFilter`, `name`, `offset`, `textSearch` | `tagsConnection` | `content-search.js`; 1008 : 4834922 |
| `UpstreamDatabasesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4839906 |
| `UpstreamDatasourcesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4850770 |
| `UpstreamFlowsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4854387 |
| `UpstreamTablesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4857245 |
| `UpstreamVirtualConnectionsFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4883674 |
| `UpstreamVirtualConnectionTablesFilteredByField` | `selectedFieldId`, `first`, `offset`, `orderBy` | `fieldsConnection` | `content-search.js`; 1008 : 4870467 |
| `ViewDetailsByPath` | `viewPath` | `views` | `content-search.js`; 1008 : 4892230 |
| `ViewLabels` | `viewPath` | `views` | `content-search.js`; 1008 : 3607562 |
| `ViewLineageLabels` | `id` | `views` | `content-search.js`; 1008 : 4441604 |
| `VirtualConnection` | `vizportalUrlId` | `virtualConnections` | `content-search.js`; 1008 : 4984723 |
| `VirtualConnectionCustomSql` | `vizportalUrlId` | `virtualConnections` | `content-search.js`; 1008 : 3603368 |
| `VirtualConnectionDownstreamDashboards` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4912761 |
| `VirtualConnectionDownstreamDashboardsFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4909244 |
| `VirtualConnectionDownstreamDatasources` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4919847 |
| `VirtualConnectionDownstreamDatasourcesFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4915680 |
| `VirtualConnectionDownstreamFlows` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4926810 |
| `VirtualConnectionDownstreamFlowsFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4923409 |
| `VirtualConnectionDownstreamLenses` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4933132 |
| `VirtualConnectionDownstreamLensesFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4929613 |
| `VirtualConnectionDownstreamMetricDefinitions` | `vizportalUrlId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `virtualConnections` | `content-search.js`; 1008 : 4939462 |
| `VirtualConnectionDownstreamMetricDefinitionsFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `virtualConnections` | `content-search.js`; 1008 : 4936063 |
| `VirtualConnectionDownstreamMetrics` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4946069 |
| `VirtualConnectionDownstreamMetricsFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4942252 |
| `VirtualConnectionDownstreamOwnerIds` | `vizportalUrlId`, `first`, `offset` | `virtualConnections` | `content-search.js`; 1008 : 4951753 |
| `VirtualConnectionDownstreamOwnerIdsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset` | `virtualConnections` | `content-search.js`; 1008 : 4949289 |
| `VirtualConnectionDownstreamOwners` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4957444 |
| `VirtualConnectionDownstreamOwnersFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4953719 |
| `VirtualConnectionDownstreamSheets` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4964059 |
| `VirtualConnectionDownstreamSheetsFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4960570 |
| `VirtualConnectionDownstreamWorkbooks` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4970541 |
| `VirtualConnectionDownstreamWorkbooksFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 4966952 |
| `VirtualConnectionLineageCounts` | `vizportalUrlId`, `pulseInDataCatalogEnabled` | `virtualConnections` | `content-search.js`; 1008 : 4980931 |
| `VirtualConnectionLineageCountsFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `pulseInDataCatalogEnabled` | `virtualConnections` | `content-search.js`; 1008 : 4973525 |
| `VirtualConnectionLineageLabels` | `luid`, `excludeInherited` | `virtualConnections` | `content-search.js`; 1008 : 4407401 |
| `VirtualConnectionTable` | `vizportalUrlId` | `virtualConnectionTables` | `content-search.js`; 1008 : 5071782 |
| `VirtualConnectionTableColumnsById` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 4986444 |
| `VirtualConnectionTableDownstreamDashboards` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 4999598 |
| `VirtualConnectionTableDownstreamDashboardsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 4996062 |
| `VirtualConnectionTableDownstreamDatasources` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5006719 |
| `VirtualConnectionTableDownstreamDatasourcesFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5002533 |
| `VirtualConnectionTableDownstreamFlows` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5013717 |
| `VirtualConnectionTableDownstreamFlowsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5010297 |
| `VirtualConnectionTableDownstreamLenses` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5020074 |
| `VirtualConnectionTableDownstreamLensesFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5016536 |
| `VirtualConnectionTableDownstreamMetricDefinitions` | `vizportalUrlId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `virtualConnectionTables` | `content-search.js`; 1008 : 5026439 |
| `VirtualConnectionTableDownstreamMetricDefinitionsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy`, `pulseInDataCatalogEnabled` | `virtualConnectionTables` | `content-search.js`; 1008 : 5023021 |
| `VirtualConnectionTableDownstreamMetrics` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5033081 |
| `VirtualConnectionTableDownstreamMetricsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5029245 |
| `VirtualConnectionTableDownstreamOwnerIds` | `vizportalUrlId`, `first`, `offset` | `virtualConnectionTables` | `content-search.js`; 1008 : 5038796 |
| `VirtualConnectionTableDownstreamOwnerIdsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset` | `virtualConnectionTables` | `content-search.js`; 1008 : 5036316 |
| `VirtualConnectionTableDownstreamOwners` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5044522 |
| `VirtualConnectionTableDownstreamOwnersFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5040778 |
| `VirtualConnectionTableDownstreamSheets` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5051172 |
| `VirtualConnectionTableDownstreamSheetsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5047664 |
| `VirtualConnectionTableDownstreamWorkbooks` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5057689 |
| `VirtualConnectionTableDownstreamWorkbooksFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5054081 |
| `VirtualConnectionTableLineageCounts` | `vizportalUrlId`, `pulseInDataCatalogEnabled` | `virtualConnectionTables` | `content-search.js`; 1008 : 5067965 |
| `VirtualConnectionTableLineageCountsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `pulseInDataCatalogEnabled` | `virtualConnectionTables` | `content-search.js`; 1008 : 5060689 |
| `VirtualConnectionTablesById` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 5139948 |
| `VirtualConnectionTablesLineageLabels` | `luid`, `excludeInherited` | `virtualConnectionTables` | `content-search.js`; 1008 : 4414188 |
| `VirtualConnectionTableUpstreamDatabases` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5084670 |
| `VirtualConnectionTableUpstreamDatabasesFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5073251 |
| `VirtualConnectionTableUpstreamTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5109168 |
| `VirtualConnectionTableUpstreamTablesFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5095406 |
| `VirtualConnectionTableUpstreamVirtualConnections` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5131504 |
| `VirtualConnectionTableUpstreamVirtualConnectionsFilteredByColumn` | `vizportalUrlId`, `selectedColumnId`, `first`, `offset`, `orderBy` | `virtualConnectionTables` | `content-search.js`; 1008 : 5122343 |
| `VirtualConnectionUpstreamDatabases` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 5164591 |
| `VirtualConnectionUpstreamDatabasesFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 5153191 |
| `VirtualConnectionUpstreamTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 5189054 |
| `VirtualConnectionUpstreamTablesFilteredByTable` | `vizportalUrlId`, `selectedTableId`, `first`, `offset`, `orderBy` | `virtualConnections` | `content-search.js`; 1008 : 5175311 |
| `Workbook` | `workbookVizportalUrlId` | `workbooks` | `content-search.js`; 1008 : 5238174 |
| `WorkbookCustomSql` | `vizportalUrlId`, `selectedEmbeddedDatasourceId` | `workbooks` | `content-search.js`; 1008 : 3598543 |
| `WorkbookDownstreamDashboards` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5202180 |
| `WorkbookDownstreamMetrics` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5205059 |
| `WorkbookDownstreamOwnerIds` | `workbookVizportalUrlId`, `first`, `offset` | `workbooks` | `content-search.js`; 1008 : 5208252 |
| `WorkbookDownstreamOwners` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5210192 |
| `WorkbookDownstreamSheets` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5213276 |
| `WorkbookFieldsById` | `workbookVizportalUrlId`, `selectedEmbeddedDatasourceId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5216124 |
| `WorkbookLineageCounts` | `workbookVizportalUrlId` | `workbooks` | `content-search.js`; 1008 : 5235287 |
| `WorkbookLineageCountsFilteredByField` | `workbookVizportalUrlId`, `selectedEmbeddedDatasourceId`, `selectedFieldId` | `workbooks` | `content-search.js`; 1008 : 5229373 |
| `WorkbookLineageLabels` | `luid`, `excludeInherited` | `workbooks` | `content-search.js`; 1008 : 4446100 |
| `WorkbookUpstreamDatabases` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5240254 |
| `WorkbookUpstreamDatasources` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5251005 |
| `WorkbookUpstreamFlows` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5254535 |
| `WorkbookUpstreamLenses` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5257306 |
| `WorkbookUpstreamTables` | `workbookVizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5260194 |
| `WorkbookUpstreamVirtualConnections` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5286701 |
| `WorkbookUpstreamVirtualConnectionTables` | `vizportalUrlId`, `first`, `offset`, `orderBy` | `workbooks` | `content-search.js`; 1008 : 5273276 |

</details>


#### Other literal namespaces and authentication leads

The first pass also retained these 21 literal strings. Many are prefixes or strings resolved into the complete routes above; this table is a discovery trail, **not 21 additional endpoints**. SAML/OpenID entries are login-navigation leads with no HTTP method established by this pass. `reportEventUnauthenticated` is a telemetry lead, not a tested unauthenticated capability.

<details>
<summary>21 non-counted literal candidates</summary>

| Literal string | Source; module : UTF-16 offset |
| --- | --- |
| `/api/3.16/sites/` | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); unresolved : 59281 |
| `/api/3.9/sites/` | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); unresolved : 56664 |
| `/api/exp/metadata/graphql` | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); unresolved : 1855878 |
| `/content-exploration/analytics-assistant/models` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 131696 : 5223483 |
| `/content-exploration/analytics-assistant/test-models` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 131696 : 5225380 |
| `/content-exploration/facets?` | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); unresolved : 1594784 |
| `/content-exploration/personalization/refresh` | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); unresolved : 58210 |
| `/content-exploration/search?` | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); unresolved : 1593665 |
| `/content-exploration/suggestions?` | [content-omnibox.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/omnibox-microview/omnibox-microview.min.js?version=v1.137.2); unresolved : 53619 |
| `/vizportal/api/clientxml/auth/pkce` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 240339 : 3533722 |
| `/vizportal/api/rest/v1/` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 907550 : 6829282 |
| `/vizportal/api/server/sites/` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 880824 : 5109299 |
| `/vizportal/api/web/v1` | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); unresolved : 1245370 |
| `/vizportal/api/web/v1/reportEventUnauthenticated` | [content-search.js](https://prod-apsoutheast-a.online.tableau.com/content-exploration/search-microview/search-microview.min.js?version=v1.152.0); unresolved : 5429415 |
| `api/` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 974717 : 3080983 |
| `content-exploration/content?` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 554065 : 6909663 |
| `services/rpc/` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 671837 : 3083263 |
| `vizportal/api/rest/v1/` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 424606 : 3084918 |
| `vizportal/api/saml/login` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 691496 : 365862 |
| `vizportal/api/web/v1/` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 424606 : 3084078 |
| `vizportal/api/web/v1/auth/openId` | [vizportal.js](https://prod-apsoutheast-a.online.tableau.com/vizportal.js?6cddd6c179d2127e14f6); 691496 : 366314 |

</details>

### Coverage gaps and next verification work

The site HTML, five bundles and current official references do not reveal every runtime-generated URL. Remaining gaps include lazy-loaded chunks, other microfrontends, connector-specific backends, authenticated instance schemas, Tableau Catalog entitlement, virtual-connection authoring, view/VizQL session commands, dashboard export/download variants, embedded applications and feature-flagged services. The experimental browser GraphQL route and official Metadata route must be treated as distinct until separately verified. Broad requests to guessed paths, or write/run/delete probes, were not used to claim completeness.

The first plugin scope already has useful evidence: projects, Prep flow listing, flow document/SQL reads, targeted preview, schema/sample extraction and explicitly requested save/publish. Before declaring each supported, repeat its safe contract checks under the intended session handoff, establish account/permission failures and expiry handling, and preserve pagination and concurrency behavior. Bounded Catalog listing/pagination and targeted lineage, SQL metadata and VDS metadata/aggregate reads are now verified above. Complete enumeration, unrestricted query variants and operation after Chrome fully quits remain unverified. Fresh sessions should be requested on demand on expiry, as agreed.

To refresh this inventory, fetch the exact first-party assets without executing them; record URL, timestamp, status, length and SHA-256; parse literals and HTTP/RPC constructors through known transports; retain unresolved expressions separately; compare canonical method/path sets; then verify only authorized feature-specific reads using a current session. An authenticated `GET /services/specifications/openapi`, if permitted and successful, would provide better instance-specific coverage than guessing supported backend routes. Do not copy tokens, cookie values, request cURLs, full SQL or sample business rows into this document.

## Supported REST inventory

The following tables were mechanically extracted from the official all-methods reference and its embedded OpenAPI definition. They enumerate **377 documented classic URI variants across 314 method headings (370 unique literal method/path signatures)** and **115 resource-versioned operations across 76 paths**: 485 unique literal signatures across those two snapshots. A signature is not necessarily a separately implemented operation: aliases, different placeholder names, multiple request forms, and retired methods remain visible. Some classic documentation prints placeholder tokens such as `api-version` or `site-luid` without braces, or uses angle brackets; those are variables, not literal URL segments. They are preserved here as source notation. These are illustrative URI patterns: substitute every placeholder according to the linked method rather than copying the path verbatim. Query strings are omitted from the signatures; the linked method owns the complete query/body schemas, pagination, filtering, permission checks and response models. One retired reference URI's trailing semicolon was normalized away.

These reference tables provide **official documentation evidence**. Specific live-tested subsets are recorded in the audits above; other tenant combinations remain unverified. A blank note means no automated exclusion flag was found, not confirmation of Cloud availability. `Cloud caveat` means the method's documentation mentions a Cloud exclusion somewhere, possibly for a particular authentication, request option, or related feature; it does **not** mean the whole method is unavailable (Sign In is one such example). `Retired` is based on the operation's title and is retained for completeness, not recommended use. Review the linked method before implementation. [Classic reference snapshot](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm), [OpenAPI reference snapshot](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html).

### Classic REST methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `GET` | `/api/3.6/sites/<site-id>/webhooks` | [List Webhooks](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_webhooks_for_site) |  |
| `POST` | `/api/3.6/sites/<site-id>/webhooks` | [Create a Webhook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_webhook) |  |
| `DELETE` | `/api/3.6/sites/<site-id>/webhooks/<webhook-id>` | [Delete a Webhook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_webhook) |  |
| `GET` | `/api/3.6/sites/<site-id>/webhooks/<webhook-id>` | [Get a Webhook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_webhook) |  |
| `GET` | `/api/3.6/sites/<site-id>/webhooks/<webhook-id>/test` | [Test a Webhook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#test_webhook) |  |
| `PUT` | `/api/3.8/sites/<site-id>/webhooks/<webhook-id>` | [Update a Webhook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_webhook) |  |
| `GET` | `/api/api-version/sites/site-id/dataAlerts` | [List Data-Driven Alerts on Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_data-driven_alerts) |  |
| `DELETE` | `/api/api-version/sites/site-id/dataAlerts/data-alert-id` | [Delete Data-Driven Alert](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_data-driven_alert) |  |
| `GET` | `/api/api-version/sites/site-id/dataAlerts/data-alert-id` | [Get Data-Driven Alert](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_data-driven_alert_details) |  |
| `DELETE` | `/api/api-version/sites/site-id/dataAlerts/data-alert-id/users/user-id` | [Delete User from Data-Driven Alert](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_user_from_data-driven_alert) |  |
| `PUT` | `/api/api-version/sites/site-id/favorites/user-id` | [Add Project to Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_project_to_favorites) |  |
| `GET` | `/api/api-version/sites/site-id/jobs` | [Query Jobs](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_jobs) |  |
| `PUT` | `/api/api-version/sites/site-id/jobs/job-id` | [Cancel Job](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#cancel_job) |  |
| `POST` | `/api/api-version/sites/site-id/users/delete` | [Delete Users from Site with CSV](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_users_from_site_with_csv) |  |
| `GET` | `/api/api-version/sites/site-id/users/user-id/flows` | [Query Flows for User](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_flows_for_user) |  |
| `PUT` | `/api/api-version/sites/site-id/views/view-id/permissions` | [Add View Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_view_permissions) |  |
| `GET` | `/api/api-version/sites/site-luid/databases/database-luid/default-permissions/tables` | [List Default Database Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_database_perms_default) |  |
| `PUT` | `/api/api-version/sites/site-luid/databases/database-luid/default-permissions/tables` | [Add Default Database Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_database_perms_default) |  |
| `DELETE` | `/api/{api-version}/auth/serverAdminAccessTokens` | [Revoke Administrator Personal Access Tokens](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#revoke_administrator_personal_access_tokens) | Cloud caveat |
| `POST` | `/api/{api-version}/auth/signin` | [Sign In](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#sign_in) | Cloud caveat |
| `POST` | `/api/{api-version}/auth/signout` | [Sign Out](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#sign_out) |  |
| `POST` | `/api/{api-version}/auth/switchSite` | [Switch Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#switch_site) | Cloud caveat |
| `GET` | `/api/{api-version}/domains/` | [List Server Active Directory Domains](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_server_active_directory_domains) |  |
| `PUT` | `/api/{api-version}/domains/{domain-id}` | [Update Server Active Directory Domain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_server_active_directory_domain) | Cloud caveat |
| `GET` | `/api/{api-version}/schedules` | [List Server Schedules](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_schedules) | Cloud caveat |
| `POST` | `/api/{api-version}/schedules` | [Create Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_schedule) |  |
| `PUT` | `/api/{api-version}/schedules` | [Batch Update Schedule State](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#batch_update_schedule_state) | Cloud caveat |
| `DELETE` | `/api/{api-version}/schedules/{schedule-id}` | [Delete Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_schedule) |  |
| `GET` | `/api/{api-version}/schedules/{schedule-id}` | [Get Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get-schedule) | Cloud caveat |
| `PUT` | `/api/{api-version}/schedules/{schedule-id}` | [Update Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_schedule) |  |
| `GET` | `/api/{api-version}/serverinfo` | [Server Info](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#server_info) |  |
| `GET` | `/api/{api-version}/sessions/current` | [Get Current Server Session](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get-current-server-session) |  |
| `GET` | `/api/{api-version}/settings/extensions` | [List Tableau extensions server settings](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_tableau_extensions_server_settings) | Cloud caveat |
| `PUT` | `/api/{api-version}/settings/extensions` | [Update Tableau extensions server settings](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_tableau_extensions_server_settings) | Cloud caveat |
| `GET` | `/api/{api-version}/settings/mobilesecuritysettings` | [Get Mobile Security Settings for Server](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_mobile_security_settings_for_server) |  |
| `GET` | `/api/{api-version}/sites` | [Query Sites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_sites) | Cloud caveat |
| `POST` | `/api/{api-version}/sites` | [Create Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_site) |  |
| `DELETE` | `/api/{api-version}/sites/async-delete/{content-url}` | [Delete Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_site) | Cloud caveat |
| `DELETE` | `/api/{api-version}/sites/async-delete/{site-id}` | [Delete Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_site) | Cloud caveat |
| `DELETE` | `/api/{api-version}/sites/async-delete/{site-name}` | [Delete Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_site) | Cloud caveat |
| `PUT` | `/api/{api-version}/sites/site-luid/settings/mobilesecuritysettings` | [Update Mobile Security Settings for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#Update_mobile_security_settings_for_site) |  |
| `DELETE` | `/api/{api-version}/sites/{content-url}` | [Delete Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_site) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{content-url}` | [Query Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_site) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}` | [Delete Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_site) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-id}` | [Query Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_site) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}` | [Update Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_site) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/collections/{collection-id}/permissions` | [Add Collection Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_collection_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/collections/{collection-id}/permissions/groups/{group-id}/{capability-name}/{capability-mode}` | [Delete Collection Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_collection_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/collections/{collection-id}/permissions/users/{user-id}/{capability-name}/{capability-mode}` | [Delete Collection Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_collection_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/collections/{collection-luid}/permissions` | [List Collection Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_collection_permissions) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/content/recent` | [Get Recently Viewed for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_recently_viewed) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/customviews` | [List Custom Views](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_custom_views) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/customviews/{custom-view_luid}/data` | [Get Custom View Data](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_custom_view_data) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/customviews/{view-id}/image` | [Get Custom View Image](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_custom_view_image) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/dataAccelerationReport` | [Get Data Acceleration Report for a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_data_acceleration_report) | Cloud caveat |
| `PUT` | `/api/{api-version}/sites/{site-id}/dataAlerts/{data-alert-id}` | [Update Data-Driven Alert](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data-driven_alert) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/dataAlerts/{data-alert-id}/users` | [Add User to Data-Driven Alert](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_user_to_data-driven_alert) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources` | [Query Data Sources](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_data_sources) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}` | [Delete Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_data_source) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}` | [Query Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_data_source) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}` | [Update Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_source) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/connections` | [Query Data Source Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_data_source_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/connections/` | [Update Data Source Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_source_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/connections/{connection-id}` | [Update Data Source Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_source_connection) |  |
| `PATCH` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/connections/{connection-id}/data` | [Update Data in Hyper Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_in_hyper_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/content` | [Download Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_data_source) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/createExtract` | [Create an Extract for a Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_extract_for_datasource) |  |
| `PATCH` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/data` | [Update Data in Hyper Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_in_hyper_data_source) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/deleteExtract` | [Delete Extract from Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_extract_from_datasource) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/permissions` | [List Data Source Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_data_source_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/permissions` | [Add Data Source Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_data_source_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/permissions/groups/{group-id}/{capability-name}/{capability-mode}` | [Delete Data Source Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_data_source_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/permissions/users/{user-id}/{capability-name}/{capability-mode}` | [Delete Data Source Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_data_source_permission) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/refresh` | [Update Data Source Now](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_source_now) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/revisions` | [List Data Source Revisions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_data_source_revisions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/revisions/{revision-number}` | [Remove Data Source Revision](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_data_source_revision) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/revisions/{revision-number}/content` | [Download Data Source Revision](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_data_source_revision) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/revisions/{revision-number}/metadata` | [Get Data Source Revision](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_data_source_revision) |  |
| `PATCH` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/revisions/{revision-number}/metadata` | [Update Data Source Revision Notes](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_data_source_revision_notes) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/tags` | [Add Tags to Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_tags_to_data_source) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/datasources/{datasource-id}/tags/{tag-name}` | [Delete Tag from Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_tag_from_data_source) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/decrypt-extracts` | [Decrypt Extracts in a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#decrypt_extracts) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/encrypt-extracts` | [Encrypt Extracts in a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#encrypt_extracts) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}` | [Get Favorites for User](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_favorites_for_user) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}` | [Add Data Source to Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_data_source_to_favorites) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}` | [Add Flow to Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_flow_to_favorites) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}` | [Add Metric to Favorites - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_metric_to_favorites) | Retired |
| `PUT` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}` | [Add View to Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_view_to_favorites) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}` | [Add Workbook to Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_workbook_to_favorites) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}/datasources/{datasource-id}` | [Delete Data Source from Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_data_source_from_favorites) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}/datasources/{datasource-id}` | [Delete Flow from Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#ref_delete_flow_from_favorites) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}/projects/{project-id}` | [Delete Project from Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_project_from_favorites) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}/views/{view-id}` | [Delete View from Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_view_from_favorites) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/favorites/{user-id}/workbooks/{workbook-id}` | [Delete Workbook from Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_workbook_from_favorites) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/fileUploads` | [Initiate File Upload](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#initiate_file_upload) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/fileUploads/{upload-session-id}` | [Append to File Upload](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#append_to_file_upload) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows` | [Query Flows for a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_flows_for_site) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/flows` | [Publish Flow](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#publish_flow) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows/runs` | [Get Flow Runs](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_flow_runs) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows/runs/{flow-run-id}` | [Get Flow Run](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_flow_run) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/flows/runs/{flow-run-id}` | [Cancel Flow Run](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#cancel_flow_run) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}` | [Delete Flow](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_flow) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}` | [Query Flow](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_flow) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}` | [Update Flow](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_flow) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/connections` | [Query Flow Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_flow_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/connections` | [Update Flow Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_flow_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/connections/{connection-id}` | [Update Flow Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_flow_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/content` | [Download Flow](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_flow) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/owner/{user-id}` | [Update Flow Owner](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_flow_owner) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/permissions` | [List Flow Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_flow_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/permissions` | [Add Flow Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_flow_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/permissions/groups/{group-id}/capability-name/capability-mode` | [Delete Flow Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_flow_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/permissions/users/{user-id}/capability-name/capability-mode` | [Delete Flow Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_flow_permission) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/flows/{flow-id}/run` | [Run Flow Now](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#run_flow_now) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/groups` | [Query Groups](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_groups) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/groups` | [Create Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_group) | Cloud caveat |
| `DELETE` | `/api/{api-version}/sites/{site-id}/groups/{group-id}` | [Delete Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_group) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/groups/{group-id}` | [Update Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_group) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-id}/groups/{group-id}/users` | [Get Users in Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_users_in_group) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/groups/{group-id}/users` | [Add User to Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_user_to_group) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/groups/{group-id}/users/remove` | [Remove User from Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_user_to_group) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/groups/{group-id}/users/{user-id}` | [Remove User from Group](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_user_to_group) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/groupsets` | [List Group Sets](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_group_sets) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/groupsets` | [Create Group Set](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_group_set) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/groupsets/{group-set-id}` | [Delete Group Set](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_group_set) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/groupsets/{group-set-id}` | [Get Group Set](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_group_set) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/groupsets/{group-set-id}` | [Update Group Set](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_group_set) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/groupsets/{group-set-id}/groups/{group-id}` | [Remove Group from Group Set](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_group_from_group_set) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/jobs/{job-id}` | [Query Job](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_job) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/metrics` | [List Metrics for Site - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_metrics_for_site) | Retired |
| `DELETE` | `/api/{api-version}/sites/{site-id}/metrics/{metric-luid}` | [Delete Metric - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_metric) | Retired |
| `GET` | `/api/{api-version}/sites/{site-id}/metrics/{metric-luid}` | [Get Metric - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_metric) | Retired |
| `PUT` | `/api/{api-version}/sites/{site-id}/metrics/{metric-luid}` | [Update Metric - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_metric) | Retired |
| `PUT` | `/api/{api-version}/sites/{site-id}/orderFavorites/{user-id}` | [Organize Favorites](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_favorites) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/personalSpace` | [Get User Personal Space](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_user_personal_space) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/projects` | [Query Projects](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_projects) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/projects` | [Create Project](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_project) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/projects/{project-id}` | [Update Project](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_project) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/projects/{project-id}/permissions` | [List Project Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_project_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/projects/{project-id}/permissions` | [Add Project Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_project_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/projects/{project-id}/permissions/groups/{group-id}/{capability-name}/{capability-mode}` | [Delete Project Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_project_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/projects/{project-id}/permissions/users/{user-id}/{capability-name}/{capability-mode}` | [Delete Project Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_project_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/recommendations/` | [Get Recommendations for Views - Deprecated in API 3.19](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_view_recommendations) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/recommendations/dismissals` | [Hide a Recommendation for a View - Deprecated in API 3.19](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#hide_view_recommendation) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/recommendations/dismissals/` | [Unhide a Recommendation for a View - Deprecated in API 3.19](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#unhide_view_recommendation) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/recyclebin/{content-type}` | [List Recycle Bin Content by Type](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_recycle_bin_content_by_type) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/recyclebin/{content-type}/{content-id}` | [Delete Recycle Bin Content Item](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_recycle_bin_content_item) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/recyclebin/{content-type}/{content-id}` | [Get Recycle Bin Content Item](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_recycle_bin_content_item) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/recyclebin/{content-type}/{content-id}/restore` | [Restore Recycle Bin Content Item](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#restore_recycle_bin_content_item) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/reencrypt-extracts` | [Reencrypt Extracts in a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#reencrypt_extracts) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/schedules/{schedule-id}/datasources` | [Add Data Source to Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_data_source_to_schedule) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/schedules/{schedule-id}/extracts` | [List Extract Refresh Tasks in Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_extract_refresh_tasks) | Cloud caveat |
| `PUT` | `/api/{api-version}/sites/{site-id}/schedules/{schedule-id}/flows` | [Add Flow Task to Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_flow_task_to_schedule) | Cloud caveat |
| `PUT` | `/api/{api-version}/sites/{site-id}/schedules/{schedule-id}/virtualconnections` | [Add Virtual Connection to Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_virtual_connection_to_schedule) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/schedules/{schedule-id}/workbooks` | [Add Workbook to Server Schedule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_workbook_to_schedule) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-id}/settings/embedding` | [Get Embedding Settings for a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#embedding_settings_for_site) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/settings/embedding` | [Update Embedding Settings for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_embedding_settings_for_site) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/settings/mcp` | [Get Tableau MCP Settings for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_tableau_mcp_settings_for_site) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/settings/mcp` | [Create Tableau MCP Settings for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_tableau_mcp_settings_for_site) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/settings/mcp` | [Update Tableau MCP Settings for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_tableau_mcp_settings_for_site) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/settings/notifications` | [Get User Notification Preferences](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_user_notification_preferences) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/subscriptions` | [List Subscriptions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_subscriptions) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/subscriptions` | [Create Subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_subscription) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/subscriptions/{subscription-id}` | [Delete Subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_subscription) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/subscriptions/{subscription-id}` | [Get Subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_subscription) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/subscriptions/{subscription-id}` | [Update Subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_subscription) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/dataAcceleration` | [Get Data Acceleration Tasks in a Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_data_acceleration_tasks) | Cloud caveat |
| `DELETE` | `/api/{api-version}/sites/{site-id}/tasks/dataAcceleration/{dataAcceleration-id}` | [Delete Data Acceleration Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_data_acceleration_task) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/extractRefreshes` | [List Extract Refresh Tasks in Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_extract_refresh_tasks1) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/tasks/extractRefreshes` | [Create Cloud Extract Refresh Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_cloud_extract_refresh_task) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/tasks/extractRefreshes/{task-id}` | [Delete Extract Refresh Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_extract_refresh_task) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/extractRefreshes/{task-id}` | [Get Extract Refresh Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_extract_refresh_task) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/tasks/extractRefreshes/{task-id}` | [Update Cloud Extract Refresh Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_cloud_extract_refresh_task) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/tasks/extractRefreshes/{task-id}/runNow` | [Run Extract Refresh Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#run_extract_refresh_task) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/linked` | [Get Linked Tasks](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_flow_run_tasks1) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/linked/{linked-task-id}` | [Get Linked Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_flow_run_task1) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/tasks/linked/{linked-task-id}/runNow` | [Run Linked Task Now](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#run_linked_task_now) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/runFlow` | [Get Flow Run Tasks](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_flow_run_tasks) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/tasks/runFlow/{task-id}` | [Get Flow Run Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_flow_run_task) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/tasks/runFlow/{task-id}/runNow` | [Run Flow Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#run_flow_task) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/users` | [Get Users on Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_users_on_site) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/users` | [Add User to Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_user_to_site) | Cloud caveat |
| `POST` | `/api/{api-version}/sites/{site-id}/users/identityPool` | [Add User to Identity Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_user_to_idpool) | Cloud caveat |
| `DELETE` | `/api/{api-version}/sites/{site-id}/users/{user-id}` | [Remove User from Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_user_from_site) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/users/{user-id}` | [Query User On Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_user_on_site) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/users/{user-id}` | [Update User](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_user) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-id}/users/{user-id}/groups` | [Get Groups for a User](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_groups_for_a_user) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/users/{user-id}/identityPool/{idpool-uuid}` | [Remove User from Identity Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_user_from_idpool) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-id}/users/{user-id}/workbooks` | [Query Workbooks for User](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbooks_for_user) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views` | [Get View by Path](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_view_by_path) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views` | [Query Views for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_views_for_site) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/views/{view-id}` | [Delete View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_view) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views/{view-id}` | [Get View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_view) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views/{view-id}/crosstab/excel` | [Download View Crosstab Excel](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_view_excel) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views/{view-id}/data` | [Query View Data](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_view_data) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views/{view-id}/image` | [Query View Image](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_view_image) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views/{view-id}/pdf` | [Query View PDF](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_view_pdf) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/views/{view-id}/permissions` | [List View Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_view_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/views/{view-id}/permissions/groups/{group-id}/{capability-name}/{capability-mode}` | [Delete View Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_view_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/views/{view-id}/permissions/users/{user-id}/{capability-name}/{capability-mode}` | [Delete View Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_view_permission) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/views/{view-id}/tags` | [Add Tags to View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_tags_to_view) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/views/{view-id}/tags/{tag-name}` | [Delete Tag from View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_tag_from_view) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections` | [List Virtual Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_virtual_connections) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/virtualconnections` | [Publish Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#publish_virtual_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/` | [List Virtual Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_virtual_connections) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtual-connection-id}/connections` | [List Virtual Connection Database Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_virtual_connection_database_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtual-connection-id}/connections/{connection-id}/modify` | [Update Virtual Connection Database Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_virtual_connection_database_connections) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtual-connection-id}/revisions` | [List Virtual Connection Revisions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_virtual_connection_revisions) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtual-connection-id}/revisions/` | [List Virtual Connection Revisions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_virtual_connection_revisions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}` | [Delete Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_virtual_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}` | [Download Virtual Connection as JSON](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_virtual_connection_as_json) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}` | [Update Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_virtual_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/content` | [Download Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_virtual_connection) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/deleteExtract` | [Delete Extracts from Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_extracts_from_virtual_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/permissions` | [List Virtual Connection Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_virtual_connection_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/permissions` | [Add Virtual Connection Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_virtual_connection_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/permissions/groups/{group-id}/{capability-name}/{capability-mode}` | [Delete Virtual Connection Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_virtual_connection_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/permissions/users/{user-id}/{capability-name}/{capability-mode}` | [Delete Virtual Connection Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_virtual_connection_permission) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/refresh` | [Update Virtual Connection Now](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_virtual_connection_now) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/revisions/{revision-number}` | [Download Virtual Connection Revision as JSON](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_virtual_connection_revision_as_json) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/tags` | [Add Tags to Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_tags_to_virtual_connection) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/virtualconnections/{virtualconnection-id}/tags/{tag-name}` | [Delete Tag from Virtual Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_tag_from_virtual_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks` | [Query Workbooks for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbooks_for_site) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks` | [Publish Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#publish_workbook) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks/validateUploadedWorkbook` | [Validate Uploaded Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#validate_uploaded_workbook) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks/validateWorkbook` | [Validate Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#validate_workbook) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks/validateWorkbookAndUpload` | [Validate Workbook and Upload](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#validate_workbook_and_upload) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{content-url}` | [Get Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbook) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}` | [Delete Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_workbook) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}` | [Get Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbook) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}` | [Update Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_workbook) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/connections` | [Query Workbook Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbook_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/connections` | [Update Workbook Connections](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_workbook_connections) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/connections/{connection-id}` | [Update Workbook Connection](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_workbook_connection) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/content` | [Download Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_workbook) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/createExtract` | [Create Extracts for Embedded Data Sources in a Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_extracts_for_workbook) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/deleteExtract` | [Delete Extracts of Embedded Data Sources from a Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_extracts_from_workbook) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/downGradeInfo` | [Get Workbook Downgrade Info](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_workbook_downgrade_info) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/pdf` | [Download Workbook PDF](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_workbook_pdf) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/permissions` | [List Workbook Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbook_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/permissions` | [Add Workbook Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_workbook_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/permissions/groups/{group-id}/{capability-name}/{capability-mode}` | [Delete Workbook Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_workbook_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/permissions/users/{user-id}/{capability-name}/{capability-mode}` | [Delete Workbook Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_workbook_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/powerpoint` | [Download Workbook PowerPoint](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_workbook_powerpoint) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/previewImage` | [Query Workbook Preview Image](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_workbook_preview_image) |  |
| `POST` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/refresh` | [Update Workbook Now](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_workbook_now) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/refreshThumbnails` | [Update Workbook Thumbnail Images](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_workbook_thumbnail_images) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/revisions` | [List Workbook Revisions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_workbook_revisions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/revisions/{revision-number}` | [Remove Workbook Revision](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_workbook_revision) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/revisions/{revision-number}/content` | [Download Workbook Revision](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_workbook_revision) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/revisions/{revision-number}/metadata` | [Get Workbook Revision](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_workbook_revision) |  |
| `PATCH` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/revisions/{revision-number}/metadata` | [Update Workbook Revision Notes](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_workbook_revision_notes) |  |
| `PUT` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/tags` | [Add Tags to Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_tags_to_workbook) |  |
| `DELETE` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/tags/{tag-name}` | [Delete Tag from Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_tag_from_workbook) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/views` | [Query Views for Workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_views_for_workbook) |  |
| `GET` | `/api/{api-version}/sites/{site-id}/workbooks/{workbook-id}/views/{view-id}/previewImage` | [Query View Preview Image](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_view_with_preview) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/bridge-clients` | [List Bridge Clients](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_bridge_clients) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/bridge-clients/{bridge-client-id}` | [Delete Bridge Client](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_bridge_client) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/bridge-clients/{bridge-client-id}` | [Get Bridge Client](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_bridge_client) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-clients/{bridge-client-id}` | [Move Bridge Client](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#move_bridge_client) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/bridge-domain-maps` | [Get Domain Mapping](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_domain_mapping) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/bridge-domain-maps` | [Add Domain to Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_domain_to_pool) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-domain-maps/block-domain` | [Block Domain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#block_domain) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-domain-maps/change-pool-assignment` | [Update Domain Among Pools](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_domain_among_pools) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-domain-maps/remove-domain` | [Delete Domain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_domain) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-domain-maps/update-domain-name` | [Update Domain Name](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_domain_name) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/bridge-pools` | [List Bridge Pools](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_bridge_pools) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/bridge-pools` | [Create Bridge Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_bridge_pool) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/bridge-pools/{pool-id}` | [Delete Bridge Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_bridge_pool) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-pools/{pool-id}` | [Update Bridge Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_bridge_pool) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules` | [Get Routing Rules](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_routing_rules) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules` | [Create Routing Rule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_routing_rule) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules/{routing-rule-id}` | [Delete Routing Rule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_routing_rule) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules/{routing-rule-id}` | [Get Routing Rule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_routing_rule) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules/{routing-rule-id}` | [Update Routing Rule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_routing_rule) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules/{routing-rule-id}/projects` | [Remove Projects from Routing Rule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_projects_from_routing_rule) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/bridge-routing-rules/{routing-rule-id}/projects` | [Add Projects to Routing Rule](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_projects_to_routing_rule) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/customviews` | [List Custom Views](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_custom_views) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/customviews/{custom-view-luid}` | [Delete Custom View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_custom_view) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/customviews/{custom-view-luid}` | [Get Custom View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_custom_view) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/customviews/{custom-view-luid}` | [Update Custom View](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_custom_view) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/customviews/{custom-view-luid}/default/users` | [List Users with Custom View as Default](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_users_with_custom_view_as_default) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/customviews/{custom-view-luid}/default/users` | [Set Custom View as Default for Users](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#set_custom_view_as_default_for_users) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/customviews/{custom-view-luid}/pdf` | [Get Custom View PDF](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_custom_view_pdf) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/dataAlerts` | [Create Data Driven Alert](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_data_driven_alert) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/datasources` | [Publish Data Source](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#publish_data_source) | Cloud caveat |
| `PUT` | `/api/{api-version}/sites/{site-luid}/datasources/{datasource-luid}/applykeychain` | [Upload Data Source Encrypted Keychain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#upload_datasource_encrypted_keychain) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/datasources/{datasource-luid}/permissions` | [Replace Content Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_permissions_for_content) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/datasources/{datasource-luid}/retrieveKeychain` | [Download Data Source Encrypted Keychain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_datasource_encrypted_keychain) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/disable-site-oidc-configuration` | [Remove OpenID Connect Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#remove_openid_connect_configuration) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/flows/{flow-luid}/applyKeychain` | [Upload Flow Encrypted Keychain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#upload_flow_encrypted_keychain) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/flows/{flow-luid}/permissions` | [Replace Content Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_permissions_for_content) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/flows/{flow-luid}/retrieveKeychain` | [Download Flow Encrypted Keychain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_flow_encrypted_keychain) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/lens/{lens-Luid}/permissions` | [List Ask Data Lens Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_ask_data_lens_permissionss) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/lenses/{lens-luid}/permissions` | [Add Ask Data Lens Permissions - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_ask_data_lens_permissions) | Retired |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/lenses/{lens-luid}/permissions/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Ask Data Lens Permission - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_ask_data_lens_permission) | Retired |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/lenses/{lens-luid}/permissions/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Ask Data Lens Permission - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_ask_data_lens_permission) | Retired |
| `POST` | `/api/{api-version}/sites/{site-luid}/metadataSuggestions` | [Get Metadata Suggestion](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_metadata_suggestion) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/metrics/{metric-luid}/data` | [Get Metric Data - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_metric_data) | Retired |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}` | [Delete Project](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_project) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/databases` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/databases` | [Replace Project's Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_default_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/databases` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/databases/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/databases/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/dataroles` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/dataroles` | [Replace Project's Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_default_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/dataroles` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/dataroles/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/dataroles/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/datasources` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/datasources` | [Replace Project's Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_default_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/datasources` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/datasources/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/datasources/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/flows` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/flows` | [Replace Project's Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_default_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/flows` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/flows/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/flows/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/lenses` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/lenses` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/lenses/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/lenses/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/metrics` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/metrics` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/metrics/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/metrics/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/tables` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/tables` | [Replace Project's Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_default_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/tables` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/tables/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/tables/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/virtualconnections` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/virtualconnections` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/virtualconnections/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/virtualconnections/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/workbooks` | [List Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_default_permissions) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/workbooks` | [Replace Project's Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_default_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/workbooks` | [Add Default Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_default_permissions) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/workbooks/groups/{group-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/default-permissions/workbooks/users/{user-luid}/{capability-name}/{capability-mode}` | [Delete Default Permission](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_default_permission) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/projects/{project-luid}/permissions` | [Replace Content Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_permissions_for_content) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/scimConfigurations` | [List SCIM Configurations](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_scim_configurations) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/scimConfigurations` | [Create SCIM Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_scim_configuration) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/scimConfigurations/{scim-configuration-id}` | [Delete SCIM Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_scim_configuration) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/scimConfigurations/{scim-configuration-id}` | [Get SCIM Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_scim_configuration) |  |
| `PATCH` | `/api/{api-version}/sites/{site-luid}/scimConfigurations/{scim-configuration-id}` | [Update SCIM Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_scim_configuration) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/scimConfigurations/{scim-configuration-id}/apiToken` | [Delete SCIM Token](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_scim_token) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/scimConfigurations/{scim-configuration-id}/apiToken` | [Create SCIM Token](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_scim_token) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/settings/extensions` | [List Tableau extensions site settings](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_tableau_extensions_site_settings) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/settings/extensions` | [Update Tableau extensions site settings](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_tableau_extensions_site_settings) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/settings/mobilesecuritysettings` | [Get Mobile Security Settings for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_mobile_security_settings_for_site) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/site-auth-configurations` | [List Authentication Configurations for Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_authentication_configurations_site) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/site-oidc-configuration` | [Get OpenID Connect Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_openid_connect_configuration) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/site-oidc-configuration` | [Create OpenID Connect Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_openid_connect_configuration) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/site-oidc-configuration` | [Update OpenID Connect Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_openid_connect_configuration) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/tasks/flows` | [Create Cloud Flow Task](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_cloud_flow_task) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}/users/{user-luid}/personal-access-tokens` | [List Personal Access Tokens](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#list_personal_access_tokens) |  |
| `DELETE` | `/api/{api-version}/sites/{site-luid}/users/{user-luid}/personal-access-tokens/{pat-name}` | [Revoke Personal Access Token](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#revoke_personal_access_token) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/users/{user-luid}/retrieveSavedCreds` | [Download User Credentials](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_user_credentials) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/users/{user-luid}/uploadSavedCreds` | [Upload User Credentials](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#upload_user_credentials) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/views/{view-luid}/permissions` | [Replace Content Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_permissions_for_content) |  |
| `PUT` | `/api/{api-version}/sites/{site-luid}/workbooks/{workbook-luid}/applyKeychain` | [Upload Workbook Encrypted Keychain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#upload_workbook_encrypted_keychain) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/workbooks/{workbook-luid}/permissions` | [Replace Content Permissions](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#replace_permissions_for_content) |  |
| `POST` | `/api/{api-version}/sites/{site-luid}/workbooks/{workbook-luid}/retrieveKeychain` | [Download Workbook Encrypted Keychain](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#download_workbook_encrypted_keychain) |  |
| `GET` | `/api/{api-version}/sites/{site-luid}customviews/{custom-view-luid}/pdf` | [Get Custom View PDF](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#get_custom_view_pdf) |  |
| `DELETE` | `/api/{api-version}/sites/{site-name}` | [Delete Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_site) | Cloud caveat |
| `GET` | `/api/{api-version}/sites/{site-name}` | [Query Site](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#query_site) |  |
| `GET` | `/api/{api-version}/tds/sites/{site-luid}/datasource/{datasource-luid}` | [Read Data Source Elements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#read_data_source_elements) |  |
| `POST` | `/api/{api-version}/tds/sites/{site-luid}/datasource/{datasource-luid}/workcopy` | [Create Work Copy](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#create_work_copy) |  |
| `DELETE` | `/api/{api-version}/tds/sites/{site-luid}/workcopy/{workcopy-luid}` | [Delete Work Copy Elements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#delete_work_copy_elements) |  |
| `GET` | `/api/{api-version}/tds/sites/{site-luid}/workcopy/{workcopy-luid}` | [Read Work Copy Elements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#read_work_copy_elements) |  |
| `POST` | `/api/{api-version}/tds/sites/{site-luid}/workcopy/{workcopy-luid}` | [Add Work Copy Elements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#add_work_copy_elements) |  |
| `PUT` | `/api/{api-version}/tds/sites/{site-luid}/workcopy/{workcopy-luid}` | [Update Work Copy Elements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_work_copy_elements) |  |
| `POST` | `/api/{api-version}/tds/sites/{site-luid}/workcopy/{workcopy-luid}/publish` | [Publish Work Copy](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#publish_work_copy) |  |
| `PATCH` | `/api/{api_version}/sites/{site-id}/settings/notifications` | [Update User Notification Preferences](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm#update_user_notification_preferences) |  |

### Resource-versioned REST methods

These methods come from the public reference OpenAPI schema, not a schema successfully retrieved from Jala’s pod. Some API families are Server-specific or retired.


#### Analytics Extensions Settings Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `GET` | `/api/-/settings/server/extensions/analytics` | [Get enabled state of analytics extensions on server](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_getAnalyticsExtensionsServerSettings) | Cloud caveat |
| `PUT` | `/api/-/settings/server/extensions/analytics` | [Enable or disable analytics extensions on server](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_updateAnalyticsExtensionsServerSettings) | Cloud caveat |
| `GET` | `/api/-/settings/site/extensions/analytics` | [Get enabled state of analytics extensions on site](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_getAnalyticsExtensionsSiteSettings) |  |
| `PUT` | `/api/-/settings/site/extensions/analytics` | [Update enabled state of analytics extensions on site](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_updateAnalyticsExtensionsSiteSettings) |  |
| `GET` | `/api/-/settings/site/extensions/analytics/connections` | [List analytics extension connections on site](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_getAnalyticsExtensionsConnections) |  |
| `POST` | `/api/-/settings/site/extensions/analytics/connections` | [Add analytics extension connection to site](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_addAnalyticsExtensionsConnection) |  |
| `DELETE` | `/api/-/settings/site/extensions/analytics/connections/{connection_luid}` | [Delete analytics extension connection from site](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_deleteAnalyticsExtensionsConnection) |  |
| `GET` | `/api/-/settings/site/extensions/analytics/connections/{connection_luid}` | [Get analytics extension details](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_getAnalyticsExtensionsConnection) |  |
| `PUT` | `/api/-/settings/site/extensions/analytics/connections/{connection_luid}` | [Update analytics extension connection of site](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_updateAnalyticsExtensionsConnection) |  |
| `GET` | `/api/-/settings/site/extensions/analytics/workbooks/{workbook_luid}/connections` | [List analytics extension connections of workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_getConnectionOptionsForWorkbook) |  |
| `DELETE` | `/api/-/settings/site/extensions/analytics/workbooks/{workbook_luid}/selected_connection` | [Remove current analytics extension connection for workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_deleteConnectionFromWorkbook) |  |
| `GET` | `/api/-/settings/site/extensions/analytics/workbooks/{workbook_luid}/selected_connection` | [Get current analytics extension for workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_getSelectedConnectionForWorkbook) |  |
| `PUT` | `/api/-/settings/site/extensions/analytics/workbooks/{workbook_luid}/selected_connection` | [Update analytics extension for workbook](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AnalyticsExtensionsService_updateWorkbookWithConnection) |  |

#### Ask Data Lens Methods - Retired

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `GET` | `/api/-/askdata/lenses` | [List ask data lenses in site - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/LensService_listLenses) | Retired |
| `POST` | `/api/-/askdata/lenses` | [Create ask data lens - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/LensService_createLens) | Retired |
| `POST` | `/api/-/askdata/lenses/import` | [Import ask data lens - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/LensService_importLens) | Retired |
| `DELETE` | `/api/-/askdata/lenses/{lens_id}` | [Delete ask data lens - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/LensService_deleteLens) | Retired |
| `GET` | `/api/-/askdata/lenses/{lens_id}` | [Get ask data lens - Retired in API 3.22](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/LensService_getLens) | Retired |

#### Collections Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `DELETE` | `/api/-/collections` | [Delete collections](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/deleteCollections) |  |
| `GET` | `/api/-/collections` | [List collections](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/getCollections) |  |
| `POST` | `/api/-/collections` | [Create a collection](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/createCollection) |  |
| `POST` | `/api/-/collections/batchUpdate` | [Batch update collections](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/batchUpdateCollections) |  |
| `DELETE` | `/api/-/collections/{luid}` | [Delete collections](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/deleteCollections_1) |  |
| `GET` | `/api/-/collections/{luid}` | [Get details of a collection](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/getCollection) |  |
| `GET` | `/api/-/collections/{luid}/items` | [List items in a collection](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/getCollectionItems) |  |
| `POST` | `/api/-/collections/{luid}/items/batchCreate` | [Add items to a collection](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/addCollectionItems) |  |
| `POST` | `/api/-/collections/{luid}/items/batchDelete` | [Remove items from a collection](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/removeCollectionItems) |  |
| `PATCH` | `/api/-/collections/{luid}/orderItems` | [Reorder items in a collection](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/reorderItems) |  |

#### Content Exploration Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `POST` | `/api/-/content/usage-stats` | [Get batch content usage statistics](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/UsageStatsService_BatchGetUsage) |  |
| `GET` | `/api/-/content/usage-stats/{type}/{luid}` | [Get usage statistics for content item](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/UsageStatsService_GetUsageStats) |  |
| `GET` | `/api/-/search` | [Get content search results](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/ContentExplorationService_getSearch) |  |
| `GET` | `/api/-/suggestions` | [Get Content Suggestions](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/ContentExploration_getSuggestions) |  |

#### Custom Domain Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `DELETE` | `/api/-/customdomains/settings/site/{site_luid}` | [Delete custom domain settings](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/CustomDomainsService_deleteSiteCustomDomainSettings) |  |
| `GET` | `/api/-/customdomains/settings/site/{site_luid}` | [Get custom domain settings](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/CustomDomainsService_getSiteCustomDomainSettings) |  |
| `POST` | `/api/-/customdomains/settings/site/{site_luid}` | [Create custom domain settings](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/CustomDomainsService_createSiteCustomDomainSettings) |  |
| `PUT` | `/api/-/customdomains/settings/site/{site_luid}` | [Update custom domain settings](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/CustomDomainsService_updateSiteCustomDomainSettings) |  |
| `GET` | `/api/-/customdomains/site/{site_luid}` | [Get Custom Domain Name](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/CustomDomainsService_getSiteCustomDomain) |  |

#### Dashboard Extensions Settings Methods - Retired

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `GET` | `/api/-/settings/server/extensions/dashboard` | [List settings for dashboard extensions on server - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_getDashboardExtensionsServerSettings) | Retired |
| `PUT` | `/api/-/settings/server/extensions/dashboard` | [Update dashboard extensions settings of server - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_updateDashboardExtensionsServerSettings) | Retired |
| `GET` | `/api/-/settings/server/extensions/dashboard/blockListItems` | [List blocked dashboard extensions on server - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_getDashboardExtensionsBlockListItems) | Retired |
| `POST` | `/api/-/settings/server/extensions/dashboard/blockListItems` | [Block dashboard extension on server - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_createDashboardExtensionsBlockListItem) | Retired |
| `DELETE` | `/api/-/settings/server/extensions/dashboard/blockListItems/{block_list_item_luid}` | [Unblock dashboard extension on server - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_deleteDashboardExtensionsBlockListItem) | Retired |
| `GET` | `/api/-/settings/server/extensions/dashboard/blockListItems/{block_list_item_luid}` | [Get blocked dashboard extension on server - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_getDashboardExtensionsBlockListItem) | Retired |
| `GET` | `/api/-/settings/site/extensions/dashboard` | [List dashboard extension settings of site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsSiteSettingsService_getDashboardExtensionsSiteSettings) | Retired |
| `PUT` | `/api/-/settings/site/extensions/dashboard` | [Update dashboard extension settings of site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsSiteSettingsService_updateDashboardExtensionsSiteSettings) | Retired |
| `GET` | `/api/-/settings/site/extensions/dashboard/safeListItems` | [List allowed dashboard extensions on site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_getDashboardExtensionsSafeListItems) | Retired |
| `POST` | `/api/-/settings/site/extensions/dashboard/safeListItems` | [Allow dashboard extension on site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsServerSettingsService_createDashboardExtensionsSafeListItem) | Retired |
| `DELETE` | `/api/-/settings/site/extensions/dashboard/safeListItems/{safe_list_item_luid}` | [Disallow dashboard extension on site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsSiteSettingsService_deleteDashboardExtensionsSafeListItem) | Retired |
| `GET` | `/api/-/settings/site/extensions/dashboard/safeListItems/{safe_list_item_luid}` | [Get allowed dashboard extension on site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsSiteSettingsService_getDashboardExtensionsSafeListItem) | Retired |
| `PUT` | `/api/-/settings/site/extensions/dashboard/safeListItems/{safe_list_item_luid}` | [Update settings for allowed dashboard extension on site - Retired in API 3.21](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/DashboardExtensionsSiteSettingsService_updateDashboardExtensionsSafeListItem) | Retired |

#### Identity Pools Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `GET` | `/api/-/authn-service/auth-configurations` | [List Authentication Configurations on Server](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_ListAuthConfigurations) | Cloud caveat |
| `POST` | `/api/-/authn-service/auth-configurations` | [Create Authentication Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_RegisterAuthConfiguration) | Cloud caveat |
| `DELETE` | `/api/-/authn-service/auth-configurations/{id}` | [Delete Authentication Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_DeleteAuthConfiguration) | Cloud caveat |
| `PUT` | `/api/-/authn-service/auth-configurations/{id}` | [Update Authentication Configuration](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_UpdateAuthConfiguration) | Cloud caveat |
| `GET` | `/api/-/authn-service/identity-pools` | [List Identity Pools](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_ListIdentityPools) | Cloud caveat |
| `POST` | `/api/-/authn-service/identity-pools` | [Create Identity Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_RegisterIdentityPool) | Cloud caveat |
| `DELETE` | `/api/-/authn-service/identity-pools/{uuid}` | [Delete Identity Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_DeleteIdentityPool) | Cloud caveat |
| `GET` | `/api/-/authn-service/identity-pools/{uuid}` | [Get Identity Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_FindIdentityPoolByUuid) | Cloud caveat |
| `PUT` | `/api/-/authn-service/identity-pools/{uuid}` | [Update Identity Pool](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_UpdateIdentityPool) | Cloud caveat |
| `GET` | `/api/-/authn-service/identity-stores` | [List Identity Stores](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_ListIdentityStoresTAG) | Cloud caveat |
| `POST` | `/api/-/authn-service/identity-stores` | [Configure Identity Store](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_RegisterIdentityStoreTAG) | Cloud caveat |
| `DELETE` | `/api/-/authn-service/identity-stores/{id}` | [Delete Identity Store](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AuthnService_DeleteIdentityStoreTAG) | Cloud caveat |

#### Pulse Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `GET` | `/api/-/pulse/alerts` | [List site alerts](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/AlertService_ListAlerts) |  |
| `GET` | `/api/-/pulse/definitions` | [List metric definitions](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_ListDefinitions) |  |
| `POST` | `/api/-/pulse/definitions` | [Create metric definition](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_CreateDefinition) |  |
| `GET` | `/api/-/pulse/definitions/tags` | [Lists all definition tags for the site.](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_ListDefinitionTags) |  |
| `DELETE` | `/api/-/pulse/definitions/{definition_id}` | [Delete metric definition](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_DeleteDefinition) |  |
| `GET` | `/api/-/pulse/definitions/{definition_id}` | [Get metric definition](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_GetDefinition) |  |
| `PATCH` | `/api/-/pulse/definitions/{definition_id}` | [Update metric definition](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_UpdateDefinition) |  |
| `GET` | `/api/-/pulse/definitions/{definition_id}/metrics` | [List metrics in definition](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_ListMetrics) |  |
| `GET` | `/api/-/pulse/definitions:batchGet` | [Batch list metric definitions (few)](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_BatchGetDefinitions) |  |
| `POST` | `/api/-/pulse/definitions:batchGet` | [Batch list metric definitions (many)](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_BatchGetDefinitionsByPost) |  |
| `GET` | `/api/-/pulse/entitlements` | [Get site entitlements](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_GetEntitlements) |  |
| `POST` | `/api/-/pulse/images/metricCard` | [Generate metric card image](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/ImageService_GenerateMetricCardImage) |  |
| `POST` | `/api/-/pulse/insights/ban` | [Generate current metric value insight bundle](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GenerateInsightBundleBAN) |  |
| `POST` | `/api/-/pulse/insights/basic` | [Generate basic insight bundle](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GenerateInsightBundleBasic) |  |
| `POST` | `/api/-/pulse/insights/breakdown` | [Generate breakdown insight bundle](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GenerateInsightBundleBreakdown) |  |
| `POST` | `/api/-/pulse/insights/brief` | [Generate insight brief](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/EmbeddingsService_GenerateInsightBrief) |  |
| `POST` | `/api/-/pulse/insights/detail` | [Generate detail insight bundle](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GenerateInsightBundleDetail) |  |
| `POST` | `/api/-/pulse/insights/exploration` | [Generate exploration insight bundle](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GenerateInsightBundleExploration) |  |
| `POST` | `/api/-/pulse/insights/springboard` | [Generate springboard insight bundle](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GenerateInsightBundleSpringboard) |  |
| `POST` | `/api/-/pulse/measurementPeriods` | [List metric definition measurement periods](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseInsightsService_GetMeasurementPeriods) |  |
| `POST` | `/api/-/pulse/metrics` | [Create metric](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_CreateMetric) |  |
| `DELETE` | `/api/-/pulse/metrics/{metric_id}` | [Delete metric](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_DeleteMetric) |  |
| `GET` | `/api/-/pulse/metrics/{metric_id}` | [Get metric](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_GetMetric) |  |
| `PATCH` | `/api/-/pulse/metrics/{metric_id}` | [Update metric](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_UpdateMetric) |  |
| `POST` | `/api/-/pulse/metrics/{metric_id}/tag` | [Create metric tag for user](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_CreateTag) |  |
| `DELETE` | `/api/-/pulse/metrics/{metric_id}/tag/{tag_id}` | [Delete metric tag](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_DeleteTag) |  |
| `GET` | `/api/-/pulse/metrics:batchGet` | [Batch list metrics (few)](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_BatchGetMetrics) |  |
| `POST` | `/api/-/pulse/metrics:batchGet` | [Batch list metrics (many)](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_BatchGetMetricsByPost) |  |
| `GET` | `/api/-/pulse/metrics:followedMetricsGroups` | [List followed metrics groups](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_ListFollowedMetricsGroups) |  |
| `POST` | `/api/-/pulse/metrics:getOrCreate` | [Get or create metric](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/MetricQueryService_GetOrCreateMetric) |  |
| `GET` | `/api/-/pulse/metrics:recommended` | [Gets recommended metrics](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_GetRecommendedMetrics) |  |
| `GET` | `/api/-/pulse/subscriptions` | [List subscriptions](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_ListSubscriptions) |  |
| `POST` | `/api/-/pulse/subscriptions` | [Create subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_CreateSubscription) |  |
| `DELETE` | `/api/-/pulse/subscriptions/{id}` | [Delete Pulse subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_DeleteSubscription) |  |
| `GET` | `/api/-/pulse/subscriptions/{id}` | [Get Pulse subscription](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_GetSubscription) |  |
| `POST` | `/api/-/pulse/subscriptions:batchCreate` | [Batch create Pulse subscriptions](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_BatchCreateSubscriptions) |  |
| `GET` | `/api/-/pulse/subscriptions:batchGet` | [Batch get Pulse subscriptions](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_BatchGetSubscriptions) |  |
| `GET` | `/api/-/pulse/subscriptions:batchGetMetricFollowerCounts` | [Batch get Pulse subscriber counts](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_BatchGetMetricFollowerCounts) |  |
| `GET` | `/api/-/pulse/user/preferences` | [List Pulse user preferences](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_GetUserPreferences) |  |
| `PATCH` | `/api/-/pulse/user/preferences` | [Update Pulse user preferences](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/PulseSubscriptionService_UpdateUserPreferences) |  |

#### Tableau Knowledge Graph Methods

| Method | Path pattern | Official operation / schema | Doc note |
| --- | --- | --- | --- |
| `POST` | `/api/v1/knowledge/edges/search` | [List edges around a node](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/search_edges) |  |
| `GET` | `/api/v1/knowledge/graphs` | [List knowledge graphs](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/list_graphs) |  |
| `POST` | `/api/v1/knowledge/nodes/search` | [Search graph nodes](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/search_nodes) |  |
| `GET` | `/api/v1/knowledge/nodes/{node_id}` | [Get a node by ID](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/get_node) |  |
| `GET` | `/api/v1/knowledge/nodes/{node_id}/impact` | [Get the downstream impact of a node](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/get_node_impact) |  |
| `GET` | `/api/v1/knowledge/nodes/{node_id}/lineage` | [Get the lineage of a node](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/get_lineage) |  |
| `POST` | `/api/v1/knowledge/nodes/{node_id}/semantic-contexts/search` | [Search business preferences for a node](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/search_node_semantic_contexts) |  |
| `POST` | `/api/v1/knowledge/semantic-contexts` | [Create a business preference](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/create_semantic_context) |  |
| `POST` | `/api/v1/knowledge/semantic-contexts/search` | [Search business preferences](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/search_semantic_contexts) |  |
| `DELETE` | `/api/v1/knowledge/semantic-contexts/{ctx_id}` | [Delete a business preference](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/delete_semantic_context) |  |
| `PATCH` | `/api/v1/knowledge/semantic-contexts/{ctx_id}` | [Update a business preference](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/update_semantic_context) |  |
| `POST` | `/api/v1/knowledge/sources/search` | [List knowledge sources](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/search_sources) |  |
| `POST` | `/api/v1/knowledge/suggestions/search` | [Get graph-health suggestions](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html#operation/search_suggestions) |  |

## Metadata GraphQL

`/api/metadata/graphql` is the single GraphQL API path; documented transports are `POST` with JSON or GraphQL content, and `GET` with a URL-encoded `query` parameter. Fields and selections are query operations inside that endpoint, not separate HTTP paths. `/metadata/graphiql/` is an interactive explorer UI. Use the published type schema to build queries and distinguish Metadata object IDs from REST LUIDs. [Metadata start guide](https://help.tableau.com/current/api/metadata_api/en-us/docs/meta_api_start.html), [authentication](https://help.tableau.com/current/api/metadata_api/en-us/docs/meta_api_auth.html), [Query schema](https://help.tableau.com/current/api/metadata_api/en-us/reference/query.doc.html).

**Current Cloud licensing caveat:** official documentation states that Data Management is required for Tableau Cloud Metadata API starting in October 2026; existing use without it may continue until June 2027. It is enabled for Cloud sites with Data Management, with a one-time Catalog enablement step potentially needed for sites upgraded from Standard. Do not infer Jala's entitlement from the presence of Catalog UI code. [Current Metadata API requirements](https://help.tableau.com/current/api/metadata_api/en-us/docs/meta_api_start.html).

The following 98 query-root fields were extracted from the official current Query schema. Schema presence is not an account's visibility grant and can include deprecated product objects. The `Connection` forms provide paginated traversal. Custom SQL metadata is represented by `CustomSQLTable`; arbitrary SQL execution and Prep document edits are outside this metadata query contract. [Query root](https://help.tableau.com/current/api/metadata_api/en-us/reference/query.doc.html), [CustomSQLTable](https://help.tableau.com/current/api/metadata_api/en-us/reference/customsqltable.doc.html).

```text
fields  datasources  tables  views
databases  metricDefinitions  publishedDatasources  customSQLTables
datasourceFilters  parameters  binFields  calculatedFields
columnFields  combinedFields  combinedSetFields  datasourceFields
groupFields  setFields  hierarchyFields  tableauSites
tableauUsers  tags  genericLabels  dataQualityWarnings
dataQualityCertifications  columns  workbooks  sheets
dashboards  embeddedDatasources  askDataExtensions  lenses
lensFields  flows  flowFieldInputFields  flowColumnInputFields
flowColumnOutputFields  flowFieldOutputFields  flowOutputSteps  dataClouds
databaseServers  cloudFiles  files  webDataConnectors
databaseTables  tableAdditionalDetailses  virtualConnections  virtualConnectionTables
metrics  fieldsConnection  datasourcesConnection  tablesConnection
viewsConnection  databasesConnection  metricDefinitionsConnection  publishedDatasourcesConnection
customSQLTablesConnection  datasourceFiltersConnection  parametersConnection  binFieldsConnection
calculatedFieldsConnection  columnFieldsConnection  combinedFieldsConnection  combinedSetFieldsConnection
datasourceFieldsConnection  groupFieldsConnection  setFieldsConnection  hierarchyFieldsConnection
tableauSitesConnection  tableauUsersConnection  tagsConnection  genericLabelsConnection
dataQualityWarningsConnection  dataQualityCertificationsConnection  columnsConnection  workbooksConnection
sheetsConnection  dashboardsConnection  embeddedDatasourcesConnection  askDataExtensionsConnection
lensesConnection  lensFieldsConnection  flowsConnection  flowFieldInputFieldsConnection
flowColumnInputFieldsConnection  flowColumnOutputFieldsConnection  flowFieldOutputFieldsConnection  flowOutputStepsConnection
dataCloudsConnection  databaseServersConnection  cloudFilesConnection  filesConnection
webDataConnectorsConnection  databaseTablesConnection  tableAdditionalDetailsesConnection  virtualConnectionsConnection
virtualConnectionTablesConnection  metricsConnection
```

## VizQL Data Service (VDS)

The official schema linked for the latest Cloud/Server release at this snapshot is schema version `20262.0`. Its server prefix is `/api/v1/vizql-data-service`; use that prefix when combining the operation paths below. This reference contains five operations. The table is documentation evidence; the specific read-metadata and bounded query-datasource payloads tested above are live verified. The other operations and untested payload variants remain tenant-unverified. [Official schema selector](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_openapi_schema.html), [pinned first-party schema](https://github.com/tableau/VizQL-Data-Service/blob/a739ce90dcee59c134aac531f3aa8d978d829eea/VizQLDataServiceOpenAPISchema.json).

VDS requires access to the datasource and its API Access permission. Its query language addresses Tableau fields, expressions, filters and model semantics; it does not authorize bypassing datasource permissions or editing a Prep flow's saved source SQL. [VDS configuration and permissions](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_configuration.html), [VDS overview](https://help.tableau.com/current/api/vizql-data-service/en-us/).

Workbook queries additionally require a published workbook and View, API Access and Full Data Query capabilities; an upstream published datasource requires View, API Access and Connect. The documented workbook-session integration obtains `X-Session-Id`, a Cloud `Global-Session-Header`, and the workbook datasource ID from an interactive session. That workbook-session handoff remains unverified here. The separate published-datasource integration above succeeded with session cookies and the matching XSRF header; a session-cookie-only VDS request was not isolated. [Workbook permissions and session context](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_configuration.html).

| Method | Full path | Operation ID | Purpose |
| --- | --- | --- | --- |
| `POST` | `/api/v1/vizql-data-service/get-datasource-model` | `GetDatasourceModel` | Request data source model |
| `POST` | `/api/v1/vizql-data-service/list-supported-functions` | `ListSupportedFunctions` | List supported Tableau functions for a datasource |
| `POST` | `/api/v1/vizql-data-service/query-datasource` | `QueryDatasource` | Query data source |
| `POST` | `/api/v1/vizql-data-service/read-metadata` | `ReadMetadata` | Request data source metadata |
| `GET` | `/api/v1/vizql-data-service/simple-request` | `SimpleRequest` | Send a simple request |

## SCIM: separate provisioning service

SCIM's base is `https://scim.online.tableau.com/pods/{pod-id}/sites/{site-id}/scim/v2`, not the target pod origin. The Jala pod ID would be `prod-apsoutheast-a`; obtain the SCIM site identifier/base URL from the site's SCIM configuration rather than assuming every Tableau ID namespace is interchangeable. SCIM must be enabled, uses its own bearer token, and requires a supported identity-provider configuration. No SCIM token, setup or Jala access was tested here. [SCIM requirements](https://help.tableau.com/current/api/scim-api/en-us/index.html), [authentication](https://help.tableau.com/current/api/scim-api/en-us/docs/authentication.html), [users base URI](https://help.tableau.com/current/api/scim-api/en-us/docs/users.html).

Below are the 12 method/path signatures documented for users and groups, relative to that SCIM base. Multiple PATCH operations are distinguished by their request operations, not different endpoints. Query variants include filters, pagination, and attribute exclusion. [Users operations](https://help.tableau.com/current/api/scim-api/en-us/docs/users.html), [groups operations](https://help.tableau.com/current/api/scim-api/en-us/docs/groups.html).

| Method | Relative path | Resource operations |
| --- | --- | --- |
| `GET` | `/Groups` | List/filter groups |
| `POST` | `/Groups` | Create group |
| `DELETE` | `/Groups/{group-id}` | Delete group |
| `GET` | `/Groups/{group-id}` | Read group |
| `PATCH` | `/Groups/{group-id}` | Change name, add/remove members |
| `PUT` | `/Groups/{group-id}` | Replace group attributes |
| `GET` | `/Users` | List/filter users |
| `POST` | `/Users` | Create user |
| `DELETE` | `/Users/{user-id}` | Delete user |
| `GET` | `/Users/{user-id}` | Read user |
| `PATCH` | `/Users/{user-id}` | Change site role or license status |
| `PUT` | `/Users/{user-id}` | Replace user attributes |

## Cloud Manager: separate tenant administration

TCM is a separate administrative surface. Its reference advertises `https://cloudmanager.tableau.com`; it requires a cloud administrator role and separate authentication. A TCM PAT is not a site PAT; PAT login uses `POST /api/v1/pat/login`, and subsequent TCM calls use `x-tableau-session-token`. Current documentation also describes Unified Access Tokens and associated scopes. None of these credentials, roles or tenant identifiers has been verified for Jala. [TCM overview](https://help.tableau.com/current/api/cloud-manager/en-us/index.html), [authentication](https://help.tableau.com/current/api/cloud-manager/en-us/docs/authentication.html), [UAT scopes](https://help.tableau.com/current/api/cloud-manager/en-us/docs/unified_access_tokens.html).

For completeness, the official current TCM OpenAPI advertises 78 operations across 45 paths. The following are **separate-service documented operations**, not confirmed endpoints on the Jala pod. Full required inputs, role requirements and scopes are in each linked operation. [TCM reference](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html).


### Admin Profile Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/adminprofiles/capabilities` | [List admin profile capabilities](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/listAdminProfileCapabilities) |
| `GET` | `/api/v1/tenants/{tenantId}/adminprofiles` | [List admin profiles](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/listProfiles) |
| `POST` | `/api/v1/tenants/{tenantId}/adminprofiles` | [Create admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createAdminProfile) |
| `DELETE` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}` | [Delete admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteProfile) |
| `GET` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}` | [Get admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getProfile) |
| `PUT` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}` | [Update admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/updateProfile) |
| `DELETE` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}/sites` | [Remove admin profile from sites](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/unassignSites) |
| `GET` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}/sites` | [List sites with admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/listSites) |
| `POST` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}/sites` | [Assign admin profile to sites](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/assignSites) |
| `DELETE` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}/users` | [Remove users from admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/unassignUsers) |
| `GET` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}/users` | [List users with admin profile](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/listUsers) |
| `POST` | `/api/v1/tenants/{tenantId}/adminprofiles/{profileId}/users` | [Assign admin profile to users](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/assignUsers) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/{siteId}/adminprofiles` | [List admin profiles for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/listProfilesForSite) |

### Administrative Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/regions` | [List regions](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getRegions) |
| `PATCH` | `/api/v1/tenants/{tenantId}/acceptTermsAndConditions` | [Accept tenant terms and conditions](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/acceptTermsAndConditions) |
| `GET` | `/api/v1/tenants/{tenantId}/locations` | [List tenant locations](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getLocations) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/users/role-consumption` | [List user data for tenant sites](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getAllSitesAggregates) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/{siteId}/users/role-consumption` | [Get user data for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getSiteAggregate) |
| `GET` | `/api/v1/tenants/{tenantId}/users/license-consumption` | [Get user data for tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getTenantLicenseConsumption) |
| `GET` | `/api/v2/userinfo` | [Get session information](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUserInfoForSelf) |

### Authentication Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `POST` | `/api/v1/jwt/login` | [Sign in with unified access token JWT](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/jwtLogin) |
| `DELETE` | `/api/v1/pat` | [Revoke personal access token](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/revokePersonalAccessToken) |
| `GET` | `/api/v1/pat` | [List personal access tokens](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/listPersonalAccessToken) |
| `POST` | `/api/v1/pat` | [Create personal access token](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createPersonalAccessToken) |
| `POST` | `/api/v1/pat/login` | [Sign in with personal access token](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/personalAccessTokenLogin) |
| `GET` | `/api/v1/uat-configurations` | [List unified access token configurations](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUatConfigurations) |
| `POST` | `/api/v1/uat-configurations` | [Create unified access token configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createUatConfiguration) |
| `DELETE` | `/api/v1/uat-configurations/{configId}` | [Delete unified access token configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteUatConfiguration) |
| `GET` | `/api/v1/uat-configurations/{configId}` | [Get unified access token configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUatConfiguration) |
| `PUT` | `/api/v1/uat-configurations/{configId}` | [Update unified access token configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/updateUatConfiguration) |
| `DELETE` | `/api/v1/uat-revocations` | [Delete revoked unified access token JWT](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteRevocationRecord) |
| `GET` | `/api/v1/uat-revocations` | [List revoked unified access token JWTs](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUatRevocationRecords) |
| `POST` | `/api/v1/uat-revocations` | [Revoke unified access token JWT](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createUatRevocationRecords) |
| `DELETE` | `/api/v2/sessions` | [Sign out](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/revokeSessionId) |

### Capacity Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/tenants/{tenantId}/capacities` | [List capacities](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getCapacities) |
| `PATCH` | `/api/v1/tenants/{tenantId}/capacities` | [Update capacities](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/updateCapacities) |
| `GET` | `/api/v1/tenants/{tenantId}/metrics` | [List capacity metrics for tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getPaginatedMetricsForTenant) |
| `POST` | `/api/v1/tenants/{tenantId}/metrics` | [List capacity metrics for sites](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getScrolledMetricsForSite) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/{siteId}/metrics` | [Get capacity metrics for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getMetricsForSite) |

### Integration Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `DELETE` | `/api/v1/oauthclients` | [Delete client app](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteOAuthClientConfiguration) |
| `GET` | `/api/v1/oauthclients` | [List client apps](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getOAuthClientConfigurations) |
| `POST` | `/api/v1/oauthclients` | [Register client app](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createOAuthClientConfiguration) |
| `PUT` | `/api/v1/oauthclients` | [Update client app](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/updateOAuthClientConfiguration) |
| `POST` | `/api/v1/oauthclients/rotate-secret` | [Generate client app secret](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/rotateOAuthClientSecret) |

### Platform Data Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/tenants/{tenantId}/activitylog` | [List activity logs for tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getActivityLogFileListForTenant) |
| `POST` | `/api/v1/tenants/{tenantId}/activitylog` | [Get activity logs for tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getActivityLogForTenant) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/{siteId}/activitylog` | [List activity logs for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getSiteActivityLogListForSite) |
| `POST` | `/api/v1/tenants/{tenantId}/sites/{siteId}/activitylog` | [Get activity logs for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getActivityLogForSite) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/{siteId}/snapshots` | [List entity snapshots for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getSiteEntitySnapshotListForSite) |
| `POST` | `/api/v1/tenants/{tenantId}/sites/{siteId}/snapshots` | [Get entity snapshots for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getEntitySnapshotForSite) |

### Single Sign-on Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `POST` | `/api/v1/resources/authconfiguration` | [List authentication configurations](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getResourceAuthConfiguration) |
| `DELETE` | `/api/v1/resources/{resourceId}/oidcconfiguration` | [Delete OIDC configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteOIDCConfiguration) |
| `GET` | `/api/v1/resources/{resourceId}/oidcconfiguration` | [Get OIDC configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getOIDCConfiguration) |
| `PUT` | `/api/v1/resources/{resourceId}/oidcconfiguration` | [Create or update OIDC configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createOrUpdateOIDCConfiguration) |
| `DELETE` | `/api/v1/resources/{resourceId}/samlconfiguration` | [Delete SAML configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteSAMLConfiguration) |
| `GET` | `/api/v1/resources/{resourceId}/samlconfiguration` | [Get SAML configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getSAMLConfiguration) |
| `POST` | `/api/v1/resources/{resourceId}/samlconfiguration` | [Create SAML configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createSamlConfiguration) |
| `PUT` | `/api/v1/resources/{resourceId}/samlconfiguration` | [Update SAML configuration](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/updateSamlConfiguration) |
| `GET` | `/api/v1/resources/{resourceId}/samlconfiguration/adminlogs` | [List SAML logs](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getAdminLogs) |

### Site Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/tenants/{tenantId}/sites` | [List sites on tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getSites) |
| `POST` | `/api/v1/tenants/{tenantId}/sites` | [Create site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createSite) |
| `DELETE` | `/api/v1/tenants/{tenantId}/sites/{siteId}` | [Suspend site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteOrSuspendSite) |
| `GET` | `/api/v1/tenants/{tenantId}/sites/{siteId}` | [Get site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getSite) |
| `PATCH` | `/api/v1/tenants/{tenantId}/sites/{siteId}` | [Update license limit for site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/updateLicenseQuotaForSite) |
| `POST` | `/api/v1/tenants/{tenantId}/sites/{siteId}/project` | [Create project](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createProjectOnSite) |
| `PATCH` | `/api/v1/tenants/{tenantId}/sites/{siteId}/reactivate` | [Reactivate suspended site](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/reactivateSuspendedSite) |
| `PATCH` | `/api/v1/tenants/{tenantId}/sites/{siteId}/rename` | [Update site name and content url](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/renameSite) |

### Tenant Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/tenants/{tenantId}` | [Get tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getTenant) |

### User Methods

| Method | Path | Official operation |
| --- | --- | --- |
| `GET` | `/api/v1/tenants/{tenantId}/users` | [List users](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUsers) |
| `POST` | `/api/v1/tenants/{tenantId}/users` | [Add user](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/createUserWithMultiRole) |
| `POST` | `/api/v1/tenants/{tenantId}/users/bulk-import` | [Import users with .gzip](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/bulkUserImport) |
| `POST` | `/api/v1/tenants/{tenantId}/users/delete` | [Delete users](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteUsers) |
| `POST` | `/api/v1/tenants/{tenantId}/users/fetch-by-ids` | [Batch get tenant users](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUsersByUserIds) |
| `DELETE` | `/api/v1/tenants/{tenantId}/users/{userId}` | [Delete tenant user](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/deleteUser) |
| `GET` | `/api/v1/tenants/{tenantId}/users/{userId}` | [Get tenant user](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUser) |
| `PATCH` | `/api/v1/tenants/{tenantId}/users/{userId}` | [Update user on tenant](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/modifyUserWithMultiRole) |
| `GET` | `/api/v1/users/jobs/{jobId}` | [List status for user job](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getBulkOperationDetails) |
| `GET` | `/api/v1/users/{userName}` | [Get user information](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html#operation/getUserResourcesByUsername) |

## Verification rules for a future plugin

1. Authenticate using the intended mechanism and explicitly identify the surface: private browser-session API, supported REST token, Metadata, VDS, SCIM, or TCM. Do not silently fall back between them.
2. Verify safe read operations per feature: status, content type, response/error envelope, permission filtering, pagination, identifier namespaces, and expiry behavior. A generic bundle's route name alone is insufficient.
3. Classify side effects by operation semantics, not HTTP method. Many private reads use POST; preview executes datasource queries; draft writes alter authoring state; publishing changes saved content; run/output endpoints can materialize data.
4. For SQL preview, compare original and proposed node queries locally, bind the targeted node ID, request bounded samples, inspect nested execution errors, and avoid published-output run specifiers. Never treat HTTP 200 as validation success by itself.
5. Only save/publish on the user's explicit request. Preserve optimistic versions and existing connections/credentials. Re-read the published flow and compare all SQL and output definitions after an approved change. Restoration is another publish and creates a revision.
6. Stop and request browser login again on expiry for the initial on-demand design. Background refresh, scheduled operation, token exchange, multi-user storage and long-lived sessions remain unproven design work.

These are recommendations inferred from the session evidence and the distinct official authentication/permission contracts above, not additional claims that these mechanisms have all been tested.

## Collection method and reproducibility

Official references were collected on 16 December 2026. Classic REST extraction read each method heading's URI section, retained HTTP method and path, replaced marked placeholder spans with braces, stripped query strings for counting, deduplicated method/path pairs within a heading, and kept title-based retired markers. It retained aliases and different placeholder spellings rather than asserting semantic equivalence. New REST, VDS, and TCM operations were extracted from first-party OpenAPI `paths`, limited to HTTP method keys; GraphQL query fields came from the current published Query type. The tables are inventories, not generated client schemas.

The official [Tableau Postman repository](https://github.com/tableau/tableau-postman) was also inspected as a cross-check. Its collection snapshot contains 347 requests (326 unique literal method/raw-URL pairs), but includes historical families; it is not treated as newer or more complete than the current references. The repository directs users to its Salesforce Developers workspace for the latest collection. [Pinned collection source](https://github.com/tableau/tableau-postman/blob/0e23a1a5b78c4106c946adff42d1e3d3c955f920/Postman%20Collections/Tableau_REST_API.postman_collection.json).

### Snapshot fingerprints

These hashes identify the collected source bytes or extracted JSON snapshots, not deployed backend versions. Temporary files used for extraction were kept outside the repository under `/tmp/tableau-primary-research`; the Markdown is the durable research artifact.

| Source snapshot | SHA-256 |
| --- | --- |
| `rest-all.html` | `cd585e35c0238edc570e8d445f4118550113fd8aecc3d79982c9bb3b569406f6` |
| `rest-openapi.json` | `6ae2446a67a4924d28cdc2a0c52b032e8817415b947c6e7972045916b1f5ff7f` |
| `tableau-postman.json` | `9622e2108118ead226b94b5f847b69e2c141cf5e52fa017b568dce975646028a` |
| `tcm-openapi.json` | `934b6f20b22f65006234f4120d35a7832549399bb2135a82b42d50e2e4914760` |
| `vds.json` | `6ab50e34ef0721b0ff7bbea9c5506d84682d8a0c5f8f03fa0802a1c7d6a329fb` |

### Source catalogue

- [API/resource versions and instance schema discovery](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_versions.htm).
- [Classic REST all-methods reference](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref.htm): official method paths, request/response schemas and constraints.
- [Cloud Manager API](https://help.tableau.com/current/api/cloud-manager/en-us/index.html), [reference/OpenAPI](https://help.tableau.com/current/api/cloud-manager/en-us/reference/index.html), and [authentication](https://help.tableau.com/current/api/cloud-manager/en-us/docs/authentication.html).
- [Metadata start/requirements](https://help.tableau.com/current/api/metadata_api/en-us/docs/meta_api_start.html), [authentication](https://help.tableau.com/current/api/metadata_api/en-us/docs/meta_api_auth.html), [Query root](https://help.tableau.com/current/api/metadata_api/en-us/reference/query.doc.html), and [CustomSQLTable](https://help.tableau.com/current/api/metadata_api/en-us/reference/customsqltable.doc.html).
- [New REST OpenAPI reference](https://help.tableau.com/current/api/rest_api/en-us/REST/TAG/index.html): embedded OpenAPI 3.0 definition for resource-versioned APIs.
- [Official Tableau Postman repository](https://github.com/tableau/tableau-postman), pinned commit `0e23a1a5b78c4106c946adff42d1e3d3c955f920`.
- [REST requirements](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_requ.htm) and [REST authentication](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_auth.htm).
- [SCIM API](https://help.tableau.com/current/api/scim-api/en-us/index.html), [users](https://help.tableau.com/current/api/scim-api/en-us/docs/users.html), and [groups](https://help.tableau.com/current/api/scim-api/en-us/docs/groups.html).
- [VDS schema selector](https://help.tableau.com/current/api/vizql-data-service/en-us/docs/vds_openapi_schema.html) and [pinned schema source](https://github.com/tableau/VizQL-Data-Service/blob/a739ce90dcee59c134aac531f3aa8d978d829eea/VizQLDataServiceOpenAPISchema.json), official release ref `release-20262.0`.
