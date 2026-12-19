# Felix Agent management and Agents API

A skill and Python CLI plugin for Codex, Claude Code, and Claude Desktop to manage [Felix Agent](https://felix-agent.farid-inawan.dev/) and communicate with multiple named local or remote instances. `felix-agent-api` covers the supported Agents API (discovery, sessions, turns, events, files, environment file staging, published artifacts) plus the stateless Messages and Responses inference APIs. `felix-agent-opencode-setup` configures OpenCode and launches it with a saved credential. `felix-agent-codex-setup` selects a saved Felix connection as Codex's active model provider. `felix-agent-claude-setup` selects a saved Felix connection as Claude Code's Messages endpoint or Claude Desktop's Third-Party Inference profile. `felix-agent-setup` manages the single plugin-owned local Felix deployment, connections, and custom skills.

## Add connections and set up clients

Add each Felix instance once. The connection form collects a local name, Felix URL and API Contact key:

```sh
python3 felix-agent/scripts/manage.py connections add
python3 felix-agent/scripts/manage.py connections list
```

The key is verified and saved in the OS credential store. To update an existing connection's URL or key, use `--connection NAME connections setup`.

Set up a client through the shared form. Select a saved connection and choose Codex, OpenCode, Claude Code, or Claude Desktop, or preselect the client:

```sh
python3 felix-agent/scripts/manage.py setup-client
python3 felix-agent/scripts/manage.py setup-client --client codex
python3 felix-agent/scripts/manage.py setup-client --client opencode
python3 felix-agent/scripts/manage.py setup-client --client claude
python3 felix-agent/scripts/manage.py setup-client --client claude-desktop
```

The interactive `setup-codex` and `setup-opencode` commands are compatibility aliases for the same form, with the client preselected. Add `--connection NAME` to preselect a saved connection. For scripted direct activation, use the client-specific command with `--connection NAME --reuse-saved-key`. Use `--model-name "My assistant"` to set the displayed model label; the API model ID remains `felix`. Codex receives its documented private bearer copy.

Setup prompts select the client; a bare prompt targets the harness the agent is running in (detected from its runtime context, with `setup-detected` / `revert-detected` environment-marker detection as the helper fallback). “Setup Felix” never means installing a local Felix deployment — that remains `felix-agent-setup`.

| Prompt | Client configured |
|---|---|
| “Setup Felix Codex” / “Revert Setup Felix Codex” | Codex |
| “Setup Felix OpenCode” / “Revert Setup Felix OpenCode” | OpenCode |
| “Setup Felix Claude” / “Revert Setup Felix Claude” | Claude Code (Messages API) |
| “Setup Felix Claude Desktop” / “Revert Setup Felix Claude Desktop” | Claude Desktop (Third-Party Inference profile) |
| “Setup Felix” / “Revert Setup Felix” | Detected current harness |

```sh
python3 felix-agent/scripts/manage.py setup-detected [--client codex|opencode|claude] [--reuse-saved-key]
python3 felix-agent/scripts/manage.py --connection NAME revert-detected [--client codex|opencode|claude]
```

## Connect this harness to Felix

Requires Python 3.9+, a browser for connection setup, and macOS Keychain, Windows Credential Manager, or Linux Secret Service. The first connection setup installs an isolated `keyring` runtime if needed; Docker is needed only for local deployment management. Run from this checkout:

```sh
python3 felix-agent/scripts/manage.py connections add
python3 felix-agent/scripts/manage.py connections list
python3 felix-agent/scripts/manage.py --connection jali-production connections status --check
python3 felix-agent/scripts/manage.py --connection jali-production sessions start --input-file /absolute/task.txt
python3 felix-agent/scripts/manage.py --connection jali-production sessions send --session-id session_UUID --input-file /absolute/follow-up.txt
python3 felix-agent/scripts/manage.py --connection jali-production sessions wait --session-id session_UUID --turn-id turn_UUID
python3 felix-agent/scripts/manage.py operations
```

The user enters each instance's URL and Owner-generated API Contact key in a temporary local form. Keys are verified and saved in the OS credential store. Every instance operation requires `--connection NAME`; there is no saved default. Use HTTPS for remote instances and loopback HTTP for local ones. Connection setup does not change Felix's network exposure.

Conversation helpers wait up to 20 seconds by default, then return saved session/turn IDs so this harness can keep checking. Timeout leaves work running. Private local receipts retain submission IDs and idempotency keys; writes are never retried automatically. The Agents API uses Contact permissions: it cannot administer the Owner Console, approve protected requests, or create/configure agents. Turn completion can contain permission prose, so the harness checks the reply before declaring a task complete.

Use `api OPERATION` for complete route access, including filters, metadata updates, deletion, uploads, downloads, and bounded SSE. The catalog also carries the stateless inference APIs on the same saved connections: `messages.create` / `messages.create-stream` / `messages.count_tokens` (Anthropic-shaped; the model must equal the configured model reported by `agents.get`, and `count_tokens` always returns 400 unsupported today) and `responses.create` / `responses.create-stream` / `responses.get` / `responses.cancel` / `responses.delete` (OpenAI-shaped, `felix` model alias). Pass `--anthropic-version` to `files.upload` for the Anthropic-shaped file the Messages API consumes by `file_id`. See [the skill](skills/felix-agent-api/SKILL.md) and [API workflows](skills/felix-agent-api/references/api.md) for request bodies, recovery, file staging, pagination, and continuation rules. `operations` includes the currently empty subagent/trace read surfaces and their 404 lookup behavior. Availability still depends on the installed release and Contact permissions; instances older than the Messages release (upstream `5bb710a0`) do not serve the Messages routes.

## Use Felix as Codex's provider

After saving one or more connections, open the local chooser:

```sh
python3 felix-agent/scripts/manage.py setup-client --client codex
```

Select the active connection. The helper reads its key from the OS credential store and configures Codex's Responses provider and compatible model catalog. To activate a known connection directly, inspect status, or undo:

```sh
python3 felix-agent/scripts/manage.py --connection jali-production setup-codex --reuse-saved-key
python3 felix-agent/scripts/manage.py codex-status
python3 felix-agent/scripts/manage.py --connection jali-production revert-codex
```

Like 9Router setup, Codex receives a plaintext bearer copy in its private `config.toml`; the browser chooser never receives the key. Setup honors `CODEX_HOME` or defaults to `~/.codex`, preserves other providers/settings, and defaults to ChatGPT sign-in plus Felix inference. Use `--auth-mode api` for intentional API-only setup. Rerun setup after rotating the saved key. Setup enables WebSocket support; add `--transport http` for HTTP-only configuration. Native interruption settings and Responses Lite metadata stay unchanged. Restart Codex and start a new chat after switching instances.

This active selection controls Codex inference; plugin API operations still require `--connection NAME`. Revert removes the selected helper-owned provider and restores matching prior global settings while retaining OS credentials. Felix's Codex profile accepts text and image input plus function tools, with hosted search and multi-agent tools disabled. Felix accepts files of any type, but the configured Harness must be able to read them. See [Codex setup](skills/felix-agent-codex-setup/SKILL.md) for limits, profile overrides, and recovery.

## Use Felix as OpenCode's provider

Save a connection first, then open the chooser or select it explicitly:

```sh
python3 felix-agent/scripts/manage.py setup-client --client opencode
python3 felix-agent/scripts/manage.py --connection local-felix setup-opencode --reuse-saved-key
python3 felix-agent/scripts/manage.py opencode-status
python3 felix-agent/scripts/manage.py --connection local-felix install-env
python3 felix-agent/scripts/manage.py --connection local-felix run-opencode -- run "Inspect this repository"
python3 felix-agent/scripts/manage.py --connection local-felix revert-opencode
```

`install-env` installs the saved key into the user session environment (`launchctl` on macOS, `systemctl --user` on Linux, `setx` on Windows) under the provider's stable env var, without printing it or writing it to config. Run it once per connection after setup, then restart OpenCode and shells: provider setup alone only makes the launcher path work, and a directly started OpenCode session fails with `401 Invalid Felix API key` until the variable is present in its process environment (already-running processes never inherit it).

Setup uses `@opencode/ai/providers/openai/responses` with WebSocket transport, tested server-side with OpenCode 2.3.2. It preserves unrelated JSON/JSONC configuration and selects a connection-specific provider. Add `--config /absolute/opencode.jsonc` to select a file, or `--transport http` during setup for HTTP. The launcher accepts `--executable /absolute/opencode` before `--` to select a compatible CLI. Check your version; setup does not upgrade the CLI.

The saved key stays in native credential storage and the launched child environment, outside the config and command arguments. Key rotation takes effect on the next launch; endpoint changes require setup again. The launcher selects the explicit connection, checks native config sources before loading its key, and starts a private server. Conflicting project provider definitions and server/worktree/different-model overrides are rejected; unrelated project preferences are preserved. Run from the intended project directory. See [OpenCode setup](skills/felix-agent-opencode-setup/SKILL.md) for credential handling, overrides, undo and recovery.

Stable client identity or eligible response IDs can retain Felix continuity. `store:false` controls public response retrieval independently of durable continuation and is not Zero Data Retention. Setup needs no compatibility shim or per-request fresh session identity. WebSocket request-size reductions do not imply inference-token savings or guaranteed lower latency. The server's [ADR-0074](https://github.com/frdteknikelektro/felix-agent/blob/main/docs/adr/0074-responses-websocket-transport.md) records version-specific acceptance.

The shared client setup form defaults the displayed model name to **Felix**. It accepts an optional **Model name**, also available as `--model-name "My assistant"` on `setup-client`, `setup-codex`, or `setup-opencode`; the API model ID remains `felix`. Existing connection-specific provider IDs stay stable. Later setup runs preserve a custom label when the option is omitted. The model name has no effect for Claude Code or Claude Desktop, whose setup uses the advertised model ID.

## Claude Code and Claude Desktop: the Messages API

Claude Code uses a saved connection through the server's Anthropic-shaped Messages API. Set it up through the shared chooser or directly:

```sh
python3 felix-agent/scripts/manage.py setup-client --client claude
python3 felix-agent/scripts/manage.py --connection NAME setup-claude --reuse-saved-key
python3 felix-agent/scripts/manage.py claude-status
python3 felix-agent/scripts/manage.py --connection NAME revert-claude
```

Setup reads the server's `/anthropic` model listing (exactly one advertised ID, `claude-felix` — stable across server model changes) and probes the Messages route with a no-work `count_tokens` request (its 400 unsupported is the expected proof; a 404 refuses setup until the server is upgraded). Live turns require server `bbe8a9b2` ([frdteknikelektro/felix-agent#618](https://github.com/frdteknikelektro/felix-agent/pull/618)) or later (system-role acceptance), and Claude Code with many MCP tools needs the long-tool-name fix `ade07478` ([frdteknikelektro/felix-agent#619](https://github.com/frdteknikelektro/felix-agent/pull/619)). It writes `env` settings into Claude Code's `settings.json` (honoring `CLAUDE_CONFIG_DIR`, otherwise `~/.claude`): `ANTHROPIC_BASE_URL` at `<mount>/anthropic`, the saved key as `ANTHROPIC_AUTH_TOKEN` in the private settings file, and both `ANTHROPIC_MODEL` and `ANTHROPIC_SMALL_FAST_MODEL` pinned to the advertised model ID, plus `CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000` (pins the client auto-compact window above the server's own compaction threshold so the server compacts first; manual `/compact` still works). On older servers without the `/anthropic` mount (pre-`0027fbb6`), setup falls back to the classic endpoint with the configured model from `agents.get` and says so in its result note; rerunning setup after an upgrade migrates in place. Revert restores the non-secret env values from before the first setup, removes the applied auth token (setup never persists a token in its state), and preserves later customizations; other settings and OS credentials stay untouched. Restart Claude Code (new session) after switching instances. Claude Desktop uses its built-in Third-Party Inference gateway mode instead of `settings.json`:

```sh
python3 felix-agent/scripts/manage.py setup-client --client claude-desktop
python3 felix-agent/scripts/manage.py --connection NAME setup-claude-desktop --reuse-saved-key
python3 felix-agent/scripts/manage.py claude-desktop-status
python3 felix-agent/scripts/manage.py --connection NAME revert-claude-desktop
```

Desktop setup names the local profile and its model label from the agent name the server advertises (`display_name`, e.g. `Felix`), falling back to `Felix`; an existing empty `Felix Agent` profile is reused and restored by revert. It writes the profile into Claude Desktop's config library (macOS `~/Library/Application Support/Claude-3p/configLibrary`, Windows `%LOCALAPPDATA%\Claude-3p\configLibrary`, Linux `~/.config/Claude-3p/configLibrary`, or `CLAUDE_DESKTOP_CONFIG_DIR` when set), applies it in `_meta.json`, and sets `deploymentMode` to `"3p"` in `claude_desktop_config.json` so Claude Desktop opens in third-party mode on next launch instead of the default Claude sign-in mode; other profiles and preferences are preserved. The profile configures the Gateway provider at `<mount>/anthropic` with Bearer auth and lists `claude-felix` with `supports1m` and `prefer1m` so Desktop uses a 1M context window instead of assuming 200K for an unrecognized ID. The saved key is copied into the private profile file (mode 0600); the profile state stores only its digest and accepts a key sealed by Claude Desktop's own Apply action. A non-empty existing profile with that name without Felix setup ownership is refused rather than overwritten. Quit and reopen Claude Desktop after setup or revert. Revert removes the profile or restores its pre-first-setup contents and entry, restores the previously applied profile and deployment mode, and preserves later customizations. `manage.py --connection NAME claude-desktop-values` prints non-secret values for manual setup. See [Claude setup](skills/felix-agent-claude-setup/SKILL.md) and the server's [Messages runtime contract](https://github.com/frdteknikelektro/felix-agent/blob/5bb710a0/docs/agents/messages-api.md) for limits.

## Local installation management

Requires Docker Desktop or Engine with Compose v2 and network access to the public container registry; Python 3 is required for backups. Git is not required for local deployment. Browser setup is preferred; the user enters credentials in Felix's Setup, not in chat. The setup console's one-time link is a secret and should remain in the user's terminal. Terminal setup is a fallback. Codex Full Access is recommended when required; Claude Code has different permission controls. The plugin does not change host permissions.

The plugin manages **one** local Felix deployment at `~/felix-agent` on macOS/Linux or `%USERPROFILE%\felix-agent` on Windows, with its own `docker-compose.yml`, `.env`, `workspace/`, and non-secret `felix-agent-deployment.json` metadata. There are no local deployment names, profiles, or side-by-side installations. Multiple named `Felix connection` profiles remain available for communication with local and remote Felix instances.

Prepare or adopt the local deployment with the plugin-owned Compose template. `local setup` resolves the newest stable Felix release by default and pins its verified multi-architecture digest; use `--version` or `--digest` for an explicit target, and `--accept-drift` only after reviewing a modified existing Compose file:

```sh
python3 felix-agent/scripts/manage.py local setup
python3 felix-agent/scripts/manage.py local setup --version 0.9.0
python3 felix-agent/scripts/manage.py local status
```

Fresh setup writes the deployment files and pulls the pinned image. Run Felix's Setup Console or terminal Setup with the prepared files, then start and health-check the deployment through the plugin:

```sh
cd ~/felix-agent
env UID="$(id -u)" GID="$(id -g)" docker compose --profile setup run --rm --service-ports setup-ui
# Or terminal Setup:
env UID="$(id -u)" GID="$(id -g)" docker compose --profile setup run --rm setup
# After Setup completes and saves .env:
python3 <plugin-root>/scripts/manage.py local start
```

On Windows Docker Desktop omit the `env UID=... GID=...` prefix. Never bind the Setup Console to a public interface, and never read or print its authenticated link.

Existing starter installations at the standard path can be adopted or upgraded in place while preserving `.env`, `workspace/`, ports, and recognized overrides. If their Compose file or mounts differ from the plugin template, the plugin reports the diff and refuses to replace the file without `--accept-drift`. A deployment elsewhere can be moved only with an explicit single-deployment migration:

```sh
python3 felix-agent/scripts/manage.py local upgrade
python3 felix-agent/scripts/manage.py local upgrade --version 0.9.0
python3 felix-agent/scripts/manage.py local backup
python3 felix-agent/scripts/manage.py local rollback
python3 felix-agent/scripts/manage.py local migrate --from /absolute/existing-installation
```

`local upgrade` records the previous deployment, writes a verified backup of `.env` and deployment metadata to `~/.felix-agent-backups`, replaces the single deployment in place, and verifies health and the running image digest. It restores the previous files automatically on failure and reports the backup for later rollback. Archives contain secrets; on Windows the user must ensure inherited ACLs protect the backup directory. Workspace data is not backed up or restored; back up the complete `workspace/` directory separately before upgrades or migrations.

An explicit `FELIX_IMAGE` in the environment or `.env` remains supported and is reported in `local status` with whether it is pinned. The plugin never silently rewrites an Owner override; `local upgrade` refuses while one is present unless an explicit `--version` or `--digest` is supplied to replace it (or the environment variable is unset). Publishing a new Felix release does not require a separate starter repository update before the plugin resolves it. Release resolution uses published GitHub release evidence when available and public Docker Hub stable-release metadata as the fallback for the upstream private repository, verifying the registry manifest digest and both supported architectures.

## Icon

The manifest uses `assets/felix-icon.png`, which centers the original square artwork on a transparent canvas with 51 pixels of padding on each side and rounded-square background corners. The unpadded source is preserved at `assets/felix-icon-original.png`.

Register this repository as a local marketplace using the [root instructions](../README.md#from-a-local-checkout), then install `felix-agent@jala-agent-plugins` in Codex. For Claude Code, use the [Claude installation instructions](../README.md#install-in-claude-code) and install the same identifier. Local registration is required until this package is published to the GitHub branch. Start a new session and invoke `felix-agent-api` for communication or `felix-agent-setup` for local deployment management.

## Platform support

macOS uses Keychain, Linux uses Secret Service with an unlocked D-Bus keyring, and Windows uses Credential Manager. Native macOS behavior has been exercised; Linux and Windows currently have local simulated API-contract checks, not native end-to-end verification. See [platform compatibility evidence and limits](docs/platform-compatibility.md).

On Windows, OpenCode must run through its native `opencode.exe`. The launcher resolves the usual npm wrapper automatically when the native package is installed; use `--executable` if needed. Windows' credential-size limit is checked before replacing saved credentials. No plaintext fallback is used on Linux when Secret Service is unavailable.

## Verification

```sh
python3 -m unittest discover -s felix-agent/tests -v
FELIX_SOURCE_ROOT=/absolute/felix-source python3 -m unittest discover -s felix-agent/tests -v
```

The optional source-backed suite starts a real Felix HTTP/WebSocket server and engine in a temporary workspace with test Contacts and a fake Harness; it does not access a live installation. It requires that checkout's Node dependencies, and against a Messages-capable checkout (upstream `5bb710a0` or later) it also exercises the Messages and Responses catalog operations against the real server. Native transport tests can select client binaries explicitly:

```sh
FELIX_SOURCE_ROOT=/absolute/felix-source \
FELIX_CODEX_BIN=/absolute/codex \
FELIX_OPENCODE_BIN=/absolute/opencode \
python3 -m unittest discover -s felix-agent/tests -v
```

Use Codex 0.171.0 and OpenCode 2.3.2 for the recorded matrix; set `FELIX_TEST_TRANSPORT=http` for explicit HTTP coverage. The native tests verify local tools with generated configuration, observed WebSocket upgrades and zero HTTP fallback. Real model execution, production connections, native credential stores on every OS, local migrations/upgrades, and Windows/Claude Code flows require separate end-to-end verification.

### Acceptance recorded 2026-12-03

| Check | Result |
| --- | --- |
| Complete Python suite, source-backed contracts enabled (after PR review fixes) | 91 passed, no skips |
| Generated config with Codex 0.171.0 and OpenCode 2.3.2, controlled local Felix | Native local tool rounds passed over WebSocket; no HTTP fallback |
| Explicit HTTP config with both native clients | Both passed; no WebSocket upgrades |
| Review regressions | Native project-provider override rejected before key access; inactive named connection launches with a private server; original undo model and JSONC comments retained |
| Saved-connection live discovery | Passed using the native OS credential store |
| Isolated live OpenCode 2.3.2 | Local tool marker returned; 1 WebSocket upgrade, 2 creates, zero HTTP fallback or protocol errors |
| Isolated live Codex 0.171.0 | Local tool marker returned; 1 WebSocket upgrade, 3 creates, zero HTTP fallback or protocol errors |

Live checks used temporary client homes and an observing loopback proxy forwarding to the saved Felix endpoint. The saved connection and the running desktop configuration were unchanged. Credentials and request contents were not logged in the evidence. These probes verify generated setup, transport and live client tool use; they do not reverify server restart recovery, native interruption, every platform, or every installed client version. Modern Web Guidance informed the setup form's labels, submission feedback and focus handling.
