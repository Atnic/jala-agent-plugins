# Implementation validation — December 16, 2026

Package: `tableu-site-plugin` 0.1.0. Branch: `codex/tableau-jala-plugin`.
Validation ran in the isolated worktree without installing the plugin or changing
Tableau content. The implementation checks preceded PR preparation.

| Check | Result |
| --- | --- |
| `claude plugin validate tableu-site-plugin` | Passed local validation; two skills detected |
| Full generation followed by `--check` | In sync; only new package registration/config membership changed |
| Plugin offline tests, Python 3.9.6 | 55 passed after PR review; all original 39 retained |
| Published OpenCode JSON schema, root and plugin configs | Passed |
| Repository generator/catalog tests | 52 passed; includes local OpenCode config loading |
| Skill creator `quick_validate.py`, both skills | Passed |
| Skill UI YAML constraints | Passed |
| Tracked diff and new package whitespace | Passed |
| `validate_plugin.py tableu-site-plugin` | Passed |

Read-only live check used the existing Chrome Support Jala site session:

| Packaged CLI command | Result |
| --- | --- |
| `flows --limit 1` | One returned, total count 16 |
| `projects --limit 1` | One returned, total count 16 |
| `status --verify` | Site verified |

The smoke used actual session import verification, CLI dispatch and HTTPS
transport. It replaced only credential storage/loading with process memory.
The captured cURL was transferred on stdin, clipboard cleared, and runtime
bindings reset afterward. No session was persisted. No SQL/editor operations,
publication, workflow execution or connection changes were made during this
implementation check. See [repeat procedure](README.md).

The prior research inventory was initially copied from the original checkout at
SHA-256 `ce8ba074dfb1b8536f94e0d4035781dd9c2ee422fd76086f4a32eb65d24b76e9`.
This worktree's copy now adds retention/timestamp guidance; its original discovery
tables and historical observations remain. The original checkout's copy is unchanged.
The original checkout retained its `feat/supports-search-tool-true` branch and
`ba7c068e6ed83dd29cada82e131ab57378cd7c4e` HEAD, with only the pre-existing
untracked research directory.

At 06:19 UTC, the current helper was also tested with the existing Chrome Support
Jala login and actual native macOS Keychain. Import verified and saved the site
under `dwiwahyu-dc8998a770`. New subprocesses using the persistent per-user runtime
then passed `sites list`, explicit-site `status --verify`, `projects --limit 1`
and `flows --limit 1`, with both lists reporting 16 total items. See
[the sanitized timestamped results](evidence/chrome-keychain-2026-12-16T061904Z.json).
Credentials remained in Keychain; no native storage mocks were used. Chrome
remained open. No SQL, authoring saves, publication or output runs were requested.

Limits: installed-host discovery and native storage on Windows/Linux are untested;
SQL and run command behavior has offline coverage backed by prior endpoint
research, not new production mutations. Async preview polling, simultaneous
sessions for two real sites and fully quitting Chrome remain unverified. CI includes Python 3.9 and
3.12; only 3.9.6 ran locally. Claude's separate public-directory profile reports
missing license metadata and artwork; local plugin validation passes. No license
or artwork has been invented.

Structure review separated content, output execution and SQL authoring into
modules with corresponding test files. CLI dispatch keeps argument/input/result
handling; native draft response handling moved into the SQL module. The main
skill now routes by user intent and states completion criteria. Local `contracts`
discovery shares the execution registry and packages sanitized request examples
for all 163 recorded method/path pairs, so installed agents can look up a request
without loading the source repository's research inventory. The two added tests
exercise discovery without credentials/network and preserve the read-only scope.
No live mutations or new live login capture were made for this structure review.

Multi-site follow-up uses the actual content URL as `--site`, preserves the
legacy native credential, migrates it on a successful save, and locks registry
updates. Eleven added tests cover selection, migration, refresh/removal isolation,
verified/uncertain rollback, origin collisions, lock contention and expiry isolation.
No native credential mutation or live two-site experiment was made for that
follow-up. The single-site live proof above predates the selector change.

The first PR CI run passed Python 3.12 but Python 3.9 setup failed before tests:
`ubuntu-latest` resolved to Ubuntu 26.04 with no available 3.9 build. This workflow
now pins Ubuntu 22.04; the published actions/python-versions manifest confirms
an x64 Python 3.9.25 build for that runner. Follow-up plugin CI passed on Python 3.9 and 3.12.

PR review fixed three issues: uncertain outcomes for malformed post-save responses,
nonzero exit on published-query mismatch, and a pre-write clean-native-baseline
guard against publishing unrelated pending draft edits. Three regression tests
cover these cases. Graph-only/encoded published exports stop before any save.
