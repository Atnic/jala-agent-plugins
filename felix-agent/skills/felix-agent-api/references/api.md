# Agents API workflows

The CLI's `operations` command is the route catalog. Every remote command starts with `python3 <plugin-root>/scripts/manage.py --connection NAME`. The examples below show the remaining arguments. All commands return JSON; input/body files may use `-` to read stdin. Commands do not automatically retry writes.

## Connections

`connections add` opens a local form for the connection name, Felix URL and API Contact key. `connections setup` updates the selected named connection. Both verify the key using `agents.get`, then save it in the native OS credential store: macOS Keychain, Windows Credential Manager, or Linux Secret Service. They use an isolated `keyring` runtime as needed. A locked or unavailable store fails with a recovery message. There is no plaintext credential fallback. Enter secrets directly in the local form, using an Owner-generated API Contact key from the target instance's Contacts editor.

Local nonsecret connection metadata, lock files, and submission receipts live under `~/.local/share/jala-felix-agent`; `FELIX_AGENT_HOME` overrides that directory. This directory must belong to the current user. Unix directories/files are private; on Windows use a user-private directory with appropriate inherited ACLs. Receipts contain IDs, request hashes and idempotency keys, without prompt bodies or API keys. Do not delete receipts during unfinished work. Reimporting a connection creates a new receipt namespace; existing remote sessions remain accessible by their explicit IDs.

Use `connections list` without a connection to see saved names. `connections status` inspects local configuration; add `--check` for current API access. `connections forget` removes that local profile and credential; it does not revoke the Felix key or delete remote sessions. Rotating/revoking keys is Owner work. Each profile binds its saved credential to its verified URL; remote connections require HTTPS. Plain HTTP is allowed only on loopback. Mounted URL prefixes such as `https://host/felix/v1` are supported. Redirects are never followed with credentials.

## Conversations, waits and recovery

```sh
sessions start --input-file /absolute/prompt.txt --wait-seconds 20
sessions send --session-id session_UUID --input-file /absolute/follow-up.txt --wait-seconds 20
sessions wait --session-id session_UUID --turn-id turn_UUID --wait-seconds 20
sessions cancel --session-id session_UUID --turn-id turn_UUID --wait-seconds 20
```

Waits accept 0–300 seconds. A zero wait takes one status snapshot. Cancellation requests target active work; the optional turn ID identifies the turn to observe, not a server-side cancellation target. Acceptance alone does not prove cancellation, and queued input can survive it. Sending while work is active steers the session: it can cancel the interrupted turn and create a new one. The helper waits on the new turn, preserving the prior turn's separate outcome.

Creation returns a session after admission; no creation idempotency exists. On an uncertain failure, inspect `api sessions.list` and history before deciding to start again. The creation receipt records the returned session ID as soon as available. A failure before receiving that ID remains uncertain.

Message submission returns `202 {}` without a public request-to-turn lookup. The helper snapshots all prior turn IDs, persists a receipt, submits one keyed message, and binds only a single newly observed turn. Local locking coordinates this plugin's processes. Other clients/devices sharing the same Contact can still produce several candidates. Ambiguous results contain candidate IDs and no terminal claim; inspect history and use an explicit turn ID for subsequent waits.

The same helper invocation with an existing key and identical input resumes a saved result rather than sending another message:

```sh
sessions send --session-id session_UUID --input-file /absolute/same-input.txt --idempotency-key ORIGINAL_KEY
```

If the original submission outcome is uncertain, the command requires explicit `--retry-uncertain` before resending. Keep the same connection, session, key and input. The server deduplicates an admitted message under that key, including across restart; different input conflicts. New staged files may attach if the first attempt was never admitted. When recovering a key created outside this plugin, there may be no original turn baseline: inspect durable history instead of inferring a result. Cancellation rejects idempotency keys.

Turn terminal statuses are `completed`, `failed`, and `cancelled`; `waiting` and `in_progress` remain nonterminal. Session `idle`, stream EOF, or admission are insufficient evidence of success. Permission requests currently appear as prose in a completed turn without machine-readable pending approval. The Owner decides through Felix, and the caller may need to send another input to release that decision.

## Raw request bodies

`api sessions.create --body-file PATH` accepts the installed API's standard creation shape:

```json
{"agent_id":"agent_felix","environment":{"type":"none"},"input":"Prepare a report","metadata":{"project":"example"}}
```

`api events.send --session-id SESSION --body-file PATH --idempotency-key KEY` uses:

```json
{"events":[{"type":"agent.session.input.message","input":[{"role":"user","content":[{"type":"input_text","text":"Continue"}]}]}]}
```

Exactly one event is accepted. To cancel, use `{"events":[{"type":"agent.session.input.cancel"}]}` without a key. Raw requests return raw admission evidence; prefer the session helpers when waiting for the submitted work.

For images, use user-message arrays with `input_image` parts containing inline data URLs for PNG, JPEG, GIF or WebP. Remote image URLs are unsupported. Images/text combine into one turn. `sessions start/send --messages-file PATH` accepts this array directly. The deployed API enforces its own body and attachment limits; the inspected release limits JSON bodies to 4 MiB, despite the CLI's larger transport ceiling.

`api sessions.update --session-id SESSION --body-file PATH` with `{"metadata":{"project":"new"}}` replaces metadata; `{}` or `null` as metadata clears it. Omitting metadata preserves it. Agent/model/harness overrides are not supported by Felix's Agents API.

## Pagination, discovery and history

Cursor lists support `--query limit=100`, `--query order=asc`, and either `after=ID` or `before=ID`. Add `--all` for forward collection; use a single request for `before`. The sole-agent list accepts only `limit`, `order`, and `after`. Examples:

```sh
api agents.list
api agents.get --agent-id agent_felix
api sessions.list --query 'metadata[project]=example' --all
api turns.list --session-id session_UUID --query limit=100 --all
api turns.get --session-id session_UUID --turn-id turn_UUID
api turns.items --session-id session_UUID --turn-id turn_UUID --query order=asc --all
api items.list --session-id session_UUID --all
```

Session lists also accept `agent_id` and exact-match `metadata[key]=value` filters. File lists accept `purpose`. Artifact lists accept `environment_id`. Felix currently returns empty subagent and trace lists; individual subagent lookups return 404. The catalog includes these supported read surfaces while preserving that limitation.

## Files, environments and artifacts

```sh
api files.upload --file /absolute/report.csv --purpose user_data --expires-after 3600
api files.list --all
api files.get --file-id file_UUID
api files.download --file-id file_UUID --output /absolute/new-report.csv
api environment-files.stage --environment-id local_session_UUID --body-file /absolute/stage.json
api environment-files.list --environment-id local_session_UUID --all
api artifacts.list --session-id session_UUID --all
api artifacts.get --session-id session_UUID --artifact-id artifact_UUID
api artifacts.download --session-id session_UUID --artifact-id artifact_UUID --output /absolute/new-artifact.pdf
```

Upload purposes are `user_data`, `vision`, and `assistants`; optional expiry is 3600–2592000 seconds. Uploads are at most 5 MiB each. To attach a stored upload to the next input, stage it under that session's environment:

```json
{"type":"file_id","file_id":"file_UUID","path":"/workspace/input/report.csv"}
```

Alternatively, stage inline base64 with `{"type":"inline","data":"YQ==","path":"/workspace/input/a.txt"}`. The staging path must be an absolute file path under `/workspace/`. Staging alone does not submit another turn; send an input to announce newly staged files. These paths label inputs; they do not grant arbitrary remote filesystem access.

The environment ID is `local_` plus the session ID. Environment-file listing uses `page` with the response's inclusive `next` token, and optional exact `path`; `--all` handles this distinct pagination automatically. Felix exposes no environment creation or arbitrary environment filesystem browsing. Artifacts are published output files. Download them by the catalog's IDs; response links may be relative `/v1/.../content` URLs requiring authentication. Downloads require an explicit new local path, ignore response filenames, and preserve existing files. The client caps downloads at 200 MiB.

Deletion uses `api files.delete`, `api artifacts.delete`, or `api sessions.delete` with the corresponding IDs. Execute only the deletion the user requested. A busy session returns 409; decide whether to cancel based on the task before retrying deletion.

## Streaming

`api events.stream --session-id SESSION --seconds 20` subscribes to SSE for a bounded duration. `api sessions.create` also accepts a body containing `"stream":true`. Both collect at most 1000 events or 2 MiB, then reconcile durable session/turn resources. A disconnect or stream limit leaves execution running. If streaming creation disconnects before returning a session ID, inspect the session list; creation must not be blindly retried.

The API has no event replay or `Last-Event-ID`; reconnect by subscribing again and reconciling items/turns by stable IDs. Historical completed turns do not replay. Streams can remain open after idle, and text deltas depend on the configured Harness. Progress items omit raw commands, tool arguments, and logs. Use durable `turns.items` for final evidence, not concatenated deltas alone. Exactly `(silent)` is a successful reply callers may suppress.

## Contract sources

Implemented against the Felix Agents routes and guides at upstream commit `8f409d4ec4758a72a8ac7467bbae87b648e2ca38` (2026-12-02): [API sessions](https://github.com/frdteknikelektro/felix-agent/blob/8f409d4ec4758a72a8ac7467bbae87b648e2ca38/docs/agents/api-sessions.md), [API keys](https://github.com/frdteknikelektro/felix-agent/blob/8f409d4ec4758a72a8ac7467bbae87b648e2ca38/docs/agents/felix-api-keys.md), and [routes](https://github.com/frdteknikelektro/felix-agent/tree/8f409d4ec4758a72a8ac7467bbae87b648e2ca38/src/server/agents-api). Runtime access and supported operations remain dependent on the installed release and Contact permissions.
