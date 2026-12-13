# Packaging

Read the current catalogs and a plugin with comparable components instead of copying a frozen manifest template. Retrieve repository identity from Git. Consult official host documentation for unsupported or uncertain fields.

## Components and hosts

Every package has root `plugin.json`. Skills live under `skills/<skill-name>/SKILL.md`; use lowercase hyphenated names and YAML frontmatter containing `name` and `description`. Keep supporting material behind pointers that state when to read it.

Declare the Selected hosts once in the root manifest, under `extensions.tech.jala.hosts`:

```json
"extensions": {
  "tech.jala": {
    "hosts": {
      "codex": {"selected": true},
      "claude": {"selected": false, "reason": "why not Claude Code"},
      "opencode": {"selected": true}
    }
  }
}
```

A missing namespace or host entry means selected (the default is all three
Hosts: Codex, Claude Code, and OpenCode); every exclusion must carry a
non-empty `reason`, and a `reason` on a selected host is malformed. The
declaration records selection and reasons only — no per-host text overrides.
OpenCode has no hand-owned host manifest: an OpenCode-selected plugin is
exposed by its generated `opencode.json`, and any OpenCode-selected plugin
with `opencode/package.json` additionally gets a generated `plugins` entry
for that TypeScript package.

Package Codex compatibility under `.codex-plugin/plugin.json` and Claude
Code compatibility under `.claude-plugin/plugin.json` only for selected
hosts (present a manifest for every selected host, none for an excluded
host). Host manifests are hand-owned: their `name`, `version`,
`description`, `author`, and `repository` must equal the root manifest
values — edit the root manifest first, then copy the scalars. An explicit
null or empty version is invalid. A Codex skills package declares its
skills directory (`"skills": "./skills/"` when a `skills/` directory
exists); other Hosts tolerate absence, and any declared skills path must
resolve. Host support requires the appropriate component configuration,
not merely a manifest. Optional host fields (`displayName`, `icon`,
`keywords`, `interface` content) are hand-owned and unchecked by the
validator.

MCP-only packages are valid. The canonical, hand-authored MCP source is
the root `.mcp.json` in `${PLUGIN_ROOT}` dialect; never edit the generated
derivatives. The generator derives portable `mcp.json` for every MCP
plugin (`$schema` added, `type: "stdio"` made explicit, `http` mapped to
`streamable-http`, `${PLUGIN_ROOT}` preserved only in `args`/`env`/`cwd`)
and `.mcp.claude.json` for every Claude-selected MCP plugin (every server
redeclared, `${PLUGIN_ROOT}` → `${CLAUDE_PLUGIN_ROOT}` in `args`/`env`,
`cwd` dropped, `http` kept as `http`). A host manifest's `mcpServers`
points at the expected file per Host: `./.mcp.json` for Codex,
`./.mcp.claude.json` for Claude Code. Include only identified servers and
actual transport configuration. Keep secrets outside the package; document
authentication and installation prerequisites. The validator checks
configuration structure and paths, not connectivity. Derivation fails loud —
instead of silently dropping anything — on fields a target dialect cannot
represent (such as `oauth`, `headers`, or `headersHelper`), `ws` or other
non-stdio/http transports, placeholders in `command` or `url`, unknown
placeholder names, and relative args combined with a non-default `cwd`;
fix the canonical `.mcp.json` and regenerate.

New packages start at `0.1.0`. For updates, inspect that plugin's release
history and conventions. A plugin with a hosts declaration is validated
strictly, so its host manifests must carry the root version and scalars;
intentional legacy version omission is preserved only in repositories with
no declaration, where the validator keeps its previous manifest-presence
behavior (Codex version required, a declared Claude version must match,
an absent Claude version tolerated).

## Registration

Do not hand-register a package in a catalog: both marketplace catalogs
(`.agents/plugins/marketplace.json` for Codex, `.claude-plugin/marketplace.json`
for Claude Code) are generated, merged artifacts. Membership comes from the
hosts declarations (exactly one entry per selected host, none for an
excluded host, with a source resolving to the package root), Codex
`policy` from a generator template and `category` from the root Codex
interface, and existing entry text and entry order are preserved — so write
hand-written catalog copy once and let the generator keep it. Preserve
unrelated registrations and policies; a missing catalog file fails loud
rather than being recreated, because the merge would lose entry text.

Also generated, and never hand-edited: per-plugin `opencode.json`, the root
convenience `opencode.json` (scan/full-set runs only), portable `mcp.json`,
and `.mcp.claude.json`. Edit the canonical sources (root manifest, host
manifest scalars, canonical `.mcp.json`) and regenerate:

```bash
python3 scripts/generate_opencode_config.py
python3 scripts/generate_opencode_config.py --check
python3 .agents/skills/create-plugin/scripts/validate_plugin.py <plugin>
```

Naming plugins on the generator command line regenerates only those
plugins' OpenCode configs and MCP derivatives (an explicitly named
OpenCode-excluded plugin is refused) and leaves the root config and
catalogs alone.

Author/display metadata comes from the request and repository conventions. Optional visual assets and capabilities must describe the actual package. Review README prerequisites and installation instructions alongside the manifests.

## Structural validator

With a hosts declaration, the validator additionally requires the host
manifest per selected Host (and none for an excluded Host), catalog
membership equal to the declaration, scalar equality with the root manifest,
the per-Host `mcpServers` pointers above, and `hooks` pointing at
`./hooks/codex.json` / `./hooks/claude.json` when those files exist; its
failures name the canonical root manifest to edit and the exact validator
command for the plugin. Without a declaration it keeps the previous
manifest-presence behavior. Either way it supports conventional `skills/`,
a declared `skills` path, root `.mcp.json`, and explicit `mcpServers` paths
or inline server maps. Local paths stay within the plugin; catalog sources
stay within the repository. Remote catalog sources are outside this local
creation workflow. Unsupported declarations should be resolved against
official host documentation rather than worked around merely to pass validation.

A pass establishes local consistency only. Run available skill YAML validators and host schema checks separately, and report any unavailable checks.

## Host workflow evidence

When a change affects setup or lifecycle instructions, review the installed
package's entry flow in each host claimed as verified. Check that the required
tools and UI controls actually exist there, and that create/list/edit/stop use
the same durable native IDs. A CLI hook fixture plus a separate native scheduler
probe does not establish that the installed desktop setup works. Describe
unexercised hosts and restart/catch-up guarantees explicitly; structural tests
and CI do not substitute for those observations.
