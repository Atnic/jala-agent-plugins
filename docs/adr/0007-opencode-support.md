# Support OpenCode with generated glue configuration and one TypeScript plugin

Make the supported plugins usable from OpenCode with a hybrid, glue-first
form: fourteen plugins receive only OpenCode-compatible plugin exposure
(generated OpenCode configuration declaring their `skills` sources and
`mcp.servers` entries, with no TypeScript package), while `scheduler`
additionally receives the repository's single genuine OpenCode plugin, a small
TypeScript shim that feeds synthesized payloads to the existing Python
scheduling core through a new `opencode` engine rather than rewriting or
forking that core. All generated OpenCode configuration — one file per plugin
plus a root convenience config for working inside this checkout — is derived
from the canonical Agent Plugins manifests by
`scripts/generate_opencode_config.py` and committed alongside them, with a
`--check` mode that fails on drift; distribution stays git-based with no npm
publishing, and `microsoft-office-addin` is excluded from OpenCode entirely
because its Codex chat bridge has no meaning there and its document tools are
deferred with it rather than partially shipped.

## Considered Options

- **All-TypeScript plugins**: rejected. Sixteen TypeScript packages would
  duplicate what declarative configuration already expresses for skills and
  MCP servers, and would grow the TypeScript surface to every plugin for no
  behavioral gain.
- **Hand-maintained OpenCode configuration**: rejected. A second, hand-kept
  copy of each plugin's skills and MCP declarations would drift from the
  manifests silently; generation keeps the manifests as the single source of
  truth.
- **Pilot-first rollout**: rejected as the end state. Shipping only a pilot
  plugin would leave the remaining plugins OpenCode-incompatible by default;
  the `gog` pilot de-risked the generator's sequencing, but the support scope
  was decided for all fifteen included plugins.
- **Fully-TypeScript scheduler**: rejected. Rewriting the scheduling core
  (occurrence calculation, delivery, platform timers) in TypeScript would
  fork the proven Python implementation that already serves the Claude and
  Codex engines; the shim reuses it through the `opencode` engine instead.

## Consequences

- The Agent Plugins manifests remain canonical. Changing a plugin's skills or
  MCP declaration requires regenerating its OpenCode configuration, and
  `--check` fails when committed generated files are stale.
- The TypeScript surface stays minimal: one package, `scheduler/opencode`,
  whose version mirrors the scheduler manifest, delegating all scheduling
  behavior to the single Python core shared by every host.
- Users install glue plugins from a git checkout by merging a generated
  snippet into their OpenCode configuration and adjusting its path prefix
  once for global installs; there is no npm publishing pipeline.
- `microsoft-office-addin` remains Codex-only in OpenCode terms: no generated
  configuration is emitted for it, and its Office document tools are not
  exposed separately.
- Loading is not uniform across OpenCode versions: on v2.0.29 a config
  `plugins` entry for the scheduler package was probed not to execute
  `setup()`, while `.opencode/plugins/` auto-load did, so the README documents
  the auto-load path as the verified install route for that version.
- "OpenCode-compatible" certifies the exposure mechanism (skills, MCP
  servers, CLIs), not that every skill body is host-neutral.
