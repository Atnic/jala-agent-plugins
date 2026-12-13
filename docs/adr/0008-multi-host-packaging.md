# Synchronize multi-host packaging with one hosts declaration, a generator for repo-owned artifacts, and a validator for hand-owned host manifests

Adopt a lean hybrid, extending ADR-0007 rather than superseding it. Each
plugin declares its Selected hosts once, in its canonical root
`plugin.json`, under `extensions.tech.jala.hosts`. The declaration records
selection and exclusion reasons only — no per-host text overrides:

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

The default is all three Hosts: a missing namespace or a missing host entry
means selected, and every exclusion must carry a non-empty `reason` (a
`reason` on a selected host is malformed). The only exclusions are
`microsoft-office-addin` (Claude Code and OpenCode, because its Codex-only
Office bridge has no meaning there) and `mattpocock-skills-engineering` /
`mattpocock-skills-productivity` (Claude Code, because they are Codex-packaged
upstream skill collections), giving an effective matrix of Codex 16/16,
Claude Code 13/16, and OpenCode 15/16. `felix-agent` stays selected on every
Host; its provider limitation is a feature limitation documented by its own
setup skill, not a packaging exclusion.

`scripts/generate_opencode_config.py` is declaration-driven (no hardcoded
plugin lists and no plugin-name special cases) and owns only repo-owned,
derived artifacts: per-plugin `opencode.json` for OpenCode-selected plugins,
the root convenience `opencode.json` in scan (full-set) runs, both
marketplace catalogs (merged, never normalized), portable `mcp.json` for
every MCP plugin, and `.mcp.claude.json` for every Claude-selected MCP
plugin. Host manifests (`.codex-plugin/plugin.json`,
`.claude-plugin/plugin.json`) remain hand-owned;
`.agents/skills/create-plugin/scripts/validate_plugin.py` polices them
against the declaration repo-wide in CI. MCP canonical remains the
hand-authored `.mcp.json` in `${PLUGIN_ROOT}` dialect; every host-facing MCP
file is a generated derivative. Evidence is structural only: generator
`--check`, the validator passing for all 16 plugins, generator/validator
tests, and the existing OpenCode schema CI. No runtime smoke install is
required by this decision.

## Considered Options

- **Manual status quo**: rejected. Host selection was implicit, the
  generator kept its own `DEFAULT_PLUGINS`/`EXCLUDED_PLUGINS` lists plus a
  `scheduler` name check, catalog membership could mean something different
  from host support (plugins listed in the Codex catalog with no Codex
  manifest), scalar fields drifted between root and host manifests (only 3
  of 16 plugins agreed everywhere), MCP declarations existed in duplicate
  dialects with no single source (`google-play-console` had no portable
  `mcp.json`), and the structural validator was exercised in CI only for
  `scheduler` and knew nothing about OpenCode or host selection.
- **Full host-manifest generation**: rejected for now and deferred. A
  generator rewriting `.codex-plugin/plugin.json` and
  `.claude-plugin/plugin.json` from the root manifest would need override
  mechanics for legitimate per-host copy (`interface`, catalog copy,
  hand-owned optional fields such as `displayName`/`icon`/`keywords`), the
  legacy Codex manifest is a compatibility fallback because Codex's portable
  path consumes the root manifest and `mcp.json`, and host manifests are
  small enough to police with the validator instead. Revisit triggers are
  recorded under Consequences.
- **Declaration outside `extensions`**: rejected. The portable schema uses
  `additionalProperties: false`, so `extensions` is the schema-sanctioned
  extensible location in the root manifest; the exact namespace
  `tech.jala` is fixed here once and shared by the generator and the
  validator, which each carry the same parser behavior.
- **Generator owning MCP dialects by hand-maintained copies**: rejected.
  The canonical `.mcp.json` is the only derivation source (derived
  directly, never through manifest-pointed files); portable `mcp.json`
  maps `http` to `streamable-http`, makes `type: "stdio"` explicit, adds
  `$schema`, and preserves `${PLUGIN_ROOT}` placeholders only in
  `args`/`env`/`cwd`; `.mcp.claude.json` redeclares every server with
  `${CLAUDE_PLUGIN_ROOT}` placeholders in `args`/`env`, no `cwd`, and `http`
  kept as `http`. Anything a target dialect cannot represent — unknown
  server fields such as `oauth`/`headers`/`headersHelper`, `ws` or other
  non-stdio/http transports, placeholders in `command`/`url`, unknown
  placeholder names, and relative args combined with a non-default `cwd` —
  fails loud, naming the plugin and server, instead of being dropped
  silently.

## Consequences

- One declaration, two readers. All 16 root manifests declare Selected
  hosts under `extensions.tech.jala.hosts` (default: all three Hosts). The
  generator discovers plugins by scanning directories containing
  `plugin.json` (sorted, with manifest `name` required to match the
  directory), removes the earlier hardcoded lists, and emits an OpenCode
  TypeScript `plugins` entry for any OpenCode-selected plugin that has
  `opencode/package.json` (structural detection generalizing the
  `scheduler` precedent; `scheduler` is the only such package today).
  Sorted scanning may reorder entries in the root `opencode.json`
  compared with any earlier hand-maintained order; the reordering is
  semantically equivalent, since its skills, plugin entries, and MCP
  server names are consumed as a set, not by position. A
  partial run naming plugins regenerates only those plugins' OpenCode
  configs and MCP derivatives, refuses an explicitly named
  OpenCode-excluded plugin, and leaves the root config and catalogs alone;
  scan mode also removes generated files left stale by an exclusion.
- Catalogs are merged, not normalized. Membership comes from the
  declarations, Codex `policy` from a generator template constant
  (`{"installation": "AVAILABLE", "authentication": "ON_INSTALL"}`),
  Codex `category` from the root Codex interface, and existing entry text
  and entry order are preserved. A brand-new Claude entry's description
  falls back to the root interface `shortDescription` (or the root
  `description` when there is none); a missing catalog file fails loud
  instead of being recreated, because the merge would lose hand-written
  entry text.
- The validator polices hand manifests. For a plugin with a declaration it
  requires a host manifest for every Selected host and none for an excluded
  host (OpenCode has no hand-owned host manifest: the validator instead
  requires the generated `<plugin>/opencode.json` when OpenCode is
  selected and none when it is excluded), requires catalog membership to
  equal the declaration exactly (one entry for a selected host, none for
  an excluded host), requires `name`, `version`, `description`, `author`,
  and `repository` in each host manifest to equal the root values, and
  requires component pointers to match reality: the `skills` pointer
  rule is host-conventional (required in Codex manifests when a skills
  directory exists; Claude Code discovers `skills/` by convention and
  tolerates its absence; a declared path must resolve on any Host),
  `mcpServers` points at `./.mcp.json` for Codex and `./.mcp.claude.json`
  for Claude Code when the canonical `.mcp.json` exists, and `hooks` points
  at `./hooks/codex.json` / `./hooks/claude.json` when those files exist.
  Optional host fields (`displayName`, `icon`, `keywords`, `interface`
  content) stay hand-owned and unchecked. A repository with no declaration
  keeps the previous manifest-presence behavior (legacy branch, including
  the legacy Claude version omission), so the skill still works for foreign
  repositories. Declaration-driven failures name the canonical root
  manifest to edit and the exact validator command for that plugin; CI runs
  the validator for all 16 plugins alongside generator `--check`.
- Hand-owned and generated files are now unambiguous. Canonical/hand-owned:
  root `plugin.json` (including the hosts declaration), host manifests,
  `.mcp.json`, skills, hooks files, and server code. Generated (do not
  edit): per-plugin and root `opencode.json`, both marketplace catalogs,
  portable `mcp.json`, and `.mcp.claude.json`. The authoring loop is:
  declare hosts in the root manifest, edit canonical sources and hand
  manifest scalar fields, run the generator, run the validator.
- Explicit non-normalizations remain. Root manifests keep their current
  non-strict-schema fields (top-level `skills` in four plugins, missing
  `$schema` in `jala-app`), `defaultPrompt` keeps its legal string-or-array
  shape per plugin, and host-specific interface and catalog copy stays
  hand-authored. The `scheduler` TypeScript package is not generated; its
  `package.json` version mirror remains guarded by its existing test.
- Accepted unverified runtime surfaces (structural checks cannot observe
  these, and no runtime smoke install is required): OpenCode v2.0.29 does
  not execute config `plugins` entries for `scheduler` (the README documents
  the verified `.opencode/plugins/` auto-load path for that version);
  Claude Code's undocumented tolerance of `cwd` in the canonical
  `.mcp.json` it loads before the Claude derivative overrides it, and
  whether Claude Code actually launches `google_play_console` from
  `.mcp.claude.json`, which is inferred from documented merge/expansion
  semantics rather than observed; and Codex desktop ingestion behavior for
  legacy MCP placeholders, which differs from the CLI source. If a runtime
  smoke test is ever adopted, `google-play-console` under Claude Code is
  the first candidate.
- Revisit full host-manifest generation when any trigger is measured:
  the plugin count approaches roughly 40, manual drift fixes become a
  measured burden, the contributor set grows substantially, or a public
  submission path requires exact host manifests. Until then, the validator
  is the policing mechanism for hand-owned host manifests.
- ADR-0007 is extended, not superseded: its decisions that manifests are
  canonical, OpenCode configuration is generated and committed with
  `--check`, distribution stays git-based, `microsoft-office-addin` is
  excluded from OpenCode, and `scheduler` is a TypeScript shim over the
  Python core all still hold.
