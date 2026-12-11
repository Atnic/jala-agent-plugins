---
name: felix-agent-claude-setup
description: Explain why Claude Code cannot use a Felix connection yet, and point to the supported Codex/OpenCode setup. Use for the prompts "Setup Felix Claude", "Setup Claude Felix", bare "Setup Felix" while running in Claude Code, and their "Revert Setup Felix Claude" counterparts.
---

# Felix in Claude Code: not supported yet

Felix inference serves the OpenAI **Responses API** (used by the Codex and
OpenCode provider setups). Claude Code requires the **Anthropic Messages
API**, which Felix does not expose — this plugin's supported API catalog has
no Anthropic route, and a probed instance answers `POST /v1/messages` with
`unsupported_operation` while `/v1/responses` is its live inference route.
There is therefore no Claude Code provider configuration to write: do not
point Claude's `ANTHROPIC_BASE_URL` at a Felix instance, and do not write a
Felix token into Claude settings.

Prompt mapping:

- “Setup Felix Claude”, “Setup Claude Felix”, or bare “Setup Felix” while
  running in Claude Code: explain the Responses-vs-Messages limitation and
  offer the supported paths below. Running
  `python3 <plugin-root>/scripts/manage.py setup-claude` prints the same
  sanitized explanation (exit 1) without needing a connection.
- “Revert Setup Felix Claude” or bare “Revert Setup Felix” in Claude Code:
  nothing was ever configured for Claude Code, so there is nothing to revert
  there. Run `manage.py revert-claude` only to surface the same explanation.

Supported alternatives, including from this Claude Code session (they edit
the other harness's own config files):

- Codex: `felix-agent-codex-setup` — “Setup Felix Codex”.
- OpenCode: `felix-agent-opencode-setup` — “Setup Felix OpenCode”.
- Detected: `manage.py setup-detected` / `revert-detected` resolve the
  current harness and delegate to the Codex/OpenCode commands above; in
  Claude Code they report this same limitation.

If a future Felix release exposes an Anthropic Messages-compatible route,
replace this skill with a real `setup-claude` that verifies that route
before writing Claude settings, mirroring the Codex/OpenCode lifecycles.
