# Felix Agent local deployment without a starter dependency

## Problem Statement

A Felix Owner using `felix-agent-setup` to run Felix locally currently has to clone and maintain the separate official Felix starter repository. The plugin treats that repository's README and `docker-compose.yml` as the source of truth, so installation, upgrade, and troubleshooting depend on files and release defaults owned by another repository.

That split causes avoidable failures:

- A Felix release can be published while the starter's public default still names the previous image. On 2026-12-19 Felix 0.9.0 was published while starter `origin/main` still defaulted to 0.8.0 until a separate starter bump was pushed.
- Fresh local deployments require Git and a starter checkout even though they only need a Compose file, `.env`, and `workspace/`.
- The plugin cannot select or verify a Felix release directly, and its upgrade behavior varies with the installed starter copy.
- Deployment behavior is tested in the starter repository rather than with the plugin that drives it.

Switching directly to a mutable `latest` image would make upgrades less predictable and would not fix ownership of the deployment contract.

## Solution

The `felix-agent` plugin owns its local Felix deployment template and lifecycle. A Felix Owner can create, inspect, upgrade, back up, recover, and migrate the single local deployment through the plugin without cloning or reading the official starter repository. Local deployment is singular: the plugin manages one local Felix installation at one standard path and does not create local profiles or side-by-side local deployments.

By default the plugin selects the newest stable Felix release, verifies its verified multi-architecture image digest against the published release evidence and registry, and pins that immutable image in the installation. The Owner can select an explicit release version or digest, and existing `FELIX_IMAGE` overrides remain respected. For plugin users there is one local deployment path, the plugin-owned template and lifecycle; the official starter remains an independent upstream project rather than a second deployment mode inside the plugin. Multiple named `Felix connection` entries remain supported for remote and API connections, independently of the one local deployment.

## User Stories

1. As a Felix Owner setting up Felix locally, I want one plugin workflow to create the deployment without cloning another repository, so that setup is simpler and has fewer prerequisites.
2. As a Felix Owner, I want the plugin to manage one local Felix deployment at one standard path, so that there is never ambiguity about which local installation is being operated on.
3. As a Felix Owner installing fresh, I want the plugin to select the newest stable Felix release and pin its immutable digest, so that I get current software reproducibly instead of a stale or mutable image.
4. As a Felix Owner, I want to choose an explicit Felix version or digest, so that I can install or return to a known release.
5. As a Felix Owner upgrading, I want the plugin to verify the target release, back up the previous deployment configuration, and report the before and after versions and health, so that upgrades are controlled and recoverable.
6. As a Felix Owner whose upgrade fails, I want the plugin to restore the previous deployment configuration and image, so that a broken release does not leave the installation harder to recover.
7. As a Felix Owner with an existing starter installation, I want the plugin to detect and adopt or upgrade it without losing `.env`, workspace data, ports, or custom mounts, so that I do not have to rebuild my installation.
8. As a Felix Owner with custom deployment settings, I want the plugin to preserve my overrides and warn me before changing locally modified files, so that it never silently discards my configuration.
9. As a Felix Owner, I want status and failure output to redact secrets and Setup Console links, so that deployment diagnostics are safe to inspect and share.
10. As a maintainer, I want the plugin's Compose contract, release selection, and lifecycle behavior covered by tests in this repository, so that deployment changes are verifiable without coordinating a second repository's release.

## Delivery Decisions

- **Single owner for plugin deployments.** `felix-agent` owns the local Compose template and lifecycle logic. Local setup and upgrades must not require cloning, fetching, or reading the official starter repository. For plugin users, local deployment has one supported path: the plugin-owned template and lifecycle. The official starter remains an independent upstream project, not a second local deployment mode inside the plugin, and is not retired or modified by this work.

- **One local deployment only.** The plugin manages at most one local Felix deployment at the standard path. It has no local deployment names, profiles, side-by-side installations, or blue-green local upgrade mode. Every local lifecycle command operates on that single deployment. If an existing Felix deployment is found elsewhere, or another local Felix Compose project conflicts with the standard path, the plugin reports it and refuses to create or manage an additional local deployment; it offers only an explicit migration that stops the old deployment and ends with the one standard-path deployment. Multiple named `Felix connection` profiles remain unchanged and do not create additional local deployments.

- **Same installation location and layout.** New installations continue to use `~/felix-agent` on macOS/Linux and `%USERPROFILE%\felix-agent` on Windows, with `docker-compose.yml`, `.env`, and `workspace/`. The plugin also keeps a non-secret deployment metadata file in the installation directory recording its schema version, template version, selected Felix version, pinned digest, and recognized overrides. Secrets stay out of that file.

- **Preserve the hardening contract.** The plugin-owned Compose template keeps the starter contract: shared image across `setup`, `setup-ui`, and `felix`; read-only root filesystem; all capabilities dropped; `no-new-privileges`; `/tmp` tmpfs with `noexec,nosuid`; no fixed `container_name`; workspace mounted at `/home/agent`; `.env` supplied as a secret; loopback-only dynamically assigned ports by default; the Setup Console healthcheck; an isolated bridge network; and `host.docker.internal` for the optional browser capability. UID/GID handling remains aligned with the host on macOS/Linux/WSL and optional on Windows Docker Desktop.

- **Release selection and pinning.** The default target is the newest stable published Felix release. Release resolution reads published GitHub release evidence, including its multi-architecture candidate manifest digest, when the upstream release is accessible, and falls back to public Docker Hub stable-version tag metadata when the private upstream repository is unavailable without credentials. In both cases it verifies that the registry's version tag resolves to the selected digest and both supported architecture digests. The plugin renders an immutable image reference containing that digest in the deployment and never defaults to the mutable `latest` tag. Resolution fails closed before changing an installation when the release, digest, or registry evidence is missing or inconsistent.

- **Explicit selection and overrides.** The plugin accepts an explicit Felix version or digest for setup and upgrade, validating it with the same rules. An explicit `FELIX_IMAGE` in the environment or `.env` remains supported and is reported with whether it is pinned. The plugin never silently rewrites an Owner-supplied override; an upgrade reports the override and requires the Owner to select a new value or clear it.

- **Plugin-owned lifecycle operations.** Local deployment operations are implemented in the plugin's Python CLI and wrapped by `felix-agent-setup`, rather than delegating step-by-step shell procedures to the starter README. The lifecycle covers create/setup, start, status, backup, upgrade, rollback, and single-deployment migration; commands do not take a local deployment selector because only one local deployment exists. Setup still runs Felix's own Setup Console or terminal Setup with user-entered secrets; the plugin prepares and starts the services, discovers the loopback port, verifies `/healthz`, and leaves secret entry to the Owner.

- **Transactional upgrades and rollback.** Upgrades replace the one local deployment in place; they never leave a second local version running. Before changing an installation, the plugin records the current image reference, Compose template, metadata, and running state; stops services safely; and writes a verified backup of `.env` plus deployment metadata. It then applies the target configuration, pulls, starts with `docker compose up -d --wait`, and verifies health and the running image digest. On failure it restores the previous configuration and image reference and reports the result. Rollback restores deployment configuration and image selection only; workspace contents are not restored, and the Owner is warned to back up `workspace/` separately.

- **Existing starter installations.** The plugin detects the single existing installation from the standard path and Compose metadata, including starter-created deployments. A standard, unmodified starter layout at that path can be adopted in place while preserving `.env`, `workspace/`, selected ports, and recognized overrides; the unused `.git` directory is left untouched. If Compose files, mounts, or other owned files differ from the expected contract, the plugin shows the differences and requires explicit approval before writing anything. Declining leaves the installation unchanged. An existing installation outside the standard path is handled only by explicit migration to the one standard-path deployment, with a plan, backup, and the same preservation rules.

- **Backups and secret handling.** Backups keep the existing privacy discipline: archives contain `.env` and deployment metadata, are stored outside the installation in `~/.felix-agent-backups`, are restricted to the user (with Windows ACL guidance), are integrity-verified, and retain the latest backup per installation. The plugin never prints `.env` contents, Setup Console authenticated links, or credentials; status output reports paths, versions, digests, ports, and health without secret material.

- **Compatibility with existing plugin boundaries.** `Felix connection` management, `API Contact` authentication, client provider setup, and `Custom Felix skill` management are unchanged. Local installation management stays in the existing setup skill's responsibility as recorded by ADR-0005; it does not gain Owner administration or Agents API powers.

- **Verification in this repository.** Unit tests cover release selection and digest verification with fixtures, Compose rendering and pinning, the hardening contract, drift detection, backup/rollback transactions with fake Docker commands, migration preservation, and secret redaction. A Compose contract check validates the generated configuration with Docker Compose when available, while structural unit tests remain runnable without Docker or network access. Documentation and skill instructions are updated to stop naming starter as the required source of truth.

## Success Criteria

1. On a clean machine with Python 3, Docker, and Docker Compose v2, `felix-agent-setup` creates a working local deployment without cloning the starter repository or requiring Git for local deployment management.
2. The plugin creates and operates on exactly one local Felix deployment at the standard path; a second local deployment attempt or conflicting local project is refused clearly, and no side-by-side local installation is created.
3. A fresh installation resolves the newest stable Felix release, writes an immutable versioned digest, and never defaults to `:latest`.
4. Selecting an explicit version or digest succeeds when valid; an unavailable release, missing manifest, or mismatched registry digest fails before mutating the installation.
5. The generated Compose contract passes checks for all three services, loopback ports, workspace mount, `.env` secret, UID/GID behavior, read-only root filesystem, capability dropping, no-new-privileges, tmpfs, healthcheck, and isolated networking.
6. An unmodified starter installation at the standard path can be adopted or upgraded in place with `.env`, `workspace/`, ports, and overrides preserved; modified files are reported and never overwritten without approval.
7. An upgrade replaces the single local deployment in place, creates a verified backup, reports before and after versions/digests and health, and restores the previous deployment configuration when a failure is induced.
8. No test, command output, or error message exposes `.env` contents, API keys, credentials, or the authenticated Setup Console link.
9. Publishing a new Felix release with its manifest and digest requires no starter repository bump before the plugin can resolve and install it.
10. The plugin's local deployment tests pass in this repository, and a Docker-backed Compose contract check passes when Docker Compose is available.

## Out of Scope

- Changing Felix's image build, release evidence, publication workflow, server behavior, or Setup interfaces.
- Updating, retiring, or automatically synchronizing the official starter repository.
- Multiple local deployments, local deployment profiles, side-by-side or blue-green local versions, or fleet management across several local Felix installations. Multiple named `Felix connection` profiles for remote or API access remain supported.
- Automatic or background Felix upgrades; every upgrade is explicitly requested.
- Backing up or restoring `workspace/` contents; the plugin only backs up `.env` and deployment metadata and warns before upgrades.
- Managing Owner administration, API Contact creation or permission grants, or Owner Console authentication through the plugin.
- Arbitrary custom Compose topologies, orchestration platforms other than Docker Compose, or Felix desktop packaging.
- Changing the existing multi-connection `Felix connection` behavior or Codex, OpenCode, Claude Code, and Claude Desktop provider setup.

## Further Notes

- Observed on 2026-12-19: Felix 0.9.0 was released and published with `candidate-manifest.json` in its release assets, while starter `origin/main` still defaulted to 0.8.0 until a separate starter commit was pushed. This demonstrated the release-lag problem this spec removes. The upstream Felix repository was private without credentials at implementation time, so public Docker Hub stable-version metadata supplies the same digest and platform evidence when GitHub release metadata is not anonymously accessible.
- The starter's existing `tests/compose-contract.sh` is the reference for the hardening invariants the plugin's Compose template must preserve.
- ADR-0005 keeps local installation lifecycle in its existing workflow rather than the Agents API. This spec changes how that workflow obtains and manages deployment files and limits it to one local deployment; it does not widen the Agents API scope or supersede ADR-0005 or ADR-0006. Multiple named `Felix connection` profiles remain as defined by the plugin's connection model.
- Open questions:
  - Native end-to-end verification of the new local commands on macOS, Linux, and Windows remains separate evidence; unit tests can simulate platform behavior but do not prove all native Docker Desktop and filesystem behaviors.
  - Rollback guarantees for workspace schema changes depend on Felix release compatibility and are not solved by restoring deployment configuration alone.
  - No performance or install-duration target was agreed; success is measured by the observable outcomes and contract checks above.
