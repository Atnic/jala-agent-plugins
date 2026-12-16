# Prep SELECT inspection, preview and explicit save

Commands use `<PY>` and `<API>` resolved by the `tableu-site` skill.
Use the same actual `<SITE>` for draft lookup, preview, save and read-back.

Read for SQL work. Exported flow SQL and native editor SQL can differ in encoding;
use the fresh native draft wrapper as the editing source. Preserve every other
node, connection, output, credential embedding choice and thumbnail. Duplicate
human step names exist, so always bind a node UUID.

## Draft context

```bash
<PY> <API> --site <SITE> draft-for-flow --flow-luid <published-flow-luid>
<PY> <API> --site <SITE> draft-read --draft-luid <draft-luid>
```

Resolving an editor draft can create transient authoring state, as the native UI
does. It does not publish or run outputs. `draft-read` returns metadata and SQL
nodes without dumping the complete connection document. Keep another user's
concurrent authoring work in mind; do not open/modify unrelated drafts.

## Preview

```bash
<PY> <API> --site <SITE> sql-preview --draft-luid <draft-luid> --node-id <node-uuid> --sql-file proposed.sql --limit 5
```

The helper clones the native Loom document, replaces only this node's query,
and sends `.RunToNode` to `/flow-editor/api/flowOperations?draftLuid=...`.
It inspects execution errors and schema before requesting the bounded cache
sample. No draft save/autosave/publish or output-run request is made. HTTP 200
can contain FailedToStart and node errors. Exit 2 means the preview did not
report Finished without node errors; inspect the JSON result.

Use `--field-order context.json` if the deployed editor requires the observed
`{"fieldOrdering":["<field IDs>"]}` context. The helper omits that optional
field when none is provided; unknown asynchronous response shapes fail closed
instead of inventing a polling contract. Request fields must be adapted if the
private editor changes. Internal `hwmtableauinternal` columns can appear in the
native schema/sample.

One SELECT or SELECT-WITH statement is screened; stacked statements, DDL, DML
CTEs and SELECT-INTO are excluded. This is **not a database sandbox**: SELECT
functions can have effects under database permissions, and previews execute
source queries/use caches. Supply only the query the user requested, follow
the account's database access, and do not use preview to run outputs. A sample
limit bounds returned rows, not necessarily the full upstream computation.

## Review and save only when requested

```bash
<PY> <API> --site <SITE> sql-save --flow-id <numeric-id> --draft-luid <draft-luid> --node-id <node-uuid> --sql-file proposed.sql --expected-version <version>
```

The default reports original/proposed SQL and native version without writing.
For an explicitly requested **draft save**, add `--execute --backup <new-path>`.
For an explicitly requested change to the **published flow**, also add
`--publish`. Before any write, the helper requires the published export to expose
the complete native wrapper and match the current draft exactly. A dirty draft,
graph-only export or encoding difference stops publication before saving. This
prevents publishing another author's unrelated pending edits; unsupported exports
need further contract verification rather than bypassing the guard. A private SQL-only backup is required; its path must not already
exist. It contains the original query and identifiers/version, not the full
draft or connection credentials.

The helper verifies draft-to-flow identity and uses the fresh version in each
write. An expected-version mismatch or HTTP 409 stops; no blind retry or
automatic rollback is sent. After saving it re-reads the entire document and
requires it to equal the reviewed wrapper before publishing. If the server
normalizes it or another editor changes it, publication stops for review.

Publish preserves the original PNG/SVG and `credentialsEmbedMode: Implicit`,
and includes `draftLuid` query context even though the ID is in the path.
Missing metadata/thumbnails fail closed. The helper downloads the published
document for a query read-back; an encoding mismatch is explicitly reported
and must be inspected, not silently normalized or retried.

If a save was acknowledged but publish/read-back failed, the helper reports a
partial outcome: the draft may be changed, and published state must be checked.
Restoring the backup is a separately requested save/publish through the same
version guards. It creates another revision and must not overwrite concurrent
work. No output is run by saving or publishing through these commands.

Malformed post-save responses retain the uncertain `partial_save` outcome. A
published-query mismatch returns exit 2; inspect state before further writes.
