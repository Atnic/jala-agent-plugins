---
name: create-plugin
description: Create a plugin in this repository, including its host packaging (Codex, Claude Code, and OpenCode), generated marketplace registration, documentation, and validation.
---

# Create plugin

Produce a complete, reviewable plugin in this repository. Keep changes in the working tree; commit, push, install, or publish when requested.

## 1. Establish the package

Inspect repository instructions, working-tree status, catalogs, and comparable plugins. Read repository identity and conventions from their maintained sources. Resolve purpose, identifier, supported hosts, components, tools, and prerequisites; ask only for missing decisions. Handle an existing destination as an explicit update.

**Done:** destination, hosts, components, and dependencies are known; unrelated changes are preserved.

## 2. Author

Read [packaging](references/packaging.md) when selecting manifests, components, and catalog entries. Consult official host documentation when examples leave compatibility uncertain. Use `skill-creator` when available. Create only components and resources needed by the request. Describe required tools accurately: guidance alone does not install execution capabilities.

Declare the Selected hosts (Codex, Claude Code, and OpenCode) once in the root `plugin.json` under `extensions.tech.jala.hosts`, then author the canonical sources (root manifest, skills, canonical `.mcp.json`) and the hand-owned Codex/Claude host manifests for the selected hosts; OpenCode exposure is generated, not hand-authored. Host manifests copy `name`, `version`, `description`, `author`, and `repository` from the root manifest.

**Done:** requested components exist, manifests agree, and host packaging and prerequisites are accounted for.

## 3. Brand when applicable

Read [branding](references/branding.md) when preparing or reviewing assets. Use supplied or verified official artwork and inspect the rendered result. Without suitable artwork, omit optional asset fields and report the limitation.

**Done:** declared assets exist and have been inspected; preview limitations are recorded.

## 4. Register and document

Do not hand-register the plugin in a catalog and do not hand-edit generated files (per-plugin and root `opencode.json`, both marketplace catalogs, portable `mcp.json`, `.mcp.claude.json`). Catalog membership and the OpenCode and MCP derivatives are generated from the hosts declaration and the canonical sources: run `python3 scripts/generate_opencode_config.py` from the repository root (a scan/full-set run owns the catalogs and root `opencode.json`; naming plugins regenerates only those plugins' OpenCode configs and MCP derivatives). Preserve existing catalog entry text — generation merges membership and never rewrites hand-written entry copy. Write its README and update the root inventory, layout, installation references, and prerequisites. Verify unfamiliar commands against current CLI help or official documentation. Distinguish published Git sources from local unpublished changes.

**Done:** catalog sources resolve to the package and documentation covers every selected host.

## 5. Validate and deliver

After editing, regenerate and validate, in this order: `python3 scripts/generate_opencode_config.py`, then `python3 scripts/generate_opencode_config.py --check`, then `python3 <this-skill>/scripts/validate_plugin.py <plugin-directory>` from the repository (use `--repo-root <root>` for another repository or isolated fixture; a repository with no hosts declaration keeps the validator's legacy behavior). Run available skill-format and host checks separately; the structural validator does not parse skill YAML or certify host compatibility. Correct failures within scope — declaration-driven failures name the canonical root manifest to edit and the exact command to re-run.

Report package name, version, checks, runtime limitations, and how to try it.

**Done:** structural checks pass and remaining compatibility or execution uncertainty is explicit.
