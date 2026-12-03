---
name: felix-agent-opencode-setup
description: Configure, switch, inspect, launch, or revert OpenCode's Felix Responses provider using a saved connection and its native OS credential.
---

# Use Felix in OpenCode

Locate `<plugin-root>/scripts/manage.py` two levels above this skill. Add missing connections with `connections add`. Ordinary API operations still require an explicit connection.

Use the unified client setup form for interactive OpenCode setup. It preselects OpenCode and can also preselect a saved connection; it never collects or replaces connection credentials.

1. Locate `<plugin-root>/scripts/manage.py` two levels above this skill and run `python3 <plugin-root>/scripts/manage.py connections list`. If the needed connection is missing, add it with `connections add` first.
2. Open the shared form with `python3 <plugin-root>/scripts/manage.py setup-client --client opencode`. Add `--connection NAME` when the user named a saved connection. The form preselects OpenCode and lets the user choose the saved connection. Add `--transport http` only for an intentional HTTP configuration. Read [OpenCode behavior](references/opencode.md) before handling custom config paths, overrides, recovery, or client-version incompatibility.
3. Use `python3 <plugin-root>/scripts/manage.py --connection NAME setup-opencode --reuse-saved-key` only when the user explicitly requests direct, noninteractive activation of a named saved connection. Setup verifies agent discovery, then merges an instance-specific provider and selects it as the default model. It uses the OpenAI Responses adapter with WebSocket transport.
4. Run `python3 <plugin-root>/scripts/manage.py opencode-status` and inspect the sanitized result. Configuration success verifies discovery and local writes; it does not verify model execution or actual transport. The tested WebSocket client is OpenCode 2.3.2; check `opencode --version` and select an installed compatible executable rather than silently installing or replacing the user's CLI.
5. Launch using `python3 <plugin-root>/scripts/manage.py --connection NAME run-opencode -- [OpenCode arguments]`. The launcher reads the saved key into that child process's connection-specific environment variable. It requires an unchanged setup-owned provider and matching saved endpoint. To select a CLI outside PATH, put `--executable /absolute/opencode` before `--`. Run from the intended project directory. The launcher starts a private OpenCode server, verifies native config sources before loading the key, and selects this connection even when another is the saved default. A project override of this provider must be removed first. Other project preferences remain available; remote-server, worktree, directory and different-model overrides are rejected.

Keys remain in the OS store and child environment, outside configuration, command arguments and browser payloads. Keep credentials out of chat. Key rotation takes effect on the next launch; endpoint changes require setup again. Use the launcher for new sessions after switching instances. Preserve public tool names, namespaces and call IDs; Felix handles the internal tool mapping.

For undo, run `python3 <plugin-root>/scripts/manage.py --connection NAME revert-opencode`. It removes the matching helper-owned provider and restores the prior model when the current selection still matches setup. Later edits remain. A customized provider is retained and reported; resolve it explicitly before retrying. Native credentials remain saved. Hybrid/persona/worker policy is separate from provider setup.

The displayed model name defaults to **Felix**. Set **Model name** in the form, or pass `--model-name "My assistant"` during setup, to choose a custom label. The API model ID remains `felix`; connection-specific routing IDs stay unchanged. Omitting the option on later setup runs preserves a custom label.
