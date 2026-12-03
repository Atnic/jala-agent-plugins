---
name: felix-agent-opencode-setup
description: Configure, switch, inspect, launch, or revert OpenCode's Felix Responses provider using a saved connection and its native OS credential.
---

# Use Felix in OpenCode

Locate `<plugin-root>/scripts/manage.py` two levels above this skill. Use the combined form below for a new connection. Ordinary API operations still require an explicit connection.

For a new connection, use `python3 <plugin-root>/scripts/manage.py --connection NAME setup-client --client opencode`. One local form collects the URL, API Contact key, optional model name and client choice, then saves and configures it. If client setup fails after saving, the form reports the saved connection; fix the local config before retrying. Use the saved-connection paths below when credentials are already available.

1. Run `python3 <plugin-root>/scripts/manage.py connections list`. Select the connection specified by the user. If none was specified, run `setup-opencode` to open the saved-connection chooser. The browser receives names and endpoints, never credentials.
2. For an explicitly selected connection, run `python3 <plugin-root>/scripts/manage.py --connection NAME setup-opencode --reuse-saved-key`. Setup verifies agent discovery, then merges an instance-specific provider and selects it as the default model. It uses the OpenAI Responses adapter with WebSocket transport. Add `--transport http` for an intentional HTTP configuration. Read [OpenCode behavior](references/opencode.md) before handling custom config paths, overrides, recovery, or client-version incompatibility.
3. Run `python3 <plugin-root>/scripts/manage.py opencode-status` and inspect the sanitized result. Configuration success verifies discovery and local writes; it does not verify model execution or actual transport. The tested WebSocket client is OpenCode 2.3.2; check `opencode --version` and select an installed compatible executable rather than silently installing or replacing the user's CLI.
4. Launch using `python3 <plugin-root>/scripts/manage.py --connection NAME run-opencode -- [OpenCode arguments]`. The launcher reads the saved key into that child process's connection-specific environment variable. It requires an unchanged setup-owned provider and matching saved endpoint. To select a CLI outside PATH, put `--executable /absolute/opencode` before `--`. Run from the intended project directory. The launcher starts a private OpenCode server, verifies native config sources before loading the key, and selects this connection even when another is the saved default. A project override of this provider must be removed first. Other project preferences remain available; remote-server, worktree, directory and different-model overrides are rejected.

Keys remain in the OS store and child environment, outside configuration, command arguments and browser payloads. Keep credentials out of chat. Key rotation takes effect on the next launch; endpoint changes require setup again. Use the launcher for new sessions after switching instances. Preserve public tool names, namespaces and call IDs; Felix handles the internal tool mapping.

For undo, run `python3 <plugin-root>/scripts/manage.py --connection NAME revert-opencode`. It removes the matching helper-owned provider and restores the prior model when the current selection still matches setup. Later edits remain. A customized provider is retained and reported; resolve it explicitly before retrying. Native credentials remain saved. Hybrid/persona/worker policy is separate from provider setup.

Set **Model name** in the form, or pass `--model-name "My assistant"` during setup, to change the displayed label. The API model ID remains `felix`; connection-specific routing IDs stay unchanged. Omitting the option on later setup runs preserves the existing label.
