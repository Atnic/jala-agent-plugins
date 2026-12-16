# Maintaining Tableu Site Plugin

Read the [architecture map](README.md#architecture-and-extension-points) before
changing implementation. Agent operation starts at
[`tableu-site/SKILL.md`](skills/tableu-site/SKILL.md); login/recovery starts at
[`tableu-site-setup/SKILL.md`](skills/tableu-site-setup/SKILL.md).

- Keep one CLI entry point. Put request construction and state handling in the
  responsible module; keep CLI dispatch to argument/input/result handling.
- Select sites by actual content URL using `--site`; preserve per-request site
  verification, isolated native entries and legacy single-site readability.
  Keep concurrent native updates locked and preserve other sites on failure.
- For a new endpoint, establish read/write semantics and live evidence first.
  Update the verified contract registry for a read, or add a dedicated workflow
  for a mutation. Source discovery alone does not qualify a route for execution.
- For a recheck, follow the source repository's
  [check-log guide](../docs/research/tableau-endpoint-checks.md). Append the actual
  timestamp and outcome, retain prior attempts and update the matching contract
  summary. Metadata maintenance is not a live verification timestamp.
- Keep operational instructions in workflow references, historical evidence in
  the research inventory, and module ownership in the architecture map.
  Alphabetize documentation indexes, reference tables and file listings; retain
  workflow steps and append-only evidence in their required sequence.
- For behavior changes, use the corresponding offline test file and the
  [validation instructions](tests/README.md). An offline pass does not establish
  live endpoint support. Use read-only smoke for session/transport changes;
  production mutations require their own user authorization.

Host manifests/catalogs follow the repository's create-plugin workflow. Runtime
credentials and captured session requests stay outside repository files.
