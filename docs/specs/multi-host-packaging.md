# Spec: Multi-Host Packaging Sync (Lean Hybrid)

## Problem Statement

Developing an Agent Plugin in this repository means keeping host packaging in
sync by hand across three Hosts — Codex, Claude Code, and OpenCode. The
canonical root `plugin.json` is edited once, but the consequences are spread
over hand-maintained copies: `.codex-plugin/plugin.json`,
`.claude-plugin/plugin.json`, both marketplace catalogs, MCP declarations in
two dialects, and the generated OpenCode configuration.

This has already produced measurable drift and silent ambiguity:

- Version and description drift between the root manifest and host manifests
  is pervasive (for example `crisp-jala` is 0.2.1 at the root but 0.2.0 in
  both host manifests); only 3 of 16 plugins currently agree everywhere.
- Which Hosts a plugin is selected for is implicit. `figma-ui` and
  `mattermost-jala` are listed in the Codex marketplace with no Codex
  manifest at all; `mattpocock-skills-*` have no Claude manifest; the
  OpenCode generator keeps its own hardcoded plugin lists
  (`DEFAULT_PLUGINS`, `EXCLUDED_PLUGINS`) plus a hardcoded special case for
  `scheduler`.
- The structural validator that could catch drift is only exercised in CI
  for `scheduler`, and it knows nothing about OpenCode or host selection.
- MCP declarations exist in duplicate dialects (`.mcp.json` and portable
  `mcp.json`) with no single source; `google-play-console` has no portable
  file at all, and its `${PLUGIN_ROOT}` placeholders are read literally by
  Claude (which only expands `${CLAUDE_PLUGIN_ROOT}`), so its MCP server is
  inferred broken in Claude while passing every structural check.
- The authoring workflow (`create-plugin` skill, `packaging.md`) does not
  mention OpenCode at all, so the next developer has no single place that
  describes how a change reaches every Host.

## Solution

Adopt a lean hybrid: **one explicit declaration of Host selection in the
canonical root manifest, a generator that owns only repo-owned artifacts,
and a validator that polices the hand-maintained host manifests.**

- Each plugin declares its Selected hosts (and exclusions with reasons) in
  its root `plugin.json`, under the schema-sanctioned `extensions`
  namespace. Default is all three Hosts. The only exclusions are
  `microsoft-office-addin` (Claude Code and OpenCode) and
  `mattpocock-skills-engineering` / `mattpocock-skills-productivity`
  (Claude Code).
- The existing generator in `scripts/generate_opencode_config.py` becomes
  declaration-driven (no hardcoded plugin lists, no plugin-name special
  cases) and additionally owns: both marketplace catalogs (merged, not
  normalized), portable `mcp.json` derived from canonical `.mcp.json`, and
  `.mcp.claude.json` derived for Claude-selected MCP plugins.
- Host manifests (`.codex-plugin/`, `.claude-plugin/`) remain hand-owned.
  The validator becomes declaration-driven and runs repo-wide in CI: for
  every Selected host it requires the host manifest to exist, requires
  catalog membership to match the declaration exactly, and rejects drift in
  copied scalar fields and component pointers.
- MCP canonical remains the hand-authored `.mcp.json`; every host-facing
  MCP file is a generated dialect derivative, failing loud on anything
  unmappable instead of dropping it silently.
- The decision, its rationale, its accepted risks, and the trigger for
  revisiting a full generator are recorded in ADR-0008; the authoring
  workflow documents (`create-plugin`, `packaging.md`, README) are updated
  to describe the loop.

## User Stories

1. As a plugin developer, I want to declare a plugin's Selected hosts once in its root manifest, so that every tool (generator, validator, catalogs) agrees on where the plugin ships.
2. As a plugin developer, I want marketplace entries and OpenCode configuration generated from that declaration, so that adding or excluding a plugin never requires editing hardcoded lists in a script.
3. As a plugin developer, I want CI to reject a host manifest whose name, version, description, author, or repository no longer matches the root manifest, so that release drift is caught before merge instead of discovered later.
4. As a maintainer adding a new plugin, I want the two currently missing Codex manifests (`figma-ui`, `mattermost-jala`) to exist and pass the same checks as every other plugin, so that catalog membership never again means something different from host support.
5. As a Codex user, I want every MCP plugin to have a portable `mcp.json` consistent with its canonical `.mcp.json`, so that the portable path Codex actually consumes cannot silently diverge (today `google-play-console` has none).
6. As a Claude Code user, I want MCP servers from plugins to use `${CLAUDE_PLUGIN_ROOT}` placeholders, so that local MCP servers such as `google_play_console` actually launch instead of receiving literal `${PLUGIN_ROOT}` text.
7. As a future developer modifying this packaging machinery, I want one ADR plus an updated authoring workflow that state which files are generated, which are hand-owned, and the exact commands to regenerate and validate, so that I never hand-edit a generated file or edit a canonical source in the wrong place.
8. As a reviewer, I want the migration delivered as one PR whose commits separate machinery, plugin updates, and documentation, so that the generated and synchronized files can be reviewed as consequences of the machinery rather than as 16 unrelated edits.

## Delivery Decisions

- **Host declaration location:** root `plugin.json` under `extensions`
  (the only schema-sanctioned extensible location in the portable schema,
  which uses `additionalProperties: false`). Content is selection and
  exclusion reasons only — no per-host text overrides. The exact namespace
  name is an implementation choice to be fixed once in ADR-0008 and shared
  by generator and validator.
- **Default matrix:** every plugin selected on all three Hosts except
  `microsoft-office-addin` (Codex only) and `mattpocock-skills-*` (no
  Claude Code). `felix-agent` remains a Selected host package on Claude
  Code; its provider limitation is a feature limitation already explained
  by its own setup skill, not a packaging exclusion.
- **Generator scope (owns):** per-plugin `opencode.json`, root aggregate
  `opencode.json` (full-set runs only, existing semantics),
  `.agents/plugins/marketplace.json` and `.claude-plugin/marketplace.json`
  (merged: membership from declarations, Codex `policy` as a generator
  template constant, `category` from the root Codex interface, existing
  entry text and entry order preserved), portable `mcp.json`, and
  `.mcp.claude.json` for MCP plugins selected on Claude Code.
- **Generator discovery:** plugin set comes from scanning plugin
  directories and their declarations. `DEFAULT_PLUGINS`,
  `EXCLUDED_PLUGINS`, and the `scheduler` name check in `_plugin_entries`
  are removed. An OpenCode TypeScript entry is emitted for any
  OpenCode-selected plugin that has `opencode/package.json` (structural
  detection, per the `scheduler` precedent in ADR-0007).
- **Validator scope (owns):** for each plugin, read the declaration;
  require a host manifest per Selected host and none required for
  excluded hosts; require catalog membership to equal the declaration;
  require `name`, `version`, `description`, `author`, and `repository`
  in each host manifest to equal the root values; require component
  pointers to match reality (`skills` declared when a skills directory
  exists, `mcpServers` pointing at the expected MCP file per host,
  `hooks` pointing at `hooks/codex.json` / `hooks/claude.json` when those
  files exist). Optional host fields (`displayName`, `icon`, `keywords`,
  `interface` content) are hand-owned and unchecked. The validator runs
  for all 16 plugins in CI alongside generator `--check`.
- **MCP dialect rules:** canonical source is the hand-authored `.mcp.json`
  in `${PLUGIN_ROOT}` dialect. Derived `mcp.json` maps `http` →
  `streamable-http`, makes `type: "stdio"` explicit, adds `$schema`, and
  preserves placeholders only in `args`/`env`/`cwd`. Derived
  `.mcp.claude.json` redeclares every server with
  `${CLAUDE_PLUGIN_ROOT}` placeholders and no `cwd`, and is pointed to by
  the hand-authored Claude manifest — exploiting Claude's documented
  merge (later same-name server wins) so the Claude dialect is the one
  that takes effect. Unmappable input fails loud: server fields such as
  `env`/`headers`/`oauth` unsuitable for a target dialect, `ws` servers,
  placeholders in portable `command`, and relative args combined with a
  non-default `cwd`.
- **Migration:** one PR, three commits — (1) declarations, generator,
  validator, CI, tests; (2) plugin updates (scalar sync in host manifests,
  missing Codex manifests for `figma-ui`/`mattermost-jala`, Claude
  `mcpServers` pointers to `.mcp.claude.json`, generated artifacts);
  (3) documentation (ADR-0008, README generated-files inventory,
  `create-plugin` skill and `packaging.md`).
- **Evidence standard:** structural only. Generator `--check` clean,
  validator green repo-wide, generator/validator tests covering the
  shapes in this repo, and the existing OpenCode schema CI. No runtime
  smoke install is required by this spec (see Further Notes).
- **Explicitly not normalized:** root manifests keep their current
  non-strict-schema fields (top-level `skills` in four plugins, missing
  `$schema` in `jala-app`); `defaultPrompt` keeps its current legal
  string-or-array shape per plugin; host-specific interface and catalog
  copy stays hand-authored. A full generator that rewrites host manifests
  was considered and deferred (see Out of Scope).

## Success Criteria

- All 16 root manifests parse a hosts declaration; the effective matrix is
  Codex 16/16, Claude Code 13/16, OpenCode 15/16, matching the exclusions
  above, and neither generator nor validator contains hardcoded plugin
  lists or plugin names.
- `python3 scripts/generate_opencode_config.py --check` exits clean, and
  regenerated OpenCode configs show no unintended diffs from today's
  committed files.
- Both marketplace catalogs are generator outputs whose membership equals
  the declarations exactly, with no entry text changed by generation.
- Every MCP plugin (5) has a portable `mcp.json` whose servers match the
  canonical `.mcp.json` under the mapping rules; `google-play-console`
  gains the portable file it lacks today.
- Every MCP plugin selected on Claude Code (4: `figma-ui`,
  `google-play-console`, `mattermost-jala`, `metabase-jala`) has a
  `.mcp.claude.json` that redeclares all of its server names, contains no
  `${PLUGIN_ROOT}` placeholder and no `cwd`, and is the file its Claude
  manifest points to. `microsoft-office-addin` has no Claude derivative.
- The validator passes for all 16 plugins in CI (not only `scheduler`),
  and deliberately introduced drift in a copied scalar field, a missing
  host manifest, or a catalog membership mismatch makes it fail with a
  message naming the canonical file to edit and the command to run.
- `figma-ui` and `mattermost-jala` have `.codex-plugin/plugin.json`
  manifests that pass the validator, closing the listed-but-manifestless
  gap.
- `validate_plugin.py` and generator tests cover: declaration-driven
  discovery and exclusions, generic TypeScript-entry detection, scalar
  drift rejection, catalog membership, MCP dialect derivation including
  the fail-loud cases, and the Claude redeclare-all invariant.
- ADR-0008 exists and records the lean-hybrid decision, rejected
  alternatives (full generation, manual status quo), accepted risks, and
  the revisit trigger; `packaging.md`/`create-plugin` describe the
  declare → edit canonical → regenerate → validate loop including
  OpenCode; README lists generated files as do-not-edit.

## Out of Scope

- A full generator rewriting `.codex-plugin/plugin.json` /
  `.claude-plugin/plugin.json` from the root manifest. Deferred
  deliberately: the legacy Codex manifest is a compatibility fallback
  (Codex's portable path consumes the root manifest and `mcp.json`), host
  manifests are small, and full generation would need override mechanics
  for legitimate per-host copy. Revisit triggers are recorded in
  ADR-0008 (roughly: plugin count approaching ~40, manual drift fixes
  becoming a measured burden, many contributors, or a public submission
  path requiring exact host manifests).
- Runtime verification (installing plugins into Codex/Claude Code/OpenCode
  and exercising MCP servers). Success is structural by deliberate
  decision; known unverified runtime surfaces are listed in Further Notes.
- Normalizing root manifests to strict portable-schema compliance,
  normalizing `defaultPrompt` shapes, or deriving `displayName`/`icon`
  into Claude manifests.
- Adding Hosts beyond Codex, Claude Code, and OpenCode; generating
  READMEs, skills, hooks files, server code, or the `scheduler` TypeScript
  package (its `package.json` version mirror remains guarded by its
  existing test).
- Feature work disguised as packaging: Claude/OpenCode support for
  `microsoft-office-addin`, Claude support for the Felix provider, or
  Claude manifests for `mattpocock-skills-*`.
- Publishing the plugin collection anywhere new, or any npm/OpenCode
  marketplace pipeline (distribution stays git-based per ADR-0007).

## Further Notes

- **Unverified runtime surfaces (accepted, recorded in ADR-0008):**
  OpenCode v2.0.29 not executing config `plugins` entries for
  `scheduler` (already documented in the README); Claude's undocumented
  tolerance of `cwd` in the canonical `.mcp.json` it loads before the
  Claude derivative overrides it; Codex desktop ingestion behavior for
  legacy MCP placeholders, which differs from the CLI source. Structural
  checks cannot observe any of these.
- **Open measure:** whether Claude Code actually launches
  `google_play_console` from `.mcp.claude.json` after this change is
  inferred from documented merge/expansion semantics, not observed. If a
  future runtime smoke test is ever adopted, this plugin is the first
  candidate.
- **Namespace naming:** the exact `extensions` namespace for the hosts
  declaration (for example `tech.jala`) is unsettled in this spec; it
  must be chosen once, documented in ADR-0008, and shared by generator
  and validator so the declaration has exactly one reader each.
- **Relationship to ADR-0007:** this spec extends ADR-0007's
  "manifests are canonical, OpenCode config is generated" decision to
  host selection, catalogs, and MCP dialects, while narrowing the
  earlier full-generation ambition recorded during planning. ADR-0007
  itself is not superseded.
- **Skills are already shared:** skill bodies live in one `skills/` tree
  per plugin for all Hosts; this spec changes packaging metadata and
  MCP/catalog artifacts only. Skill bodies that contain host-specific
  guidance (for example provider setup skills) remain hand-authored
  per-host concerns inside that shared tree.
