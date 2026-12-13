---
name: 9router-setup
description: Configure, update, or revert the JALA 9Router model provider setup in Codex, OpenCode, or Claude Code. Use for the prompts "Setup", "Setup Codex", "Setup OpenCode", "Setup Claude", "Revert Setup", "Revert Setup Codex", "Revert Setup OpenCode", or "Revert Setup Claude", and whenever the user asks to make the current or a named harness use JALA 9Router (or to undo that). For 9Router API requests made by plugin skills, or saving the plugin API key only, use 9router instead.
---

# Set up a harness with JALA 9Router

This skill configures a host harness itself (its model provider), separately
from the credential used by the plugin capability skills. Setup always also
verifies and saves the plugin API key, so the capability skills work too.

## Choose the host from the prompt

| Prompt | Host |
|---|---|
| `Setup Codex` / `Revert Setup Codex` | Codex |
| `Setup OpenCode` / `Revert Setup OpenCode` | OpenCode |
| `Setup Claude` / `Revert Setup Claude` | Claude Code |
| `Setup` / `Revert Setup` (no host named) | The harness you are running in — detect it (below) |

- An explicitly named host wins, even when you are running in a different
  harness: setup edits that host's own config files on this machine.
- Bare `Setup` / `Revert Setup`: determine your current harness from your own
  runtime context first (you know which host launched this session). Run that
  host's explicit command (`setup-codex`, `setup-opencode`, or `setup-claude`).
  Only when your harness is genuinely unknown, use `setup-detected` /
  `revert-detected`, which detects from environment markers the host sets for
  its subprocesses (`CLAUDECODE`/`CLAUDE_CODE_*` → Claude Code,
  `OPENCODE_SESSION_ID` → OpenCode, `CODEX_THREAD_ID` → Codex). If detection
  fails or markers disagree, ask the user which host — never guess silently.
- A request to set up the 9Router API key only ("set up my API key") remains
  the credential-only workflow in [9router](../9router/SKILL.md); it does not
  run this skill unless the user also asks for a harness prompt above or
  explicitly agrees to a host setup offer.

Common steps for every host: resolve the installed plugin root from this
skill's location (the directory containing `skills/` and `scripts/`; on a
repository checkout, that checkout's `9router-jala` directory), and run
`python3 "<plugin-root>/scripts/gateway.py" install-runtime` first if the
helper runtime is missing or stale (Windows: `py -3`). The setup form verifies
the key against `/v1/models` before changing anything; validation of the
target config also happens first, and each file write is atomic (not
transactional across files). Keep the key in the local form — never ask the
user to paste it into chat, and never read an existing provider key from a
host config into model context; the helper preserves or replaces it locally.
If setup fails after the credential was saved, fix the reported local issue
and retry with `setup-<host> --reuse-saved-key`.

## Codex (`setup-codex` / `revert-codex`)

Run `python3 "<plugin-root>/scripts/gateway.py" setup-codex`. The form saves
the key for the plugin skills, installs the bundled
[Codex model catalog](assets/models_9router_jala.json) under the active Codex
home (`CODEX_HOME`, else `~/.codex`), and merges the provider into
`config.toml`, making `9router-jala` the active model/provider. The key is
stored there as `experimental_bearer_token` — plaintext. Setup preserves
unrelated settings and other providers. It preserves an explicitly configured
`requires_openai_auth` value (`true` or `false`) and adds
`requires_openai_auth = true` when that provider field is absent. It leaves
`forced_login_method` and reasoning effort unchanged, and does not touch
ChatGPT credentials; desktop Work access still follows the account already
configured. Tell the user to restart Codex.

`revert-codex` preserves the provider key into native storage first, then
removes the active model/provider values, the catalog reference (only when it
points at the bundled catalog), and the whole `[model_providers.9router-jala]`
table. It does not restore the previous provider/model. See the configuration
example below.

## OpenCode (`setup-opencode` / `revert-opencode`)

Run `python3 "<plugin-root>/scripts/gateway.py" setup-opencode`. It merges a
`9router-jala` entry into the global OpenCode config
(`OPENCODE_CONFIG_DIR`, else `$XDG_CONFIG_HOME/opencode`, else
`~/.config/opencode`; an existing `opencode.jsonc` is preferred over
`opencode.json`), sets the top-level `model` to `9router-jala/9router-jala`,
and uses the OpenAI-compatible package against `https://9router.jala.tech/v1`
with the key as `settings.apiKey` — plaintext in that config file, written
with private permissions. Unrelated settings, other providers, and other
models under the provider are preserved; the file is rewritten as plain JSON,
so JSONC comments are not preserved (settings are). OpenCode reloads config
automatically — no restart; the user may need to select
`9router-jala/9router-jala` in `/models` if another model is active.

`revert-opencode` preserves the provider key first, then removes the
`9router-jala` provider entry and the top-level `model` only while it still
equals `9router-jala/9router-jala`. A model the user changed afterwards is
kept. The provider's model map contains only the `9router-jala` combo model
by default (matching the single-model Codex catalog) — not the full gateway
catalog; models the user hand-added under the provider are preserved. To
also list specific gateway model aliases (e.g. `9router-farid`, shown as
`9router-jala/9router-farid`), pass `--model <alias>` (repeatable); each is
validated against the live catalog — unknown aliases are rejected before
writing — and added with its reported tools/input/reasoning/limits.

## Claude Code (`setup-claude` / `revert-claude`)

Run `python3 "<plugin-root>/scripts/gateway.py" setup-claude`. It merges into
the user settings (`CLAUDE_CONFIG_DIR`, else `~/.claude`) `settings.json`:
`env.ANTHROPIC_BASE_URL` = `https://9router.jala.tech`,
`env.ANTHROPIC_AUTH_TOKEN` = the key (plaintext in `settings.json`),
`ANTHROPIC_DEFAULT_OPUS_MODEL` / `_SONNET_` / `_HAIKU_` / `_FABLE_MODEL` =
`9router-jala` (so every alias routes to the JALA combo), and the top-level
`model` = `9router-jala`. Only the combo model is allowlisted/picker-listed
by default (matching the single-model Codex catalog and OpenCode setup):
setup adds `9router-jala` to `availableModels` and—on Claude Code v2.1.242
or later—as a `modelPicker` row labeled “9Router JALA”, merging with any
existing entries/rows. To also list specific gateway model aliases (e.g.
`9router-farid`), pass `--model <alias>` (repeatable); each is validated
against the live catalog and rejected before writing when unknown.
Unrelated settings and other `env` keys are preserved. If Claude was previously pointed at
another gateway (e.g. OpenRouter) through these variables, setup replaces
them and revert does not restore the previous gateway — say so when that is
detected. Tell the user to start a new Claude Code session to apply the
settings.

`revert-claude` preserves the token first, then removes only the setup-owned
values above (each key only while it still holds the setup value), the
top-level `model` only while it still equals `9router-jala`, and the models
setup listed: the combo plus any `--model` extras, identified by a live
catalog fetch at revert time (entries/rows you added yourself that match
gateway IDs are removed too). If that fetch fails, revert removes only the
combo and reports remaining `availableModels`/`modelPicker` keys instead of
guessing.

## Revert setup

Use the named or detected host's revert command above. Reverting removes only
setup-owned configuration, preserves the saved plugin credential in native
storage before removal, reports any remaining 9Router references by name,
and is safe to repeat (already reverted succeeds without changes). It never
restores the provider, model, or gateway that was active before setup, and
never deletes the plugin credential — run `gateway.py forget` only when the
user also asks to delete the saved key. `backup-<host>-key` remains available
to save a host-configured key into native storage standalone.

## Configuration examples

Codex `config.toml` (other settings preserved; catalog path is absolute for
the active Codex home):

```toml
model = "9router-jala"
model_provider = "9router-jala"
model_catalog_json = "/absolute/path/to/.codex/models_9router_jala.json"

[model_providers.9router-jala]
name = "9Router JALA"
base_url = "https://9router.jala.tech/v1"
wire_api = "responses"
experimental_bearer_token = "<NINEROUTER_API_KEY>"
requires_openai_auth = true
```

OpenCode global `opencode.json(c)`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "model": "9router-jala/9router-jala",
  "providers": {
    "9router-jala": {
      "name": "9Router JALA",
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": {
        "baseURL": "https://9router.jala.tech/v1",
        "apiKey": "<NINEROUTER_API_KEY>"
      },
      "models": { "9router-jala": { "name": "9Router JALA" } }
    }
  }
}
```

Claude Code `~/.claude/settings.json` (`env` block merged with any existing
keys):

```json
{
  "model": "9router-jala",
  "env": {
    "ANTHROPIC_BASE_URL": "https://9router.jala.tech",
    "ANTHROPIC_AUTH_TOKEN": "<NINEROUTER_API_KEY>",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "9router-jala",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "9router-jala",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "9router-jala",
    "ANTHROPIC_DEFAULT_FABLE_MODEL": "9router-jala"
  },
  "availableModels": ["9router-jala"],
  "modelPicker": {
    "options": [
      { "model": "9router-jala", "label": "9Router JALA" }
    ]
  }
}
```

If a target config is invalid or a helper reports an error, leave it unchanged
and explain the sanitized failure. Do not overwrite or repair unrelated
settings by guesswork, and do not send configuration contents to an external
service.
