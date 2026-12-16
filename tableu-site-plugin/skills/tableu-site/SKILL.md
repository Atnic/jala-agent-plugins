---
name: tableu-site
description: Operate Tableau Cloud through session-based scripts to discover content and workflows, read datasource data or lineage, inspect and preview Prep SQL, download flows, and perform requested SQL saves or workflow runs.
---

# Tableu Site

## 1. Select the workflow

Resolve `<API>` to this skill's `scripts/tableu_api.py`, and `<PY>` to the
persistent runtime Python. Use `--help` for current flags. For a missing runtime,
missing/rejected session or requested connection replacement, use
`tableu-site-setup` and its [connection reference](references/connection.md).
Setup is complete only after session verification and a bounded read succeed.
Honor the selected browser/profile, site and account permissions; routine
operations use scripts after login.

Select `<SITE>` from the actual site content URL in `#/site/<SITE>/...`, for
example `dwiwahyu-dc8998a770`. Start with `sites list` for saved site metadata,
then pass `--site <SITE>` **before** every session/remote command:
`<PY> <API> --site dwiwahyu-dc8998a770 flows`. Site selection is explicit on each
operation; there is no shared active site. `contracts` is local and needs no
selector. For ambiguous targets, resolve the intended actual site before work.

| User intent | Start with | Read before proceeding |
| --- | --- | --- |
| List catalogs/project folders or workflows | `projects`, `flows` | [Content reads](references/reads.md) |
| Inspect a flow, steps or saved SQL | `flow`, `flow-outputs`, `flow-inspect` | [Content reads](references/reads.md) |
| Read published data or lineage | `data-metadata` → `data-query`, or `metadata-query` | [Data reads](references/reads.md#published-datasource-queries) |
| Inspect another menu/detail contract | `contracts --match <name-or-path>` → `rpc`/`read` | [Contract discovery](references/reads.md#other-menudetail-reads) |
| Test or save modified Prep SQL | `draft-for-flow` → `draft-read` → `sql-preview`/`sql-save` | [SQL workflow](references/sql.md) |
| Execute or investigate a workflow run | `flow-run`/`flow-status` | [Flow execution](references/flows.md) |
| Download the published Prep document | `flow-download` | [Export](references/reads.md#export) |

Project folders and database/table Catalog metadata are distinct. Resolve numeric
IDs versus LUIDs from results, and select SQL nodes by UUID rather than step name.
The local `contracts` command supplies verified request shapes without login;
read its matching method/path and replace resource placeholders before execution.

## 2. Keep the requested scope

Typed commands own their request construction and site verification. Generic
`rpc`/`read` accepts the verified read registry only. Use five sample rows by
default and follow pagination when the user asks for all content.

A read authorizes inspection. SQL preview executes to the selected node with a
cloned document; draft save, publication and output execution are separate
actions. For an already requested save/run, use its reviewable plan followed by
`--execute`; that flag does not require another permission question. Compare
saved and proposed SQL when requested. Connection updates and CSV/Excel/PDF/image
exports await verified implementations; report that gap for those requests.

## 3. Establish the outcome

Report returned data and pagination for reads; validation errors, schema and
sample for previews. For saves, distinguish draft saved, published and published
query verified. For runs, distinguish accepted, pending and terminal result.
An acknowledgment alone is not completion. Reference workflows define their
exact result fields and recovery paths.

A 401/login redirect needs fresh setup; a 403 can mean permissions or a disabled
feature. Reconcile uncertain run/save state before repeating an action; the
transport never retries. Fully quitting Chrome and long-lived sessions remain
unverified. Keep session headers/captures in private handoffs and native storage;
show only requested business data, never full connection documents or secrets.
