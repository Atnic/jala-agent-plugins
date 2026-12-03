# OpenCode provider behavior

## Client and transport

Setup generates `providers.felix-agent-NAME` with `package: "@opencode/ai/providers/openai/responses"`, selected connection `/v1` base URL, and `settings.transport: "websocket"`. Its local model key and public `modelID` are `felix`, the server compatibility alias; this does not choose the Owner's backend model. The default model becomes `felix-agent-NAME/felix`.

OpenCode 2.3.2 is the server's tested WebSocket client. The inspected `@opencode/ai/providers/openai-compatible/responses` adapter is HTTP-only; adding a WebSocket setting to it does not enable WebSocket. For older clients, choose a compatible executable or explicitly test the HTTP option. Setup does not install OpenCode or patch adapters. An actual WebSocket upgrade/create must be observed before calling a native run WebSocket-verified; successful HTTP fallback proves HTTP only.

Felix's server fixes handle the previously reported normalization and overlap problems directly. Setup uses no shim and no fresh session header per request. Stable client session identity and eligible response IDs can preserve API/Harness session continuity. `store:false` hides public response retrieval while Felix retains durable continuation; it is not Zero Data Retention. An unavailable parent requires client-directed recovery with full context or a fresh conversation; setup does not rerun interrupted work. Upload size reductions do not establish inference-token savings, cost reductions, or guaranteed speedups. Each socket supports one active response. Concurrent client background requests and customized client profiles need their own verification.

## Config selection and preservation

`--config /absolute/opencode.jsonc` selects an explicit JSON/JSONC file for setup, status, launch and undo. Otherwise the helper honors `OPENCODE_CONFIG`, then the existing `opencode.json` or `opencode.jsonc` under `$XDG_CONFIG_HOME/opencode` (default `~/.config/opencode`), creating `opencode.json` when neither exists. If both exist, select one explicitly. The launcher passes the same path through `OPENCODE_CONFIG`; it refuses `OPENCODE_CONFIG_CONTENT` so that inline configuration cannot override the selected file unnoticed. OpenCode project configuration, profiles, and explicit `-m` arguments retain native precedence; inspect them if the effective provider differs. The helper configures global defaults, not a lock on client behavior.

Only the selected provider entry and default `model` are edited. Other config source, including JSONC comments and unrelated providers, stays intact. The private sibling `.felix-agent-CONFIG_FILENAME.json` tracks helper ownership, provider snapshots and prior model selection. Snapshots contain no API keys. Setup refuses conflicting/customized provider names, invalid or duplicate JSONC keys, incompatible objects, symlinks, discovery failures, credential failures, endpoint rotation during verification, and concurrent config edits. Ordinary multi-file write failures attempt rollback; a crash is not an atomic transaction. Inspect status after an interrupted write.

Undo removes a provider only if it still matches setup. An inactive provider can be removed without changing the current model. The original model is restored only while the current value still matches setup; later selections remain. An empty `providers` object and nonsecret state file may remain. Removing a connection from the native store does not remove its provider entry; use undo separately.

## Credential flow

Each provider declares one unique environment variable derived from the connection name. `run-opencode` loads only the selected credential and gives it to the child environment without a shell or a persisted bearer copy. Native OpenCode and its local child tools inherit that environment; use trusted local tools. The parent process environment stays unchanged. Launching OpenCode directly requires supplying that variable yourself; prefer the helper so rotated keys are loaded from the native store. The launcher inherits OpenCode output and returns its exit code. Never dump the child environment or enable credential-bearing debug logs when collecting evidence.

## Verification sources

The authoritative server [Responses guide](https://github.com/frdteknikelektro/felix-agent/blob/main/docs/agents/responses-api.md#native-client-setup) and [ADR-0074](https://github.com/frdteknikelektro/felix-agent/blob/main/docs/adr/0074-responses-websocket-transport.md) own transport, cancellation, continuation and tested-version evidence. Public client names, supported namespaces and call IDs round-trip through the server's declared mapping; `_client` suffix removal is not a client convention.
