# JALA Agent Plugins

A collection of portable Agent Plugins for JALA workflows.

- [9Router JALA](9router-jala/README.md)
- [App Store Connect](app-store-connect/README.md)
- [JALA App](jala-app/README.md)
- [Crisp JALA](crisp-jala/README.md)
- [Felix Agent](felix-agent/README.md)
- [Figma UI](figma-ui/README.md)
- [Gog](gog/README.md)
- [Google Play Console](google-play-console/README.md)
- [Matt Pocock Skills: Engineering](mattpocock-skills-engineering/README.md)
- [Matt Pocock Skills: Productivity](mattpocock-skills-productivity/README.md)
- [Mattermost JALA](mattermost-jala/README.md)
- [Metabase JALA](metabase-jala/README.md)
- [Microsoft Office](microsoft-office-addin/README.md)
- [Odoo JALA Web](odoo-jala-web/README.md)
- [Odoo JALA XML-RPC](odoo-jala-xmlrpc/README.md)
- [Scheduler](scheduler/README.md)
- [Tableu Site Plugin](tableu-site-plugin/README.md)

## Plugins

### `tableu-site-plugin`

Use a Tableau Cloud browser login, verified once and saved in the native OS
secret store, then operate through scripts. Includes project/flow discovery,
verified site reads, bounded datasource queries, Prep SQL previews and explicit
SQL saves/publication or full workflow runs. Requires Python 3.9+, shell
execution and browser network inspection for setup. See the
[local package and setup guide](tableu-site-plugin/README.md).
Multiple saved sites are selected explicitly with `--site <actual-content-url>`,
for example `--site dwiwahyu-dc8998a770`.

### `9router-jala`

Use the hosted JALA 9Router gateway for chat, image generation, speech,
embeddings, web search, and URL extraction. This skills package bundles the
upstream entry point, a harness provider setup skill, and seven capability
skills with minimal JALA setup adaptations for Codex, OpenCode, and Claude
Code. It requires Python 3.9+, `keyring`, and a per-user API key entered
through a local HTML setup form, saved in macOS Keychain, Windows Credential
Manager, or Linux Secret Service. The optional `9router-setup` skill writes
provider settings for the prompted or detected harness (“Setup Codex” /
“Setup OpenCode” / “Setup Claude”, bare “Setup” = current harness, and
“Revert Setup …” counterparts): Codex `config.toml`, the OpenCode global
config, or Claude Code `settings.json`, storing the API key in plaintext in
that file; restart Codex/Claude Code to apply (OpenCode reloads automatically).

See [`9router-jala/README.md`](9router-jala/README.md) for setup, attribution,
and installation of the local unpublished package.

### `jala-app`

Work with authorized production JALA farms, cultivation data, stock and finance in Codex or Claude Code. See [setup](jala-app/README.md) for device sign-in and the REST client.

### `app-store-connect`

Use agent instructions and a Python REST CLI for App Store Connect. The agent looks up current endpoint details in Apple's documentation. The plugin supports team and individual API keys, stores credentials only in the OS secret store, and requires local browser approval for high-impact production changes.

Individual purchase and refund evidence uses a separate, read-only App Store Server API connection with verified signed payloads.

See [`app-store-connect/README.md`](app-store-connect/README.md) for both setup flows, key permissions, report downloads, and CLI usage.

### `crisp-jala`

REST API skills for JALA Crisp conversations, messages, people profiles, visitors,
workspace settings, campaign templates, and analytics. Bundles the base Crisp
skill and JALA credential overlay for Codex and Claude Code. Setup opens Crisp for user login, captures the session credential from an inbox
request, and saves it in the OS secret store. Requires Python 3.9+ and browser
network inspection. Credentials load automatically for subsequent requests.

See [`crisp-jala/README.md`](crisp-jala/README.md) for setup and local installation.

### `felix-agent`

Set up and manage Felix deployments and custom skills, communicate with named local/remote instances through the full Agents API, or select a saved connection as the Codex or OpenCode provider. Provider setup prompts: “Setup Felix Codex”, “Setup Felix OpenCode”, bare “Setup Felix” (detected harness), and “Revert Setup Felix …” counterparts; Claude Code is not a supported Felix provider target yet (Felix serves Responses, not Anthropic Messages). API and client setup use Python 3.9+, local browser forms, and the OS credential store; local deployment management also requires Git and Docker Compose v2. See [setup and API access](felix-agent/README.md).

### `figma-ui`

Local Figma authoring through [`figma-ui-mcp`](https://github.com/TranHoaiHung/figma-ui-mcp), with skills for:

- Auto Layout and HUG/FILL/FIXED sizing
- reusable components and variants
- variables, tokens, and design systems
- container-first screen generation
- iterative screenshot verification
- design-to-code extraction from local Figma files
- diagrams built from editable Figma nodes
- prototype interactions and scroll behavior when exposed by the connected bridge, with static-state fallbacks when they are unavailable

See [`figma-ui/README.md`](figma-ui/README.md) for requirements and installation.

### `gog`

Google Workspace work through the local [`gog`](https://github.com/openclaw/gogcli)
CLI. This skills-only plugin covers Google services and common cross-service
workflows. Accounts remain managed by `gog` locally; the plugin does not use
MCP or Codex's Connected accounts UI.

See [`gog/README.md`](gog/README.md) for setup and the skill inventory.

### `google-play-console`

Manage Play Console apps through one named, typed MCP action per published operation in Android Publisher v3 and Play Developer Reporting v1beta1/v1alpha1. The current catalog contains 195 actions. Use guided workflows for releases, listings, reviews, monetization, access, and analytics. The plugin supports Google user OAuth and optional service accounts, stores credentials only in the OS secret store, and marks edit commits and other high-impact writes for host approval.

See [`google-play-console/README.md`](google-play-console/README.md) for setup, permissions, Codex approval configuration, and catalog updates.

### `mattermost-jala`

Searches messages, reads channel and thread history, looks up users and channel
members, creates channels, adds members, and posts or replies in the JALA
Mattermost workspace. The plugin bundles the endpoint and uses Mattermost OAuth
for each user's sign-in; it does not include credentials or duplicate the
server's tool definitions.

See [`mattermost-jala/README.md`](mattermost-jala/README.md) for requirements,
authentication, and installation.

### `mattpocock-skills-engineering`

A Codex plugin packaging 20 engineering skills from Matt Pocock's collection,
including planning, implementation, testing, issue triage, and code review.

See [`mattpocock-skills-engineering/README.md`](mattpocock-skills-engineering/README.md)
for the skill inventory, setup requirements, upstream attribution, and installation.

### `mattpocock-skills-productivity`

A Codex plugin packaging the general workflow skills from Matt Pocock's
Productivity collection: planning interviews, handoffs, teaching,
questionnaires, plain-language explanations, and agent-facing writing.

See [`mattpocock-skills-productivity/README.md`](mattpocock-skills-productivity/README.md)
for the included skills, upstream attribution, and installation.

### `metabase-jala`

Connect to JALA’s shared Metabase instance through its built-in MCP server. OAuth calls run as the signed-in Metabase user and follow
that account’s permissions. The plugin exposes content and query tools,
including SQL where the account and database connection allow it; user, group,
and permission administration are outside its scope.

See [`metabase-jala/README.md`](metabase-jala/README.md) for installation,
OAuth sign-in, and Metabase prerequisites.

### `microsoft-office-addin`

Includes chat inside the Office pane with a project folder picker, saved conversations, streamed replies,
activity, and approvals through a local Codex CLI.

Connects Codex to open Excel, Word, and PowerPoint documents through a local
Office.js task pane. The package includes a local HTTPS bridge and stdio MCP
tools for listing connected panes and running a requested JavaScript body in a
selected document.

See [`microsoft-office-addin/README.md`](microsoft-office-addin/README.md) for local setup,
sideloading, supported hosts, and script execution limits.

### `odoo-jala-web`

Automate browser tasks on JALA’s Odoo 16 instance and learn reusable personal workflows from chat explanations and browser demonstrations.

See [`odoo-jala-web/README.md`](odoo-jala-web/README.md) for browser requirements, personal skill storage, and export behavior.

### `odoo-jala-xmlrpc`

Query JALA Odoo records and inspect fields through a read-only XML-RPC Python
client. Record changes and workflow actions are disabled. Discover visible installed addons
and schemas, with a source-backed guide to JALA's custom Finance workflows.
Requires Python 3.9+, an Odoo
login, and an API key or password entered through a local setup page; the JALA
database defaults to `jala_production`. Saved connections load automatically; native credential storage uses
`keyring`, with a private-file fallback when unavailable.

See [`odoo-jala-xmlrpc/README.md`](odoo-jala-xmlrpc/README.md) for authentication,
request examples, and installation.

### `scheduler`

Schedule, list, edit, or stop a prompt in an existing ChatGPT/Codex desktop or
Claude session. Desktop uses the available same-chat automation tool directly;
Claude uses guarded hooks and a latest-only catch-up runner. No provider setup
is required. Prerequisites and catch-up guarantees depend on the backend; see
[setup and verified coverage](scheduler/README.md).

## Install in Claude Code

This repository also has a Claude Code marketplace at
`.claude-plugin/marketplace.json`. Add the repository, then install the plugins you want:

```bash
claude plugin marketplace add Atnic/jala-agent-plugins
claude plugin install 9router-jala@jala-agent-plugins
claude plugin install app-store-connect@jala-agent-plugins
claude plugin install jala-app@jala-agent-plugins
claude plugin install crisp-jala@jala-agent-plugins
claude plugin install felix-agent@jala-agent-plugins
claude plugin install figma-ui@jala-agent-plugins
claude plugin install gog@jala-agent-plugins
claude plugin install google-play-console@jala-agent-plugins
claude plugin install mattermost-jala@jala-agent-plugins
claude plugin install metabase-jala@jala-agent-plugins
claude plugin install odoo-jala-web@jala-agent-plugins
claude plugin install odoo-jala-xmlrpc@jala-agent-plugins
claude plugin install scheduler@jala-agent-plugins
claude plugin install tableu-site-plugin@jala-agent-plugins
```

For a local checkout, use `claude plugin marketplace add /absolute/path/to/jala-agent-plugins`
instead. Start a new Claude Code session or run `/reload-plugins` to load the
installed components. Gog still needs the local `gog` CLI and its own account
authorization. Figma UI still needs Figma Desktop and the local bridge described
in its README. Mattermost JALA requires Mattermost OAuth sign-in; see its README
for server administrator prerequisites.
9Router JALA needs Python 3.9+, `keyring`, and a per-user API key; see its README for setup.
Odoo JALA XML-RPC needs Python 3.9+ and local Odoo connection setup; its helper installs native credential-store dependencies. See its README for setup and fallback storage details.

Every Claude manifest declares a version matching its portable (root)
manifest; the validator rejects drift in those copied fields (see
[Generated files: do not edit](#generated-files-do-not-edit) below).

## Install in Codex

This repository includes a Codex marketplace catalog at
`.agents/plugins/marketplace.json`. It is a repository marketplace, not a listing in
the public GitHub Marketplace.

### Prerequisites

Use a Codex CLI version that supports `codex plugin`. Check with:

```bash
codex plugin --help
```

### From GitHub

Register the marketplace and inspect the available plugins:

```bash
codex plugin marketplace add https://github.com/Atnic/jala-agent-plugins.git --ref main
codex plugin marketplace list
codex plugin list --marketplace jala-agent-plugins --available --json
```

Install the plugins you want; each command below installs one plugin:

```bash
codex plugin add 9router-jala@jala-agent-plugins
codex plugin add app-store-connect@jala-agent-plugins
codex plugin add jala-app@jala-agent-plugins
codex plugin add crisp-jala@jala-agent-plugins
codex plugin add tableu-site-plugin@jala-agent-plugins
codex plugin add felix-agent@jala-agent-plugins
codex plugin add figma-ui@jala-agent-plugins
codex plugin add gog@jala-agent-plugins
codex plugin add google-play-console@jala-agent-plugins
codex plugin add mattermost-jala@jala-agent-plugins
codex plugin add mattpocock-skills-engineering@jala-agent-plugins
codex plugin add mattpocock-skills-productivity@jala-agent-plugins
codex plugin add metabase-jala@jala-agent-plugins
codex plugin add microsoft-office-addin@jala-agent-plugins
codex plugin add odoo-jala-web@jala-agent-plugins
codex plugin add odoo-jala-xmlrpc@jala-agent-plugins
codex plugin add scheduler@jala-agent-plugins
```

The repository URL must point to the repository itself. Do not use a GitHub
`/tree/` URL. `--ref main` selects the Git branch to fetch. For a private
repository, make sure your Git credentials have read access.

GitHub installation uses the published `main` branch. To try a new plugin or
changes that have not been pushed there, use the local checkout instructions.

### From a local checkout

Register the absolute path to this repository, then install the desired plugin:

```bash
codex plugin marketplace add /absolute/path/to/jala-agent-plugins
codex plugin list --marketplace jala-agent-plugins --available --json
codex plugin add odoo-jala-web@jala-agent-plugins
```

Replace `odoo-jala-web` with any plugin identifier in the GitHub installation
list. If you already registered the GitHub marketplace with the same name,
remove that registration before adding the local source:

```bash
codex plugin marketplace remove jala-agent-plugins
codex plugin marketplace add /absolute/path/to/jala-agent-plugins
```

### Load and verify

After installation, restart the Codex desktop app or start a new task so its
installed components are loaded. Check the CLI's installed plugin list:

```bash
codex plugin list --marketplace jala-agent-plugins --json
```

Complete the selected plugin's requirements:

| Plugin | Requirements |
| --- | --- |
| `9router-jala` | Python 3.9+, `keyring`, and a per-user API key; native saved-key support on macOS/Windows/Linux; see [setup](9router-jala/README.md). |
| `jala-app` | Python 3.9+, an OS credential store, and the JALA-hosted sign-in service. See [setup](jala-app/README.md). |
| `app-store-connect` | Python 3.9+, `pip` and network access for the first runtime install, App Store Connect API access and a team or individual `.p8` key; individual transaction reads additionally require an In-App Purchase key with matching issuer and app identifiers, plus Keychain, Windows Credential Manager, or Linux Secret Service; see [setup](app-store-connect/README.md). |
| `crisp-jala` | Python 3.9+, native OS secret store, and browser network inspection for login-session capture; see [setup](crisp-jala/README.md). |
| `tableu-site-plugin` | Python 3.9+, native OS secret store, shell execution and browser network inspection for session capture; see [setup](tableu-site-plugin/README.md). |
| `felix-agent` | API: Python 3.9+, browser setup, and native OS credential store. Local deployment: also Docker Compose v2 and Git. See [setup](felix-agent/README.md). |
| `figma-ui` | Figma Desktop and the local bridge; see [setup](figma-ui/README.md). |
| `gog` | Local `gog` CLI and Google account authorization; see [setup](gog/README.md). |
| `google-play-console` | Python 3.9+, `pip` and network access for the first runtime install, a Google Cloud Desktop OAuth client JSON file or optional service-account JSON, Play Console API permissions, and Keychain, Windows Credential Manager, or Linux Secret Service; see [setup](google-play-console/README.md). |
| `mattermost-jala` | Mattermost OAuth sign-in and server prerequisites; see [setup](mattermost-jala/README.md). |
| `mattpocock-skills-engineering` | Set up the target repository and issue tracker; see the [skill inventory and setup](mattpocock-skills-engineering/README.md). |
| `mattpocock-skills-productivity` | See the [skill inventory and usage](mattpocock-skills-productivity/README.md). |
| `metabase-jala` | Network access, a Metabase MCP-enabled JALA instance, and per-user Metabase OAuth sign-in; see [setup](metabase-jala/README.md). |
| `microsoft-office-addin` | Local Codex session and Node.js 20.19.0+; ask Codex to set up the localhost certificate and Office add-in pane on macOS, Windows, or Office on the web on Linux. See [setup](microsoft-office-addin/README.md). |
| `odoo-jala-web` | An available browser capability and Odoo sign-in; see [setup](odoo-jala-web/README.md). The plugin does not install Browser itself. |
| `odoo-jala-xmlrpc` | Python 3.9+, shell execution, and a connection saved through its local setup page; native credential storage uses `keyring`, with private-file fallback. See [setup](odoo-jala-xmlrpc/README.md). No MCP server. |
| `scheduler` | Desktop: same-chat automation tool. Claude: native CLI/CronCreate, Python 3.11+ runtime and live hooks. See [backend requirements](scheduler/README.md). |

For Odoo JALA Web, start with “Learn this workflow” or invoke
`$odoo-jala-web-learn-workflow`. Generated personal skills are stored separately
from the plugin, using the active harness's personal skill directory when
available, with an export fallback otherwise.

### Update a plugin

MCP server identifiers now use underscores. Plugin installation identifiers
remain the same. The affected server identifiers are:

| Previous server key | Current server key |
| --- | --- |
| `figma-ui-mcp` | `figma_ui_mcp` |
| `google-play-console` | `google_play_console` |
| `mattermost-jala` | `mattermost_jala` |
| `metabase-jala` | `metabase_jala` |
| `microsoft-office-addin` | `microsoft_office_addin` |

After updating or reinstalling an affected plugin, restart the host and start
a fresh session to check tool availability. Update any server-specific config
to use the new key, including Google Play's
[per-tool approval entries](google-play-console/codex-high-impact-approvals.toml).
Mattermost and Metabase OAuth connections are managed by the host; sign in
again if prompted after the key change. App Store Connect and Google Play use
their existing plugin-managed native credential stores, whose identifiers
are unchanged. Tool availability after this rename still needs runtime
verification in the host.

For a GitHub marketplace, fetch its latest snapshot and reinstall the plugin:

```bash
codex plugin marketplace upgrade jala-agent-plugins
codex plugin add odoo-jala-web@jala-agent-plugins
```

For a local marketplace, reinstall after editing the checkout:

```bash
codex plugin add odoo-jala-web@jala-agent-plugins
```

Replace `odoo-jala-web` with the plugin you are updating, then restart the app
or start a new task to load the updated components.

### Workspace import

Workspace administrators can import the same marketplace from
`Workspace settings → Plugins → Add → Import marketplace`:

- Repository: `https://github.com/Atnic/jala-agent-plugins`
- Path: `.agents/plugins`
- Branch: `main`

The importing GitHub account must be able to read the repository. Workspace
marketplaces sync daily, and administrators can also trigger a manual sync.

## Install in OpenCode

The supported packages below are **OpenCode-compatible plugins** (see
`GLOSSARY.md`): Agent Plugins usable from OpenCode through their skills and MCP
servers, with no TypeScript package. `scheduler` is exposed the same way for its skill and additionally
ships the repository's one genuine **OpenCode plugin**, a TypeScript package
described below. "OpenCode-compatible" certifies the exposure mechanism —
skills discoverable, MCP servers connectable, CLIs invocable — not that every
skill body is free of Codex- or Claude-specific guidance.

There is no OpenCode marketplace or npm install command for these plugins.
Distribution is a git checkout plus generated configuration: clone the
repository somewhere stable, then merge a generated snippet into your OpenCode
configuration (`opencode.json` or `opencode.jsonc`, global or per-project).

| Plugin | OpenCode exposure | Generated config |
| --- | --- | --- |
| `9router-jala` | Skills only | `9router-jala/opencode.json` |
| `app-store-connect` | Skills only | `app-store-connect/opencode.json` |
| `crisp-jala` | Skills only | `crisp-jala/opencode.json` |
| `felix-agent` | Skills only | `felix-agent/opencode.json` |
| `figma-ui` | Skills + local MCP (`figma_ui_mcp`, via `npx`) | `figma-ui/opencode.json` |
| `gog` | Skills only | `gog/opencode.json` |
| `google-play-console` | Skills + local MCP (`google_play_console`, its own Python server) | `google-play-console/opencode.json` |
| `jala-app` | Skills only | `jala-app/opencode.json` |
| `mattermost-jala` | Remote MCP only (`mattermost_jala`) | `mattermost-jala/opencode.json` |
| `mattpocock-skills-engineering` | Skills only | `mattpocock-skills-engineering/opencode.json` |
| `mattpocock-skills-productivity` | Skills only | `mattpocock-skills-productivity/opencode.json` |
| `metabase-jala` | Remote MCP only (`metabase_jala`) | `metabase-jala/opencode.json` |
| `odoo-jala-web` | Skills only | `odoo-jala-web/opencode.json` |
| `odoo-jala-xmlrpc` | Skills only | `odoo-jala-xmlrpc/opencode.json` |
| `scheduler` | Skills + OpenCode plugin (TypeScript package over the Python core) | `scheduler/opencode.json` |
| `tableu-site-plugin` | Skills only | `tableu-site-plugin/opencode.json` |

### Install one plugin

1. Clone the repository once, at a stable path:

   ```bash
   git clone https://github.com/Atnic/jala-agent-plugins.git
   ```

2. Open `<plugin>/opencode.json` in your checkout — for example
   `gog/opencode.json`, which is just:

   ```json
   {
     "$schema": "https://opencode.ai/config.json",
     "skills": ["./skills"]
   }
   ```

3. Merge its entries into your own `opencode.json(c)` (for example
   `~/.config/opencode/opencode.jsonc`, or a project config). Keep a single
   `$schema` and add the `skills`, `mcp.servers`, and — for `scheduler` —
   `plugins` entries alongside your existing settings rather than replacing
   the whole file.

4. Adjust the path prefix once. Generated per-plugin files use plugin-relative
   paths (`./skills`, and for `google-play-console` the server script and
   `cwd`), and relative `skills` entries resolve from OpenCode's working
   directory, not from the config file. Those paths only work when OpenCode
   runs inside the plugin directory, so for a global or unrelated-project
   config point them at your checkout — absolute paths, or `~/…` for `skills`
   entries. For example, the `gog` snippet in a global config becomes:

   ```jsonc
   "skills": ["/absolute/path/to/jala-agent-plugins/gog/skills"]
   ```

   For a local MCP server, make the script argument and `cwd` absolute too:

   ```jsonc
   "google_play_console": {
     "type": "local",
     "command": ["python3", "/absolute/path/to/jala-agent-plugins/google-play-console/scripts/entrypoint.py"],
     "cwd": "/absolute/path/to/jala-agent-plugins/google-play-console",
     "timeout": { "startup": 300000 }
   }
   ```

   Likewise, `scheduler`'s generated `plugins` entry (`./opencode` in
   `scheduler/opencode.json`) becomes
   `/absolute/path/to/jala-agent-plugins/scheduler/opencode` in a global
   config — subject to the scheduler loading caveat below.

5. Verify the merged config is loaded, for example with
   `opencode debug config` and `opencode mcp list`. Then complete the selected
   plugin's own setup (credentials, sign-in, local tools such as the `gog` CLI
   or Figma Desktop) as described in that plugin's README linked at the top of
   this file.

### Use all plugins from a checkout

The root `opencode.json` in this repository is a convenience configuration for
working inside the checkout itself: it aggregates all fifteen supported
plugins with repo-root-relative paths (thirteen `skills` sources, the four MCP
servers above, and `scheduler`'s `plugins` entry `./scheduler/opencode`).
Start OpenCode with the repository root as the working directory and it is
discovered from there. Because its paths are repo-root-relative, do not copy
it into a global config without the same absolute-path adjustment as above.

### Remote MCP servers: OAuth sign-in

`mattermost-jala` and `metabase-jala` are remote MCP servers. Their generated
entries contain only `type` and `url` — no credentials or headers — and OAuth
is OpenCode's default for remote servers. Sign in from OpenCode with `/mcps`
and choose `mattermost_jala` or `metabase_jala` (or run
`opencode mcp auth <name>`). Each user signs in as themselves, and tool calls
run under that account's permissions; see each plugin's README for server
prerequisites.

### Google Play Console: first launch installs the runtime (pre-install optional)

`google_play_console` is a local MCP server launched through
`google-play-console/scripts/entrypoint.py`. On first launch, if its per-user
Python runtime (a venv created outside the checkout) is missing dependencies,
the entrypoint installs them from `scripts/requirements.txt` before starting
the server; that install has a 240-second budget in
`google-play-console/scripts/runtime.py`.

The generated entry therefore sets `timeout.startup` to 300 seconds — as it
does for every generated local MCP server, since any of them may pay a
download or install on first launch — instead of relying on OpenCode's
30-second default. The server works from the generated config alone: the
first connection is simply slow while the runtime installs, then normal.
Pre-installing the runtime once from the checkout root is an optional
speedup that avoids the slow first connection:

```bash
python3 google-play-console/scripts/manage.py install-runtime
```

This needs Python 3.9+ and network access. Afterwards, follow
[`google-play-console/README.md`](google-play-console/README.md) for account
profiles and credentials.

### Scheduler: the TypeScript plugin

`scheduler/opencode/` is the one genuine OpenCode plugin in this repository:
a small TypeScript package (`Plugin.define` with id `scheduler`; its
`package.json` version mirrors `scheduler/plugin.json`, enforced by
`scheduler/tests/test_opencode_package.py`) that forwards OpenCode lifecycle
signals to the existing Python scheduling core as
`python3 scheduler/scripts/scheduler.py hook --engine opencode`, and polls the
core in place of a native minute clock. It is a shim over the Python core, not
a TypeScript rewrite. See `scheduler/opencode/README.md` for its options
(`helper`, `python`, `stateHome`, `intervalMs`, passed via the object form of
a `plugins` entry).

Install the Python runtime once — without it the hooks fail open and scheduled
prompts do not fire:

```bash
python3 scheduler/scripts/scheduler.py install-runtime
```

That requires Python 3.11 or newer.

> **Loading caveat (OpenCode v2.0.29).** The generated config carries a
> `plugins` entry for this package (`./opencode` per-plugin,
> `./scheduler/opencode` in the root config), and `opencode debug config`
> shows that entry — but on OpenCode v2.0.29, probed during this change,
> config `plugins` entries did not execute the package's `setup()`: the
> string package-dir entry, the string entrypoint-file entry, and the
> `{package}` object form were all tried, and none registered the
> `scheduler` plugin or ran its prompt hook (a locally `bun install`ed
> copy could not be confirmed either — the install timed out — while the
> verified path below works without a local `node_modules`). Do not rely
> on the entry by itself on that version. The verified path is
> `.opencode/plugins/` auto-load, exercised by
> `scheduler/tests/test_opencode_package.py`: copy the package entrypoint
> into the project's `.opencode/plugins/` and point the shim at the Python
> core with `SESSION_SCHEDULER_HELPER` (and `SESSION_SCHEDULER_PYTHON` if
> `python3` is not your Python 3.11+ interpreter):
>
> ```bash
> mkdir -p .opencode/plugins
> cp /absolute/path/to/jala-agent-plugins/scheduler/opencode/src/index.ts .opencode/plugins/scheduler.ts
> SESSION_SCHEDULER_HELPER=/absolute/path/to/jala-agent-plugins/scheduler/scripts/scheduler.py \
> opencode
> ```
>
> Re-copy the file after updating your checkout. The package is not published
> to npm; it is consumed from this git checkout.

### Not supported: `microsoft-office-addin`

`microsoft-office-addin` is unsupported in OpenCode and has no generated
`opencode.json`. It is excluded entirely rather than partially shipped: the
plugin's core is a chat pane inside Office documents talking to a local Codex
CLI bridge, which has no meaning in OpenCode, so its document tools are
deferred with it instead of being exposed on their own. Its Codex install is
unchanged; see the Codex section above and
[`microsoft-office-addin/README.md`](microsoft-office-addin/README.md).

### Generated files: do not edit

Each plugin declares its Selected hosts once, in its root `plugin.json`
under `extensions.tech.jala.hosts` (`codex`/`claude`/`opencode`, each
`{"selected": true}` or `{"selected": false, "reason": "..."}`; missing
means selected). The effective matrix is Codex 16/16, Claude Code 13/16
(`microsoft-office-addin` and `mattpocock-skills-*` excluded), and OpenCode
15/16 (`microsoft-office-addin` excluded). `scripts/generate_opencode_config.py`
owns the following generated artifacts — **do not hand-edit them**; edit the
canonical sources instead and regenerate:

| Generated file | Count | Derived from |
| --- | --- | --- |
| `opencode.json` (repository root) | 1 | All OpenCode-selected plugins (scan/full-set runs only) |
| `<plugin>/opencode.json` | 15 | That plugin's manifests (skills, MCP, identity); not for `microsoft-office-addin` |
| `.agents/plugins/marketplace.json` | 1 catalog, 16 entries | Hosts declarations (membership), Codex `policy` template, root interface `category`; existing entry text/order preserved |
| `.claude-plugin/marketplace.json` | 1 catalog, 13 entries | Hosts declarations (membership); existing entry text/order preserved |
| `<plugin>/mcp.json` | 5 (`figma-ui`, `google-play-console`, `mattermost-jala`, `metabase-jala`, `microsoft-office-addin`) | Canonical `<plugin>/.mcp.json` (portable dialect: `$schema`, explicit stdio `type`, `http` → `streamable-http`) |
| `<plugin>/.mcp.claude.json` | 4 (`figma-ui`, `google-play-console`, `mattermost-jala`, `metabase-jala`) | Canonical `<plugin>/.mcp.json` for Claude-selected MCP plugins (`${PLUGIN_ROOT}` → `${CLAUDE_PLUGIN_ROOT}`, no `cwd`); none for `microsoft-office-addin` |

Hand-owned (edit these): each root `plugin.json` including its
`extensions.tech.jala.hosts` declaration, each
`.codex-plugin/plugin.json` / `.claude-plugin/plugin.json` host manifest
(its `name`/`version`/`description`/`author`/`repository` must match the
root manifest), and each canonical `.mcp.json`.

The authoring loop is: declare hosts in the root manifest, edit canonical
sources and hand-manifest scalar fields, run the generator, run the
validator. After changing a manifest or a canonical `.mcp.json`,
regenerate and commit the artifacts with the change:

```bash
python3 scripts/generate_opencode_config.py
python3 scripts/generate_opencode_config.py --check
python3 -m unittest discover -s tests
for manifest in */plugin.json; do
  plugin="${manifest%/plugin.json}"
  python3 .agents/skills/create-plugin/scripts/validate_plugin.py "$plugin" || exit 1
done
```

For a single plugin, `python3
.agents/skills/create-plugin/scripts/validate_plugin.py <plugin>` runs the
same check. Naming plugins on the generator command line
(`python3 scripts/generate_opencode_config.py <plugin>`) regenerates only
those plugins' OpenCode configs and MCP derivatives and leaves the root
config and catalogs alone; `--check` regenerates in memory and exits
non-zero when a committed artifact is missing or stale (including a stale
file left behind by an exclusion), so drift fails loudly. Generator and
validator failures name the canonical file to edit and the command to run.
See [`docs/adr/0008-multi-host-packaging.md`](docs/adr/0008-multi-host-packaging.md)
for the decision and its accepted unverified runtime surfaces.

## Repository layout

The root repository is a plugin collection, not itself a plugin. Each top-level
plugin directory is independently installable, with host manifests and optional
skills or MCP configuration.

```text
jala-agent-plugins/
├── .agents/plugins/marketplace.json
├── .claude-plugin/marketplace.json
├── 9router-jala/
├── app-store-connect/
├── jala-app/
├── crisp-jala/
├── felix-agent/
├── figma-ui/
├── gog/
├── google-play-console/
├── mattermost-jala/
├── mattpocock-skills-engineering/
├── mattpocock-skills-productivity/
├── metabase-jala/
├── microsoft-office-addin/
├── odoo-jala-web/
├── odoo-jala-xmlrpc/
├── scheduler/
└── tableu-site-plugin/
```
