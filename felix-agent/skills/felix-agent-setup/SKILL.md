---
name: felix-agent-setup
description: Set up, manage, troubleshoot, upgrade, or migrate a local Felix Agent installation; configure its connections or inspect and create Felix custom skills.
---

# Felix Agent local management

Use this skill for local Felix Agent on macOS, Linux, or Windows, in Codex or Claude Code. It requires Python 3, Docker Desktop or Engine with Docker Compose v2, network access to the public container registry, and browser access for the preferred setup. Git is not required for local deployment. This skill does not install these capabilities. For Codex, remind the user that Full Access is recommended if it is not enabled or cannot be established; continue if existing permissions suffice. Claude Code has different permissions: explain the required filesystem, Docker and network access without equating its bypass mode with Codex Full Access. Never change host permission settings yourself.

The plugin manages at most one local Felix deployment at the standard location: `~/felix-agent` on macOS/Linux and `%USERPROFILE%\felix-agent` on Windows. There are no local deployment names, profiles, or side-by-side local deployments. Multiple named `Felix connection` profiles remain available for communicating with Felix installations through the APIs.

Use the plugin CLI at `<plugin-root>/scripts/manage.py` for local lifecycle operations:

```sh
python3 <plugin-root>/scripts/manage.py local status
python3 <plugin-root>/scripts/manage.py local setup [--version VERSION | --digest DIGEST] [--accept-drift]
python3 <plugin-root>/scripts/manage.py local start
python3 <plugin-root>/scripts/manage.py local upgrade [--version VERSION | --digest DIGEST] [--accept-drift]
python3 <plugin-root>/scripts/manage.py local backup
python3 <plugin-root>/scripts/manage.py local rollback
python3 <plugin-root>/scripts/manage.py local migrate --from /absolute/existing-installation
```

Find the existing installation before creating another. Inspect `local status` and check Docker metadata for running Felix Compose projects without printing environment variables. If another local Felix deployment is running, report the conflict and do not create a second one. An existing deployment elsewhere is handled only by an explicit `local migrate` plan. Never overwrite an existing path or silently move an installation.

`local setup` owns the Compose template and selects the newest stable Felix release by default, pinning its verified multi-architecture digest; never substitute a mutable `latest` tag. An explicit `FELIX_IMAGE` in the environment or `.env` remains respected and reported. If files differ from the plugin template, show the differences and obtain explicit approval before using `--accept-drift`.

For first-time setup, follow [setup](references/setup.md). For status, troubleshooting, upgrades, backups, rollback, adoption, and migration, follow [lifecycle](references/lifecycle.md). For connections, the API channel and Felix skills, follow [capabilities](references/capabilities.md). Read the relevant upstream documentation for the installed release before applying a procedure; do not assume the latest source matches the installed image. The official Felix starter repository is an independent manual deployment option and is not the source of truth for plugin-managed deployments.

Making a harness itself use Felix is provider setup, not local installation: “Setup Felix Codex” / bare “Setup Felix” in Codex uses `felix-agent-codex-setup`, and “Setup Felix OpenCode” / bare “Setup Felix” in OpenCode uses `felix-agent-opencode-setup` (each with its “Revert Setup Felix …” counterpart). Claude Code and Claude Desktop use Felix through the Messages API: see `felix-agent-claude-setup`.

Keep `.env`, workspace contents, authentication tokens, Setup Console links, and raw logs out of chat and tool output. Have the user enter secrets directly into Felix's own local interface. Do not weaken Felix authorization, silently change its network exposure, or claim an action succeeded without checking its result.
