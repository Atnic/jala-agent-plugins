# Tableu Site Plugin

Version 0.1.0. Tableau Cloud skills and a Python CLI for Codex, Claude Code and
OpenCode. The package identifier is **`tableu-site-plugin`**.

Login in your browser once, capture a verified session request, then use scripts
independently of browser controls. This follows Crisp JALA's login pattern:
private capture → read verification → native OS secret store → script requests.
It does not create a permanent API token. Session expiry requires browser login
and capture again; no background refresh is included.

Agents operating the site start with the [main skill](skills/tableu-site/SKILL.md).
Agents changing this package start with the
[architecture map](#architecture-and-extension-points) and [maintenance instructions](AGENTS.md).

## Architecture and extension points

The package has two agent entry points: `tableu-site` selects an operational
workflow; `tableu-site-setup` handles login/recovery. Workflow references carry
the instructions needed for that branch. Agents use one CLI,
`skills/tableu-site/scripts/tableu_api.py`; routine work does not require reading
implementation files or the historical research inventory.

| Module under `skills/tableu-site/scripts/` | Owns | Corresponding tests |
| --- | --- | --- |
| `tableu_api.py` | CLI arguments, input files, dispatch, output and exit codes | CLI cases alongside each responsible module |
| `tableu_auth.py` | Runtime setup, capture parsing, locked multi-site native storage, migration and target validation | `tests/test_auth.py` |
| `tableu_client.py` | Site-scoped HTTP, error interpretation, redaction, read enforcement and offline contract discovery | `tests/test_client.py` |
| `tableu_content.py` | Content listing, bounded VDS reads, published flow inspection/download and content ID/file helpers | `tests/test_content.py` |
| `tableu_runs.py` | Output selection, plan, one submission and run tracking | `tests/test_runs.py` |
| `tableu_sql.py` | Native draft identity, clone/preview, versioned SQL save and publication | `tests/test_sql.py` |

Operational modules receive the HTTP client; they build requests and interpret
state behind their own interface. The CLI owns input/output, while the client
owns transport. SQL publication reuses the content download/inspection functions
for read-back. The implementation has no dynamic command loader, plugin class
hierarchy or per-endpoint wrapper layer to navigate.

The contract registry is the single execution source for generic reads. Its
`contracts` view uses the same records as route enforcement. Each record carries
the method/path, observed statuses and request variants; the source inventory
preserves historical evidence. A disabled-feature observation remains distinct
from success. Treat examples as templates, with real IDs and pagination supplied
from current results.

Unverified and incomplete endpoint candidates stay in the
[full research inventory](../docs/research/tableau-cloud-endpoint-inventory.md).
The [dated check log](../docs/research/tableau-endpoint-checks.md) retains earlier
attempts and defines future rechecks. Packaged contracts expose their historical
`last_check`; inventory maintenance has its own timestamp. Neither local lookup
nor a documentation update claims a fresh live verification.

To extend the package, first verify the endpoint's semantics and record its
evidence. Put a read contract in the registry; put new stateful behavior in its
responsible operational module and expose a dedicated CLI command. Add behavior
tests in the corresponding test file, update the relevant workflow reference,
then run [validation](tests/README.md) and the repository packaging checks. Keep
new workflow references behind a specific trigger in the main skill. This keeps
routine agent context small as capabilities grow.

## Branding

The plugin uses the Tableau mark visible in the existing Tableau Cloud Chrome
session. Original artwork: [Tableau Cloud SVG](https://prod-apsoutheast-a.online.tableau.com/img/Tableau_Logo_Mark.svg),
retrieved on 2026-12-16 without authentication. The unchanged source is retained
in `assets/tableau-logo-mark.svg`; `assets/tableau-icon.png` renders it on a
transparent 512 × 512 canvas with padding and preserved proportions.
Light and dark background previews were inspected at 24, 48 and 128 pixels;
installed host rendering has not been verified. Tableau artwork remains the
property of its respective owner; this plugin is maintained by JALA.

## Changes and execution

The user's request determines authorization. The CLI's `--execute` flag is an
action control, not a requirement to ask twice. Read-only requests do not authorize
SQL saves, publication or workflow execution. This package never runs outputs as
part of setup, inspection, SQL preview or SQL publication.

SQL preview can execute upstream queries using existing connection permissions.
The helper screens for a single SELECT, but database functions can have effects;
the screen is not a database sandbox. Preview uses an in-memory document clone.
Resolving an editor draft can create authoring context even without publishing.
SQL saves change only the selected node's query, preserve the complete document,
use current versions and stop on conflict. Publication additionally requires an
exact full native published baseline before any write; dirty drafts, graph-only
exports and encoding mismatches stop for review. Failed publication/read-back can leave
a saved draft; inspect state rather than blindly retrying or restoring it.

Flow runs support full, non-parameterized runs of explicitly selected output
steps. Existing pending/running jobs block submission. Acceptance is not success;
the CLI reports observed status and output errors. Concurrent runs can make
correlation ambiguous. Timeout does not cancel a server operation. No request is
automatically retried. Fix invalid saved source credentials separately before
expecting a flow to succeed.

## Included capabilities

| Operation | Command | Behavior |
| --- | --- | --- |
| Download Prep flow | `flow-download` | Private local `.tfl`/`.tflx` file; existing files require explicit overwrite. |
| Execute workflow | `flow-run` | Plan selected outputs by default; explicit full run, one submission, observed completion reported separately. |
| Flow details, steps and SQL | `flow`, `flow-outputs`, `flow-inspect` | Read published metadata/document; identify SQL nodes by UUID. |
| Lineage, tables and columns | `metadata-query` | Query-only Metadata GraphQL; permissions and Catalog licensing apply. |
| Other verified site reads | `contracts`, `read`, `rpc` | Discover request shapes for 163 allowlisted method/path pairs locally, then execute a verified read. Includes observed empty/disabled/error contracts. |
| Project folders and workflows | `projects`, `flows` | Paginated reads; project folders are distinct from database Catalog metadata. |
| Published datasource data | `data-metadata`, `data-query` | VDS fields, filters and bounded results; five rows by default. |
| Save SQL | `sql-save` | Plan by default; explicit execution requires a private original-SQL backup and the current draft version. Publication is a separate flag. |
| Saved sites | `sites list`, `--site <content-url> sites remove` | List public metadata or remove one site's local session; remote commands explicitly select an actual site. |
| SQL preview | `sql-preview` | Clone the document, execute to the selected node, return errors/schema/sample; no draft save, publish or output run. |

The [read registry](skills/tableu-site/references/verified-reads.json) distinguishes
observed success from errors and disabled features, and supplies sanitized
request examples. Discover just the relevant contract with
`<PY> <API> contracts --match <name-or-path>`; no login is required. The detailed
[research inventory](../docs/research/tableau-cloud-endpoint-inventory.md)
records provenance and remaining uncertainty. Source discovery does not establish
that every browser feature is an available or stable API.

## Requirements and setup

Requires Python 3.9+, pip/venv, shell execution and an available native secret
store: macOS Keychain, Windows Credential Manager or Linux Secret Service.
Dependencies install into a persistent per-user runtime outside the plugin cache.
There is no plaintext credential fallback. The plugin supplies neither a browser
tool nor an MCP server.

Ask: **“Use tableu-site-setup to connect my Tableau site using Chrome Support
Jala.”** Setup honors your selected browser/profile and account permissions.
Complete login/MFA yourself. The default site is
[the researched JALA Cloud site](https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/home).
Save multiple Cloud sites using their actual content URLs, for example
`dwiwahyu-dc8998a770`. Every session/remote command requires
`--site <content-url>` before the command; site selection is explicit each time.
`<SITE>` in examples means this actual value. For instance:

```bash
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py sites list
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site dwiwahyu-dc8998a770 flows
```

Each saved site retains its own origin, identifiers and session/XSRF pair in the
native secret store. Adding/refreshing/removing one preserves others, and a
missing or expired target never falls back to another site. The original
single-site credential remains readable under its actual content URL and is
migrated on the next successful save. Local updates are locked and read-back
verified. A content URL already saved on another pod must be explicitly removed
before replacing it; duplicate content URLs across pods are unsupported.

The setup skill captures only a `getSessionInfo` request. Transfer headers through
private subprocess stdin when the browser runtime supports it. Native Computer
and Chrome DevTools can instead hand off **Copy as cURL** through the clipboard;
the helper reads and clears it before verification and never executes that shell
text. Clipboard managers can retain history. Never paste captures into chat,
command arguments, repository files or logs. See the
[setup skill](skills/tableu-site-setup/SKILL.md) and
[connection reference](skills/tableu-site/references/connection.md).

Bootstrap from the installed `tableu-site` skill directory:

```bash
python3 <SKILL_DIR>/scripts/tableu_api.py install-runtime
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> status --verify
```

Use the returned runtime Python path for subsequent commands. After setup:

```bash
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> projects --limit 100
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> flows --limit 100
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> flow-inspect --flow-id <numeric-id>
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> data-metadata --datasource-luid <uuid>
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> data-query --datasource-luid <uuid> --query fields.json --limit 5
```

For example, `fields.json` can contain
`{"fields":[{"fieldCaption":"<an actual field from data-metadata>"}]}`.
VDS queries use Tableau's field model, not arbitrary SQL. Other command contracts:
[reads](skills/tableu-site/references/reads.md),
[SQL](skills/tableu-site/references/sql.md),
[workflow execution](skills/tableu-site/references/flows.md).

## Try this local unpublished package

These working-tree changes are available from a local marketplace, not the
published GitHub branch. From a stable checkout:

```bash
codex plugin marketplace add /absolute/path/to/jala-agent-plugins
codex plugin add tableu-site-plugin@jala-agent-plugins
```

For Claude Code:

```bash
claude plugin marketplace add /absolute/path/to/jala-agent-plugins
claude plugin install tableu-site-plugin@jala-agent-plugins
```

If the marketplace name already points elsewhere, follow the root
[local checkout instructions](../README.md#from-a-local-checkout) before switching
its source. Restart Codex or start a new session after installation; Claude Code
can reload plugins or start a new session. Installation does not configure login.

For OpenCode, merge the generated `tableu-site-plugin/opencode.json` snippet into
your configuration, resolving its relative skill path against this checkout.
See [OpenCode installation](../README.md#install-in-opencode). No npm package or
TypeScript host plugin is needed. All hosts require shell execution plus a
separately available browser capability for setup.

## Verification and limits

The implementation has offline tests for session verification/storage failures,
transport scoping, XSRF handling, read restrictions, bounded data, execution
submission, preview isolation and versioned SQL publication. Run:

```bash
python3 -m venv tableu-site-plugin/.venv
tableu-site-plugin/.venv/bin/python -m pip install -r tableu-site-plugin/skills/tableu-site/scripts/requirements.txt
tableu-site-plugin/.venv/bin/python -m unittest discover -s tableu-site-plugin/tests -v
```

The prior endpoint research verified browser-session reads, preview errors, a
harmless save/publish/restore and one accepted workflow execution. That workflow
failed because of invalid saved source credentials. Those proofs establish
endpoint behavior independently of package tests.

On December 16, 2026, the packaged CLI passed a separate read-only live smoke:
`status --verify`, `projects --limit 1` and `flows --limit 1` succeeded with the
existing Chrome Support Jala session. Both lists reported 16 total items. Only
the native storage interface was replaced with process memory; actual session
verification, CLI dispatch and HTTPS requests ran. No credentials were persisted,
SQL changed or outputs run. See [the repeatable procedure](tests/README.md).
At 06:19 UTC on the same day, the current multi-site CLI passed a second live
check using the existing Chrome Support Jala tab and **real macOS Keychain**.
The captured session was saved under `dwiwahyu-dc8998a770`; separate persistent-
runtime processes successfully listed saved sites, verified that site and read
one project and one flow (16 total each). No storage interface was mocked.
See [the timestamped evidence](tests/evidence/chrome-keychain-2026-12-16T061904Z.json).

Installed-host discovery, native storage on Windows/Linux, async preview polling
and simultaneous sessions for two real sites still need live checks. Chrome
remained open; no SQL or workflow outputs were changed.

Private Tableau endpoints can change. Self-hosted Server,
session refresh, connection changes, parameterized/incremental flow runs and
CSV/Excel/PDF/image exports are outside version 0.1.0. Fully quitting Chrome and
session lifetime beyond the documented idle timeout were not established.
Optional brand artwork is omitted because verified artwork was not provided.
Local Claude manifest validation passes; its optional public-directory profile
also flags missing license metadata. This repository has no declared license,
so one has not been invented for this package. Public-directory submission is
outside this implementation.
