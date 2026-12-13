# Handoff — Set `supports_search_tool: true` in the 9Router Codex catalog

Status: ready for implementation in `Atnic/jala-agent-plugins`
Scope: `9router-jala` plugin only (Codex catalog)
Date verified: 2026-12-14 (Asia/Jakarta)
Codex version verified against: `codex-cli 0.177.4` (desktop-bundled binary)

---

## 1. Request

Set `"supports_search_tool": true` on the `9router-jala` entry in the bundled
Codex model catalog so Codex offers its native Responses `web_search` tool
to the model instead of forcing client-side search/fetch loops.

Target file (only file to change for the catalog value):

`9router-jala/skills/9router-setup/assets/models_9router_jala.json`

Current `origin/main` entry (abridged — field is absent, 16 keys total):

```json
{
  "slug": "9router-jala",
  "display_name": "9Router JALA",
  "description": "Model provided by JALA 9Router.",
  "base_instructions": "You are Codex, an AI coding assistant. Help the user complete software tasks in their workspace.",
  "model_messages": {
    "instructions_template": "You are Codex, an AI coding assistant. Help the user complete software tasks in their workspace."
  },
  "default_reasoning_level": "medium",
  "supported_reasoning_levels": [ "... low / medium / high / xhigh / max ..." ],
  "shell_type": "shell_command",
  "visibility": "list",
  "supported_in_api": true,
  "priority": 3,
  "availability_nux": null,
  "upgrade": null,
  "support_verbosity": false,
  "truncation_policy": { "mode": "tokens", "limit": 10000 },
  "experimental_supported_tools": []
}
```

Desired change (add one field per catalog entry; keep field order after
`supported_reasoning_levels`, matching the upstream/built-in catalog order):

```diff
       ],
+      "supports_search_tool": true,
       "shell_type": "shell_command",
```

Do **not** add `web_search_tool_type` in this change unless Codex 0.177.4
testing shows it is required. With the field absent, Codex resolves it to
`text` (verified locally). Built-in models resolve to `text_and_image`, but
that value must not be copied without a capability reason — see §6.

## 2. Why — evidence from a live work machine

### 2.1 Absent field resolves to `false`

Local catalog had no `supports_search_tool`. Resolving it with the current
desktop binary:

```bash
codex debug models   # renders the catalog as Codex resolves it
```

Before the trial edit:

```text
9router-jala:  supports_search_tool=False  web_search_tool_type='text'
9router-farid: supports_search_tool=False  web_search_tool_type='text'
```

After adding `"supports_search_tool": true` to both local entries:

```text
9router-jala:  supports_search_tool=True   web_search_tool_type='text'
9router-farid: supports_search_tool=True   web_search_tool_type='text'
```

Interpretation: the field is a serde `bool`; absent ⇒ `false`. The catalog
entry must declare it explicitly to opt in. (The trial edit was later
reverted locally; this handoff asks for the value in the repo catalog.)

Reference comparison — built-in Codex models
(`~/.codex/models_cache.json`, 13 models, all identical on this field):

```text
gpt-6.2-sol: supports_search_tool=True
             web_search_tool_type='text_and_image'
             tool_mode='code_mode_only'
             experimental_supported_tools=[request_user_input_async,
               send_message_to_user_async, clock,
               literature_search_query, multi_agent_v2_in_code_mode]
```

### 2.2 Feature flags on Codex 0.177.4 (`codex features list`)

Relevant rows only:

```text
search_tool                    removed            false
standalone_web_search          under development  false
web_search_indexed_default     stable             false
web_search_cached              deprecated         false
web_search_request             deprecated         false
tool_search                    removed            false
code_mode_tool_search          under development  false
```

And the TUI flag still exists:

```text
codex --help
  --search    Enable live web search. When enabled, the native Responses
              `web_search` tool is available to the model
              (no per-call approval)
```

`codex exec --help` has **no** `--search` flag on 0.177.4. The catalog flag
gates whether Codex *offers* the hosted tool; it does not by itself enable
the TUI `--search` session flag or a `codex exec` run.

### 2.3 Binary evidence for the replacement mechanism

Strings in the 0.177.4 binary (`/Applications/ChatGPT.app/.../codex`):

- `supports_search_tool` — per-model field (15 occurrences; present in
  `ModelInfo` struct field lists).
- `supports_standalone_web_search` — **per-provider** field in
  `ModelProviderInfo` (struct with 25 elements), next to
  `supports_websockets`.
- `external_web_access` / `indexed_web_access` — the two hosted-tool
  access kinds in the Responses tool enum (`web_search` tool with
  `external_web_access` / `indexed_web_access`, `filters`,
  `user_location`, `search_context_size`, `search_content_types`,
  `allowed_domains`, `country/region/city/timezone`).
- `web_search_indexed_default` — the new stable feature that selects
  indexed access by default.
- `allowed_web_search_modes` — enterprise/managed policy key (do not
  touch from this plugin).

So the modern stack is three layers, and this handoff only owns layer 1:

1. **Per-model** (`supports_search_tool` in this catalog) — this change.
2. **Per-provider** (`supports_standalone_web_search` in
   `[model_providers.9router-jala]`) — follow-up, needs its own test.
3. **Global/feature** (`standalone_web_search`,
   `web_search_indexed_default`, TUI `--search`) — user/session choice,
   not plugin defaults to force silently.

## 3. Gateway reality check (must read before merging)

The catalog flag alone does **not** make search work for the current
`9router-jala` combo. Live tests against `https://9router.jala.tech/v1`
(2026-12-14, via the plugin helper `gateway.py request`, bypassing Codex
and the catalog entirely):

| # | Model | Tools sent | Result |
|---|-------|------------|--------|
| 1 | `9router-jala` | `[{"type":"web_search"}]` | Dropped. Response echoes `tools: []`. No `web_search_call`. Answers from memory (inconsistent across runs: `1.0.0` vs control `1.12.0`). |
| 2 | `9router-jala` | none (control) | Same backend answers from memory. Proves #1 did not search. |
| 3 | `9router-jala` | function tool `get_weather` | ✅ Works — `function_call` emitted correctly. Tool calling in general is fine; hosted tools are the special case. |
| 4 | `openai/gpt-6.2-sol` | `[{"type":"web_search"}]` | ✅ Works. Tool echoed back normalized, real `web_search_call` with query, correct answer `0.177.4` with URL citation to the GitHub release. |

Resolved backend for the combo on that day: `muse-ember-1.1-free`
(billing source `go`, cost 0). Hosted `web_search` is executed
**server-side by the provider** — a non-OpenAI backend has no such engine,
so the gateway strips the hosted tool during Responses→backend translation
instead of failing the request with `400 unknown tool type`. Function
tools survive translation; hosted tools do not.

Consequences / risks of shipping `true` alone:

- Codex will offer `web_search`; the gateway will silently drop it; the
  model answers from memory **while appearing to have searched**. That is
  worse than an honest `false` for trust, even though token behaviour is
  unchanged (no client-side fetch loop is triggered by a dropped tool).
- Therefore: **the implementer must decide explicitly** whether to ship
  `true` now as forward-compatible opt-in (harmless today, correct once
  the gateway routes to a search-capable backend or emulates the tool),
  or to pair it with the gateway work in §7. Do not ship it believing it
  enables search on the current combo. It does not.

The user's reported motivation ("when false, tokens get eaten hugely") is
consistent with this: with no hosted tool offered, search from inside the
agent loop degenerates into repeated client-side fetches whose page
contents enter context turn after turn. That cost is real, but removing
it requires the gateway/provider to actually execute hosted search
(§7), not only the catalog flag.

## 4. How the catalog reaches users (why one file is enough)

- `9router-jala/scripts/gateway.py::prepare_codex_config()` reads
  `skills/9router-setup/assets/models_9router_jala.json`, verifies an
  entry with `slug == "9router-jala"` exists, re-serializes it
  (`json.dumps(..., indent=2) + "\n"`), and `configure_codex()` writes it
  atomically ( mode `0600`) to `$CODEX_HOME/models_9router_jala.json`
  (default `~/.codex/models_9router_jala.json`), then sets
  `model_catalog_json` in `config.toml`.
- There is **no generator** for this file. `scripts/generate_opencode_config.py`
  generates marketplaces/OpenCode configs from plugin manifests — it does
  not emit this catalog. Editing the JSON directly is the correct source
  change; no declaration/manifest edit is needed.
- `9router-farid` is **not** in the repo catalog (removed by
  `ac88068c9 refactor(9router-jala): remove finance combo, keep only 9router-jala`).
  It only existed in one user's local catalog. This change must not
  re-add it. (If a future change re-adds entries, the flag rule applies
  per entry.)
- Installed legacy catalogs on user machines are overwritten on the next
  `setup-codex` run. That is the intended distribution path; no migration
  code is needed.

## 5. Implementation steps

1. Branch from current `main` (this handoff was written against
   `origin/main` at `2bf11ee`).
2. Edit `9router-jala/skills/9router-setup/assets/models_9router_jala.json`:
   add `"supports_search_tool": true` to the `9router-jala` entry, after
   `supported_reasoning_levels`. Change nothing else (no version bump in
   `plugin.json` unless release process requires it — check
   `9router-jala/plugin.json` `version` policy in recent commits).
3. Add/extend a test asserting the bundled catalog entry declares the
   flag. Suggested home: `9router-jala/tests/test_gateway.py`,
   `test_configure_codex_installs_bundled_catalog_and_private_config`
   (already loads the installed catalog and asserts on `slug == "9router-jala"`).
   Assert `model["supports_search_tool"] is True`. Keep the existing
   assertions (`fetched_at`/`etag`/`client_version` absent, mode `0600`).
4. Run the plugin tests and the repo generator check:

   ```bash
   python3 -m pytest 9router-jala/tests -q
   python3 -m pytest tests/test_generate_opencode_config.py -q
   ```

   (Adjust to the repo's documented test command if different; the
   generator check must still pass — this change should not affect it.)
5. Manual verification on a machine with Codex ≥ 0.177.4:

   ```bash
   codex --version
   # after setup-codex with the new plugin build:
   codex debug models | python3 -c "import json,sys; d=json.load(sys.stdin); m=[x for x in d['models'] if x['slug']=='9router-jala'][0]; print(m.get('supports_search_tool'), m.get('web_search_tool_type'))"
   # expect: True text
   codex doctor   # config loaded, provider reachable
   ```

6. Restart Codex (catalog is read at startup) before judging behaviour.

## 6. Explicit non-goals / do-not-copy list

Do **not** copy these built-in fields into the 9Router entry as part of
this change:

- `tool_mode: "code_mode_only"` — built-ins run in code mode; the
  9Router entry uses shell tools. Copying it changes tool semantics.
- The built-in `experimental_supported_tools` list
  (`request_user_input_async`, `clock`, `literature_search_query`, …) —
  these are Codex-internal tools, not gateway capabilities.
- `web_search_tool_type: "text_and_image"` — only add if a test on
  0.177.4 shows `text` breaks offered-tool construction. Default
  resolution (`text`) was verified to parse and offer correctly in the
  local trial.
- `supports_standalone_web_search` on the provider — separate layer
  (§7.2); test it separately before adding to `merge_codex_config`
  defaults. `revert-codex` deletes the whole provider table, so no
  revert change is needed if it is ever added.
- Any `allowed_web_search_modes` policy — enterprise/managed only.

## 7. Follow-ups (separate decisions, not this PR)

### 7.1 Gateway/provider search execution (the actual enabler)

Pick one, owned by gateway/admin side:

- **(a) Route:** point the `9router-jala` combo (or an opt-in seat) at an
  OpenAI-native backend so hosted `web_search` passes through. Proven
  working today with `openai/gpt-6.2-sol` through the same gateway.
- **(b) Emulate:** gateway translates hosted `web_search` into an
  internal call to the existing search endpoint (`POST /v1/search`,
  model `exa/search`, `kind: webSearch`) and returns a synthesized
  `web_search_call` + annotations to the model. This is the correct
  long-term fix for non-OpenAI combos.

Until one of these lands, search-inside-the-loop for `9router-jala`
remains unavailable regardless of the catalog flag. The supported
search path today is the dedicated endpoint:

```bash
python3 9router-jala/scripts/gateway.py run 9router-web-search \
  --body search.json   # {"query": "...", "max_results": 3}
# verified live: returns real results (provider/query/results/answer/usage)
```

### 7.2 Provider opt-in

Evaluate adding `supports_standalone_web_search = true` to
`CODEX_SETUP_VALUES` in `gateway.py` (provider table
`[model_providers.9router-jala]`), gated on a Codex-version test:
older Codex builds may reject unknown provider fields under
`--strict-config`. If added, extend `test_gateway.py` merge tests and
document that TUI `--search` / `standalone_web_search` feature are still
required to use it.

### 7.3 Docs

After (7.1) or (7.2), update `9router-jala/skills/9router-setup/SKILL.md`
Codex config example and `9router-jala/skills/9router/references/models.md`
(they already warn: "catalog reports search capability for several chat
models; this does not prove that a plain chat request performs web
search" — keep that honesty until end-to-end search is verified).

## 8. Acceptance criteria

- [ ] Bundled catalog `9router-jala` entry contains
      `"supports_search_tool": true` and nothing else changed in the file.
- [ ] `codex debug models` on 0.177.4 resolves
      `supports_search_tool=True` (and `web_search_tool_type='text'`).
- [ ] Plugin tests pass, including a new assertion on the flag.
- [ ] Generator/check tests still pass (no marketplace drift).
- [ ] PR description states the §3 caveat verbatim in substance:
      catalog opt-in only; gateway still drops hosted `web_search` for
      the current combo until §7.1 lands; dedicated `/v1/search`
      remains the working search path today.
- [ ] No credentials, tokens, or local catalog paths from any
      work machine are committed.

## 9. References (all verified 2026-12-14)

- Repo: `Atnic/jala-agent-plugins`, branch `main` @ `2bf11ee`
  (checkout history: `9router-jala` added in
  `4e62dadab feat(9router-jala): add catalog management skill`).
- Catalog: `9router-jala/skills/9router-setup/assets/models_9router_jala.json`
  (single entry `9router-jala`, flag currently absent upstream).
- Installer: `9router-jala/scripts/gateway.py`
  `prepare_codex_config()` / `configure_codex()` (lines ~246–281 on main).
- Tests: `9router-jala/tests/test_gateway.py`
  (`test_configure_codex_installs_bundled_catalog_and_private_config`),
  `9router-jala/tests/test_codex_lifecycle.py`.
- Skill docs: `9router-jala/skills/9router-setup/SKILL.md`,
  `9router-jala/skills/9router/references/models.md`.
- Gateway: `https://9router.jala.tech/v1/models` (combo list),
  `/v1/models/web` (`exa/search`, `exa/fetch`), `POST /v1/responses`,
  `POST /v1/search`.
- Client: `codex-cli 0.177.4` — `codex debug models`,
  `codex features list`, `codex --help` (`--search`),
  `codex exec --help` (no `--search`), `codex doctor`.
