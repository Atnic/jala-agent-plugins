---
name: felix-agent-codex-setup
description: Configure, switch, inspect, or revert Codex's active Felix provider using a saved local or remote connection and its API key from the OS credential store.
---

# Set up Codex with a Felix connection

Use this skill when the user asks to make Codex itself use Felix, switch the Felix instance answering Codex, or undo that provider setup. A request to connect the Felix API skill alone uses `felix-agent-api`. This workflow changes Codex's model provider; ordinary API commands still require an explicit connection.

Use the unified client setup form for interactive Codex setup. It preselects Codex and can also preselect a saved connection; it never collects or replaces connection credentials.

1. Locate `<plugin-root>/scripts/manage.py` from this skill's installed directory, two levels above it. Run `python3 <plugin-root>/scripts/manage.py connections list`. If the needed connection is missing, add it with `connections add` first.
2. Open the shared form with `python3 <plugin-root>/scripts/manage.py setup-client --client codex`. Add `--connection NAME` when the user named a saved connection. The form preselects Codex and lets the user choose the saved connection. ChatGPT sign-in plus Felix inference is the default; use `--auth-mode api` only when requested. Add `--transport http` only for an intentional HTTP-only configuration. The helper installs or repairs its isolated Python credential/TOML runtime when necessary.
3. Use `python3 <plugin-root>/scripts/manage.py --connection NAME setup-codex --reuse-saved-key` only when the user explicitly requests direct, noninteractive activation of a named saved connection. This verifies agent discovery, merges the selected URL and bearer into its own Codex provider entry, installs its model catalog, enables WebSocket support, and activates that provider. WebSocket support does not enable native interruption; setup leaves `interrupt_on_cancel` and Responses Lite metadata unchanged. It honors `CODEX_HOME`, otherwise `~/.codex`. Configuration parsing happens locally; keep existing tokens and full configuration contents out of model context.
4. Check the sanitized result and any profile overrides. Report the selected connection and tell the user to restart Codex and start a new chat after changing instances. Use `python3 <plugin-root>/scripts/manage.py codex-status` to inspect the global active selection without showing credentials. Successful setup verifies local configuration and API-key discovery access, not a real model turn or desktop account features.

The OS store remains the credential source. As with 9Router setup, Codex receives a plaintext copy in its private `config.toml` as `experimental_bearer_token`. Never read, display or log that value; use the helper. After rotating the saved key, run setup again for that connection to refresh Codex's copy. Do not print setup links or ask for credentials in chat. `connections forget` does not remove an already configured Codex bearer; use `revert-codex` as well when the user requests removing both.

Felix inference uses its **Responses API**, not the Agents session endpoints. The compatibility model label is `felix`; the Owner-configured Harness handles it. Setup advertises text and image input and uses a function-tool catalog, with hosted web search and multi-agent tools disabled. Felix accepts file parts through the same API. Attachments are sent with one request, so include them again when a later turn needs them. See [Codex provider behavior](references/codex.md) for authentication, limits, preservation and recovery.

For undo, run `python3 <plugin-root>/scripts/manage.py --connection NAME revert-codex`. It removes only that helper-owned provider, restores matching setup-owned global settings from before activation, preserves later customizations, and retains OS credentials. Check reported profile references; catalog files stay for possible profile use. A removed inactive provider does not change the active selection. Malformed TOML, symlinks, credential failures, and failed verification leave configuration unchanged; ordinary multi-file write failures attempt rollback and report its outcome.

The displayed model name defaults to **Felix**. Set **Model name** in the form, or pass `--model-name "My assistant"` during setup, to choose a custom label. The API model ID remains `felix`; connection-specific routing IDs stay unchanged. Omitting the option on later setup runs preserves a custom label.
