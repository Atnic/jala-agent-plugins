# Codex provider behavior

Interactive Codex setup uses the shared `setup-client --client codex` form, which preselects Codex and lets the user choose a saved connection. The `setup-codex` command opens the same form for compatibility. Both configure a custom Responses provider, supply a model catalog, and activate the chosen provider while retaining other settings. The browser never receives the API key. `--connection NAME setup-codex --reuse-saved-key` is the direct activation path; there is no implicit saved default for ordinary Felix API requests.

The generated provider ID is `felix-agent-NAME`, its model ID is `felix`, and its default displayed name is `Felix`. Its URL is the selected connection's verified `/v1` base URL. The catalog `models_felix_agent_NAME.json` contains only that selected connection's model: selecting another instance's display label must not silently send requests through the active instance's key. To switch instances, activate the other connection through setup. Existing configured provider entries are retained.

## Credentials and authentication

The helper reads the key locally from macOS Keychain, Windows Credential Manager, or Linux Secret Service. It makes a read-only agent-discovery check against the selected URL. It does not send existing Codex settings to a server, inspect ChatGPT tokens, call a model during setup, or change Owner permissions. Codex's own requests authenticate as that API Contact.

The key is copied into `config.toml` as `experimental_bearer_token`, matching 9Router's current setup. This is a plaintext copy, protected by a private atomic file write (Unix mode 0600; Windows user-only ACL). Keep that file out of chat, logs and shared artifacts. The helper does not export keys into shell commands or environment variables. Refresh the configuration with setup after key rotation. Revoking the Felix key stops access; forgetting only the plugin's OS credential leaves Codex's existing copy on disk. `revert-codex` removes the corresponding provider without changing the OS credential.

Default `--auth-mode chatgpt` writes `forced_login_method="chatgpt"` and provider `requires_openai_auth=true`, keeping the 9Router desktop sign-in pattern alongside an explicit Felix bearer. API-only mode writes `forced_login_method="api"` and `requires_openai_auth=false`. ChatGPT mode may require signing into the intended account after restart. Account-dependent desktop features and every Codex release require their own verification; API-only native CLI behavior is covered by the optional integration test.

## Compatibility

Felix's Responses API accepts Codex's supported text/function profile and projects work through its Owner-configured Harness. The public model label does not select the backend provider or model. The generated catalog enables native client-side tool search with deferred MCP/app discovery, standard function tools and text input, with a conservative 256,000-token context budget; this is a client budget, not a claim about the Owner model's context capacity. Setup disables hosted web search and multi-agent tools and sets request retries to zero. Freeform patch tools and image history are unsupported. Existing profiles are preserved and may override the global selection or compatibility settings; setup reports such profiles by name.

Reasoning effort values still depend on the configured Harness and model. The API's 1,024,000-character serialized client history limit applies independently of the token budget. Compaction runs separately, and rewritten checkpoints start fresh Harness sessions; pending tool results must still be returned before replacing history. Client context usage is an approximate history-and-tools estimate, excluding internal Harness inference totals. Missing resume state can still require a fresh conversation: start a new Codex chat after switching instances or when a history conflict requires a fresh conversation. Responses `store:false` is not zero retention; Felix keeps its local conversation and routing history.

Tool discovery keeps the bootstrap functions and `tool_search` declaration upfront. Codex supplies matching schemas through `tool_search_output`; Felix exposes only the discovered functions and maps internal `_client` names back to native `tool_search_call` or namespaced `function_call` items. Text tool results may use strings or text-content arrays. Search runs on the Codex client; Felix does not download or execute the client tools. Code Mode remains disabled by this direct-function profile. This requires the Felix deferred-discovery compatibility update; older Felix servers reject these requests.

The optional test starts a temporary Felix server with a deterministic Harness, applies this generated configuration under a temporary `CODEX_HOME`, then runs an actual Codex CLI through a local function call, its returned result, and a final reply. This tests transport and configuration rather than real model quality, deployed runtime compatibility, or ChatGPT desktop features.

## WebSocket and cancellation

Setup writes `supports_websockets=true` on the selected Responses provider. Use `setup-codex --transport http` to write `false` explicitly. Status reports the configured transport preference; an actual native-client run must observe WebSocket traffic to distinguish it from HTTP fallback. The server acceptance used Codex 0.171.0, not every installed CLI or desktop release.

Setup keeps `use_responses_lite=false` in its compatibility catalog and leaves `features.interrupt_on_cancel` untouched. Native app-server interruption is a separate opt-in capability requiring eligible Responses Lite model metadata; WebSocket enablement alone does not establish cancellation parity. See [ADR-0074](https://github.com/frdteknikelektro/felix-agent/blob/main/docs/adr/0074-responses-websocket-transport.md) for actual app-server, CLI disconnect and deployed acceptance evidence. This setup does not modify the running desktop GUI or claim it was tested.

## Preservation and undo

The helper honors `CODEX_HOME`, defaulting to `~/.codex`. It modifies `config.toml`, a connection-specific model catalog, and nonsecret setup state `felix-agent-codex.json` in that home. The state tracks helper-owned providers and prior values only for model/provider/catalog, login method, hosted search, and multi-agent settings. Credentials are never stored in that state or catalog. Other providers, profile definitions, comments and settings stay intact.

Use `python3 <plugin-root>/scripts/manage.py --connection NAME revert-codex`. For the active connection it restores matching setup-owned settings, including the prior provider/catalog selection. Later customizations remain and are reported by setting name. Removing an inactive Felix provider leaves the active one unchanged. Profile references to a removed provider are reported rather than edited; catalog files remain available. Revert does not revoke keys or remove native credentials.

Invalid TOML, incompatible tables, unknown ownership, symlinks, missing/locked credentials and failed discovery stop setup. Connection/configuration changes during verification require a fresh attempt. Ordinary write failures attempt to restore prior files; the sanitized error reports whether rollback completed. Catalog, setup-state and config replacements are separate filesystem operations, so a system crash is not an atomic transaction. Inspect `codex-status` and retry after restoring access when a write was interrupted. Read credentials only with the local helpers.

## Sources

The implementation follows [9Router setup](https://github.com/Atnic/jala-agent-plugins/blob/main/9router-jala/skills/9router-setup/SKILL.md), the installed Codex CLI and [official Codex model metadata](https://github.com/openai/codex/blob/main/codex-rs/protocol/src/openai_models.rs). Felix's [Responses guide](https://github.com/frdteknikelektro/felix-agent/blob/main/docs/agents/responses-api.md#codex-as-the-api-client) owns its request subset and limits. Local 9Router source is a design reference, not a runtime dependency of this plugin.
