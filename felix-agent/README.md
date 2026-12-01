# Felix Agent management and Agents API

A skill and Python CLI plugin for Codex and Claude Code to manage [Felix Agent](https://felix-agent.farid-inawan.dev/) and communicate with multiple named local or remote instances. `felix-agent-api` covers the supported Agents API: discovery, sessions, turns, events, files, environment file staging, and published artifacts. `felix-agent-codex-setup` selects a saved Felix connection as Codex's active model provider. `felix-agent-setup` manages local installations with the [official Docker Compose starter](https://github.com/frdteknikelektro/felix-agent-starter), connections, and custom skills.

## Connect this harness to Felix

Requires Python 3.9+, a browser for connection setup, and macOS Keychain, Windows Credential Manager, or Linux Secret Service. The first connection setup installs an isolated `keyring` runtime if needed; Docker is needed only for local deployment management. Run from this checkout:

```sh
python3 felix-agent/scripts/manage.py --connection jali-production connections setup
python3 felix-agent/scripts/manage.py --connection local-felix connections setup
python3 felix-agent/scripts/manage.py connections list
python3 felix-agent/scripts/manage.py --connection jali-production connections status --check
python3 felix-agent/scripts/manage.py --connection jali-production sessions start --input-file /absolute/task.txt
python3 felix-agent/scripts/manage.py --connection jali-production sessions send --session-id session_UUID --input-file /absolute/follow-up.txt
python3 felix-agent/scripts/manage.py --connection jali-production sessions wait --session-id session_UUID --turn-id turn_UUID
python3 felix-agent/scripts/manage.py operations
```

The user enters each instance's URL and Owner-generated API Contact key in a temporary local form. Keys are verified and saved in the OS credential store. Every instance operation requires `--connection NAME`; there is no saved default. Use HTTPS for remote instances and loopback HTTP for local ones. Connection setup does not change Felix's network exposure.

Conversation helpers wait up to 20 seconds by default, then return saved session/turn IDs so this harness can keep checking. Timeout leaves work running. Private local receipts retain submission IDs and idempotency keys; writes are never retried automatically. The Agents API uses Contact permissions: it cannot administer the Owner Console, approve protected requests, or create/configure agents. Turn completion can contain permission prose, so the harness checks the reply before declaring a task complete.

Use `api OPERATION` for complete route access, including filters, metadata updates, deletion, uploads, downloads, and bounded SSE. See [the skill](skills/felix-agent-api/SKILL.md) and [API workflows](skills/felix-agent-api/references/api.md) for request bodies, recovery, file staging, and pagination. `operations` includes the currently empty subagent/trace read surfaces and their 404 lookup behavior. Availability still depends on the installed release and Contact permissions.

## Use Felix as Codex's provider

After saving one or more connections, open the local chooser:

```sh
python3 felix-agent/scripts/manage.py setup-codex
```

Select the active connection. The helper reads its key from the OS credential store and configures Codex's Responses provider and compatible model catalog. To activate a known connection directly, inspect status, or undo:

```sh
python3 felix-agent/scripts/manage.py --connection jali-production setup-codex --reuse-saved-key
python3 felix-agent/scripts/manage.py codex-status
python3 felix-agent/scripts/manage.py --connection jali-production revert-codex
```

Like 9Router setup, Codex receives a plaintext bearer copy in its private `config.toml`; the browser chooser never receives the key. Setup honors `CODEX_HOME` or defaults to `~/.codex`, preserves other providers/settings, and defaults to ChatGPT sign-in plus Felix inference. Use `--auth-mode api` for intentional API-only setup. Rerun setup after rotating the saved key. Restart Codex and start a new chat after switching instances.

This active selection controls Codex inference; plugin API operations still require `--connection NAME`. Revert removes the selected helper-owned provider and restores matching prior global settings while retaining OS credentials. Felix's supported Codex profile uses text and function tools, with hosted search and multi-agent tools disabled. See [Codex setup](skills/felix-agent-codex-setup/SKILL.md) for limits, profile overrides, and recovery.

## Local installation management

Requires Git, Docker Desktop or Engine with Compose v2, and Python 3 for backups. Browser setup is preferred; the user enters credentials in Felix's setup, not in chat. The setup console's one-time link is a secret and should remain in the user's terminal. Terminal setup is a fallback. Codex Full Access is recommended when required; Claude Code has different permission controls. The plugin does not change host permissions.

New installations use `~/felix-agent` on macOS/Linux and `%USERPROFILE%\felix-agent` on Windows. For existing installations elsewhere, the skill offers a migration plan and preserves the original until verified. Before an upgrade or migration it stops Felix and creates a verified archive of `.env` only in `~/.felix-agent-backups`, retaining the latest per installation. Archives contain secrets; on Windows the user must ensure inherited ACLs protect the backup directory. Workspace data is not backed up; the Felix starter recommends backing up the complete workspace before upgrades. Archive integrity does not prove a successful restore.

The API channel uses contact identities that do not confer Owner permissions. Owner-only operations use the Owner Console where supported. Agents API conversations can request work from Felix; they do not provide A2A or API-created subagents. Supported operations depend on the deployed Felix release and host tools.

## Icon

The manifest uses `assets/felix-icon.png`, which centers the original square artwork on a transparent canvas with 51 pixels of padding on each side and rounded-square background corners. The unpadded source is preserved at `assets/felix-icon-original.png`.

Register this repository as a local marketplace using the [root instructions](../README.md#from-a-local-checkout), then install `felix-agent@jala-agent-plugins` in Codex. For Claude Code, use the [Claude installation instructions](../README.md#install-in-claude-code) and install the same identifier. Local registration is required until this package is published to the GitHub branch. Start a new session and invoke `felix-agent-api` for communication or `felix-agent-setup` for local deployment management.

## Verification

```sh
python3 -m unittest discover -s felix-agent/tests -v
FELIX_SOURCE_ROOT=/absolute/felix-source python3 -m unittest discover -s felix-agent/tests -v
```

The optional source-backed suite starts a real Felix HTTP server and engine in a temporary workspace with test Contacts and a fake Harness; it does not access a live installation. It requires that checkout's Node dependencies. Real model execution, production connections, native credential stores on every OS, local migrations/upgrades, and Windows/Claude Code flows require separate end-to-end verification.
