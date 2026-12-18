---
name: 9router-catalog
description: Add or update JALA 9Router model entries in the Codex model catalog, or sync the installed catalog with the latest bundled plugin catalog. Use when the user asks to add or update catalog models, or says "Update model catalog".
---

# Update the 9Router Codex model catalog

Use this skill when the user wants to add or update models in the Codex catalog after setting up the JALA 9Router provider. It changes catalog JSON only; it does not configure or revert Codex.

## Sync only ("Update model catalog")

When the user only asks to update or sync the catalog — for example, "Update model catalog" — with no models to add or change, edit the installed catalog yourself from the bundled source; do not run `setup-codex`, contact the gateway, or read credentials.

1. Resolve the plugin root and Codex home as in steps 1–2 below. Read `config.toml` without displaying credential values and confirm `model_catalog_json` points to the installed catalog; if setup is absent or points elsewhere, explain where the active catalog is and ask before changing Codex configuration.
2. Read the bundled source catalog and the installed catalog. If the installed catalog is missing, write the bundled content (with step 3 applied). If it is not valid JSON, stop and report that instead of overwriting it.
3. Merge the installed catalog up to the bundled form: each bundled entry replaces the installed entry with the same `slug`; installed-only entries are preserved. Stamp `context_window` 1000000 and `effective_context_window_percent` 90 on every entry that does not define them; an explicit gateway-reported value is kept. Set `"supports_search_tool": true` on every entry, matching the bundled `9router-jala` entry (this enables client-side `tool_search` for deferred tools in Codex; it does not affect hosted `web_search`).
4. Validate the result as JSON, check each `slug` appears once and every entry sets `supports_search_tool` to `true` and defines both `context_window` and `effective_context_window_percent`, then write the installed catalog only. Report which models were added, updated, or preserved, and tell the user to restart Codex to reload the catalog.

## Procedure

1. Resolve the installed plugin root from this skill's location; it is the directory containing `skills/` and `scripts/`. The bundled source catalog is `skills/9router-setup/assets/models_9router_jala.json`.
2. Resolve the active Codex home from `CODEX_HOME`, or use `~/.codex` (Windows: `%USERPROFILE%\\.codex`). The installed catalog is `models_9router_jala.json` there. Read `config.toml` without displaying or copying credential values; confirm `model_catalog_json` points to this catalog. If setup is absent or points elsewhere, explain where the active catalog is and ask before changing Codex configuration.
3. Read both catalog files and preserve all existing entries. Discover available JALA model IDs with `python3 "<plugin-root>/scripts/gateway.py" request /v1/models`; use the local helper so the saved key stays private. If authentication is missing, direct the user to the established 9Router setup flow. Do not ask them to paste a key into chat.
4. Match each requested model ID to the live list. Keep the existing `9router-jala` provider alias. Add one separate entry for each requested model, using its exact model ID as `slug`; update an existing entry with that slug instead of duplicating it. Use the current catalog entry as the schema reference. Keep `base_instructions` and `model_messages.instructions_template` present and identical. Set `"supports_search_tool": true` on every new entry, with `context_window` from the matched gateway `context_length` when reported (otherwise the defined default 1000000) and `effective_context_window_percent` 90, matching the `9router-jala` entry; in Codex this enables client-side `tool_search` for deferred tools and does not affect hosted `web_search`.
5. Populate model-specific display name, description, reasoning support, and capability metadata only from information in the repo, an authoritative source, or the user. The gateway's `/v1/models` response confirms IDs and reported context lengths, not Codex reasoning or tool capabilities. Reuse shared provider metadata only when it applies to the requested model; ask for missing required details rather than inventing support.
6. Validate both files as JSON and check that every requested ID appears once, every entry sets `supports_search_tool` to `true` and defines both context fields, unrelated entries remain, and the instruction fields match. Write both files only after the complete update is ready. Report the changed models and files, then ask the user to restart Codex if needed to reload the catalog.

## Boundaries

- Update the bundled source and the active Codex-home copy together so later setup runs retain the change.
- Preserve unrelated catalog entries and formatting conventions; replace an existing entry with the same slug instead of adding a duplicate.
- Do not edit `config.toml`, profiles, provider credentials, or `~/.codex/models_cache.json` in this workflow. For a sync-only update, edit the installed catalog directly as above; do not run setup-codex or contact the gateway for it.
- Never read, print, log, or report the value of `experimental_bearer_token` or the saved 9Router API key.
