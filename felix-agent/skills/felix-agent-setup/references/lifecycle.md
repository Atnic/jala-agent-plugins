# Local lifecycle

The plugin manages one local Felix deployment at `~/felix-agent` on macOS/Linux or `%USERPROFILE%\felix-agent` on Windows. Use `<plugin-root>/scripts/manage.py local ...` for lifecycle operations. Treat logs, configuration, `.env`, and Setup Console links as sensitive; inspect only necessary diagnostics and redact credentials, prompts, personal data, and tokens before sharing. Stopping or restarting a running service interrupts work; explain this when relevant.

## Status

Run `python3 <plugin-root>/scripts/manage.py local status`. It reports the standard path, ownership state, selected version, digest, effective image, explicit `FELIX_IMAGE` override source and whether it is pinned, workspace presence (not contents), running services, loopback port, and health without revealing `.env` values. Modified Compose files are reported as drift with a diff. If another local Felix Compose project is running, report the conflict; the plugin does not manage a second local deployment.

## Backup

Run `python3 <plugin-root>/scripts/manage.py local backup` before an upgrade or migration when you want an explicit backup. The plugin archives `.env` and deployment metadata in `~/.felix-agent-backups` outside the live installation, verifies archive integrity with SHA-256 sums, and atomically replaces the latest backup for that installation. The backup contains secrets. On Unix the directory is restricted to the user; on Windows confirm inherited ACLs protect the directory. If backup fails, preserve the previous backup, restore the original running state when appropriate, and do not upgrade or migrate. Workspace data is not backed up; recommend backing up the complete `workspace/` directory separately. Do not print backup contents.

## Upgrade, adoption, and rollback

Use `python3 <plugin-root>/scripts/manage.py local upgrade [--version VERSION | --digest DIGEST]`.

- By default the plugin resolves the newest stable Felix release and pins its verified multi-architecture digest. An explicit version or digest selects that target.
- An unmodified starter deployment at the standard path is adopted in place: `.env`, `workspace/`, ports, and recognized overrides are preserved while the Compose file and metadata become plugin-owned. If files differ from the template, report the diff and obtain explicit user approval before adding `--accept-drift`; declining leaves the installation unchanged.
- An existing `FELIX_IMAGE` override is reported and respected. A default upgrade refuses while an override is present; select an explicit `--version` or `--digest` to replace a `.env` override, or ask the user to unset an environment override first. Never silently clear an override.
- Upgrades run transactionally: record the previous files and running state, create a verified backup, stop the single deployment, apply the pinned template and metadata, pull, start, and verify both `/healthz` and the running image digest. On failure, restore the previous files, restart previously running services when safe, and report the backup; do not delete the backup.
- `python3 <plugin-root>/scripts/manage.py local rollback` restores the latest verified backup's `.env`, metadata, and previous image through the same health and digest checks. Rollback restores deployment configuration and image selection only; workspace contents are not restored. If rollback fails, the deployment before rollback is restored and reported.

## Migration

Use `python3 <plugin-root>/scripts/manage.py local migrate --from /absolute/existing-installation`. Identify the source, standard destination, interruption, and backup path, and show a concrete plan; obtain user approval before running it. The source must be the one existing deployment and the standard destination must not be overwritten. The plugin refuses if another local Felix deployment is already running, stops the source, creates a verified source backup, copies `.env` and the complete workspace (and other non-Compose files) with permissions preserved, writes the plugin Compose template and pinned metadata at the standard path, pulls, starts, and verifies health and the expected image. The original directory is preserved intact and stopped; do not remove it without explicit user authorization. If verification fails, stop/remove the destination attempt, restart the source when it was previously running, and leave the original and backup intact. Explain that Docker Compose project identities and generated container names may change. Custom mounts, absolute paths, or platforms without reliable permission preservation require manual handling.
