# Felix API workflows

The CLI's `operations` command is the route catalog: Agents API conversations, plus the stateless Messages and Responses inference APIs. Every remote command starts with `python3 <plugin-root>/scripts/manage.py --connection NAME`. The examples below show the remaining arguments. All commands return JSON; input/body files may use `-` to read stdin. Commands do not automatically retry writes — including failed Messages and Responses POSTs, where an explicit identical resend (never an automatic retry) is the recovery path.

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

## Messages API (stateless, Anthropic-shaped)

The Messages API serves `POST /v1/messages` on the same connection and API Contact key as the Agents API; the CLI sends `Authorization: Bearer`, which Felix accepts alongside the `x-api-key` alias. There is no session handle: the client resends the full history on every request and Felix continues by exact-prefix matching over its stored transcript. The [Messages runtime contract](https://github.com/frdteknikelektro/felix-agent/blob/5bb710a0/docs/agents/messages-api.md) at upstream commit `5bb710a0` (2026-12-17) is authoritative; this section summarizes only what plugin users need operationally.

```sh
api messages.create --body-file /absolute/message.json
api messages.create-stream --body-file /absolute/message.json --seconds 60
api messages.count_tokens --body-file /absolute/count.json
```

A create body carries the required `model`, `messages`, and `max_tokens`:

```json
{"model":"<configured-model>","max_tokens":1024,"messages":[{"role":"user","content":"Write a report"}]}
```

- **Model pinning.** Current servers accept the Owner-configured model plus the public `felix` / `claude-felix` aliases (normalized to one request); no request can switch Harness or model. Learn the configured value from `api agents.get --agent-id agent_felix`, whose `model` field reports it. A mismatch is a pre-admission 400. `max_tokens` is required but enforced on no Harness; the server reports actual usage instead of truncating.
- **Anthropic mount.** The same Messages surface is served under `/anthropic/v1` for Anthropic-format clients: `api anthropic.models.list` returns the single `claude-felix` listing, and `api anthropic.messages.create` / `anthropic.messages.create-stream` / `anthropic.count_tokens` behave exactly like their `/v1` counterparts over one shared store. Claude Code setup uses this mount plus the advertised ID.
- **Continuation.** Resend the whole transcript. An exact duplicate replays the stored Message (same `id`) with no new execution; a stored prefix plus a user-only suffix continues the same conversation. Changed, missing, truncated, or fabricated history — or a prefix shared by several conversations — is a terminal 409 `conflict_error` with `x-should-retry: false`. Unlike Responses, divergence never resyncs. Surface `should_retry: false` from the CLI error details instead of retrying.
- **System role.** Since server `bbe8a9b2` ([frdteknikelektro/felix-agent#618](https://github.com/frdteknikelektro/felix-agent/pull/618)), `system`-role messages inside `messages[]` are folded into the top-level `system` channel (excluded from transcript hashes); older instances reject them with 400. Real Claude Code sends one per request, which is why direct Claude Code setup requires `bbe8a9b2` or later.
- **Client tools.** A turn may pause with `tool_use` blocks and `stop_reason: "tool_use"`. Execute them locally, then resend the full history appending the assistant `tool_use` blocks and a user message with matching text `tool_result` blocks. Forced `tool_choice` (`any` or a named tool) is a 400, and the declared `tools` catalogue cannot change while calls are outstanding.
- **Streaming.** `messages.create-stream` sets `stream: true` for you and collects standard Anthropic events (`message_start`, `content_block_start/delta/stop`, `message_delta`, `message_stop`, `ping`) into `result.events` with `stream_ended` and `stop_reason`. Text arrives as one final delta per block at completion, never per-token deltas. A mid-stream failure surfaces as a standard SSE `error` event.
- **Token counting.** `messages.count_tokens` always returns 400 `invalid_request_error` (unsupported) on current Harnesses and admits no work. Report it plainly as unsupported; never present an estimate as a count.
- **Idempotency.** `--idempotency-key KEY` is accepted on `messages.create` and `messages.create-stream`: an exact replay returns the stored response even after the conversation moved on, and the same key with different content is a terminal 409. The CLI still never retries a failed POST automatically.
- **Media and files.** Image and document blocks take raw base64 sources or `{"type":"file","file_id":"file_…"}`. To upload for a `file_id`, pass `--anthropic-version 2023-06-01` to `api files.upload`: the same route then returns the Anthropic file object (`file_…` id, `downloadable: false`, `expires_at: null`). Without that header the existing OpenAI-shaped upload is unchanged. Remote URL sources are never fetched. Perception of delivered media depends on the configured Harness (promised only for OpenCode images today; see the server contract's support matrix).
- **Errors.** One envelope everywhere: `{type:"error", error:{type, message}}`. The CLI surfaces the HTTP status and the Anthropic `error.type` as `error_type` in error details, plus `should_retry: false` where Felix marks a failure terminal.

## Responses API (stateless, OpenAI-shaped)

The Responses API serves `POST /v1/responses` plus retrieval, cancellation, and deletion of stored responses, on the same connection and key. The catalog covers the HTTP/SSE surface only; the WebSocket transport belongs to the native Codex/OpenCode provider setups. The [Responses runtime contract](https://github.com/frdteknikelektro/felix-agent/blob/5bb710a0/docs/agents/responses-api.md) is authoritative.

```sh
api responses.create --body-file /absolute/response.json
api responses.create-stream --body-file /absolute/response.json --seconds 60
api responses.get --response-id resp_…
api responses.cancel --response-id resp_… --body-file /absolute/empty.json
api responses.delete --response-id resp_…
```

- **Model alias.** `model` may be omitted or be any non-empty string; Felix ignores it, always runs the Owner-configured Harness and model, and returns `model: "felix"`. The alias never selects a backend model.
- **Continuation.** Pass the previous response `id` as `previous_response_id` to continue the same session, or send full history under a Codex/OpenCode-style binding. `store: false` hides GET retrieval (404) but its id can still continue the session — a Felix extension, not Zero Data Retention. Divergent full history resyncs the same session here, unlike Messages.
- **Client tools.** Declared `function` tools pause the response with `function_call` items. Return one `function_call_output` per call with `previous_response_id` set to the paused response; partial batches keep the remainder answerable, and new input without results abandons the rest.
- **Input parts.** One user message: text, `input_image`, and `input_file` parts, each inline as a base64 data URL or by `file_id` from `api files.upload`. Remote URLs return 400. Parts travel with one request only; resend them when a later turn needs them again.
- **Streaming and retries.** `responses.create-stream` collects the standard `response.*` events. To recover a dropped stream, repeat the create with the same `--idempotency-key` and `stream: true`. There is no `starting_after` resume and no automatic POST retry in the CLI.
- **Cancel and delete.** Cancellation takes an empty JSON body (`{}`) and applies to background responses; cancelling a completed response is a 409. `responses.delete` deletes the stored response, not the session behind it.

## Contract sources

Implemented against the Felix Agents routes and guides at upstream commit `8f409d4ec4758a72a8ac7467bbae87b648e2ca38` (2026-12-02): [API sessions](https://github.com/frdteknikelektro/felix-agent/blob/8f409d4ec4758a72a8ac7467bbae87b648e2ca38/docs/agents/api-sessions.md), [API keys](https://github.com/frdteknikelektro/felix-agent/blob/8f409d4ec4758a72a8ac7467bbae87b648e2ca38/docs/agents/felix-api-keys.md), and [routes](https://github.com/frdteknikelektro/felix-agent/tree/8f409d4ec4758a72a8ac7467bbae87b648e2ca38/src/server/agents-api). The Messages and Responses surfaces were added against upstream commit `5bb710a0` (2026-12-17): the [Messages runtime contract](https://github.com/frdteknikelektro/felix-agent/blob/5bb710a0/docs/agents/messages-api.md) and [PRD](https://github.com/frdteknikelektro/felix-agent/blob/5bb710a0/docs/prds/anthropic-messages-api-compatibility.md), and the [Responses runtime contract](https://github.com/frdteknikelektro/felix-agent/blob/5bb710a0/docs/agents/responses-api.md). Runtime access and supported operations remain dependent on the installed release and Contact permissions; older Felix instances answer Messages routes with 404 and refuse Claude Code setup until upgraded.
