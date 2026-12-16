# Tests

Offline tests use synthetic credentials and mocked HTTP. Run all of them with
`<DEPENDENCY_PYTHON> -m unittest discover -s tableu-site-plugin/tests -v` from
the repository root. They require neither login nor an OS secret store.

| Test file | Responsibility |
| --- | --- |
| `test_auth.py` | Site selection/isolation, legacy migration, locked storage, import, XSRF and redaction |
| `test_client.py` | HTTP/site scope, read enforcement, local contract discovery and errors |
| `test_content.py` | Bounded data, flow archive reading and private downloads |
| `test_runs.py` | Plans, single submission, active/unknown statuses and terminal outcomes |
| `test_sql.py` | Preview isolation, SQL screening, draft identity/version and publication |

`support.py` contains shared synthetic fixtures and the skill-script import path.
Keep tests at each module's interface; preserve independent guardrail coverage
when moving implementation between files.

`live_smoke.py` is a separate, opt-in check of the real CLI/HTTP code against
the default researched Cloud site. It verifies `getSessionInfo`, then invokes
`status --verify`, `projects --limit 1` and `flows --limit 1`. Each CLI invocation explicitly selects the captured actual site with `--site`.
Credentials remain in process memory; the smoke replaces only the native store interface. No editor,
SQL preview, save, publish or output run is invoked. Successful smoke therefore
does not verify keyring persistence or installed-host workflows.
It checks one actual site; independence of two live browser-derived sessions
requires a separate read-only verification with both sites.

The [06:19 UTC native Keychain proof](evidence/chrome-keychain-2026-12-16T061904Z.json)
is separate from that memory-only smoke: it used the production import command,
then new persistent-runtime processes for saved-site listing, verification and
bounded project/flow reads. It contains timestamps and counts only. macOS native
persistence is established for that site; two-site independence and fully quitting
Chrome remain unverified.

Use the [setup capture procedure](../skills/tableu-site/references/connection.md)
to obtain one getSessionInfo cURL through the intended browser/profile. Transfer
that capture on private stdin to the dependency environment's Python running
`tests/live_smoke.py`. Never put it in a command argument, shell history, file or
chat message. For a native clipboard transfer, read it in a trusted runtime,
clear the clipboard immediately, then pass it to the subprocess stdin. Print
only the smoke's sanitized result; do not emit the complete subprocess object.

The smoke prints command names, verification status and counts only. A session
failure is a failed live check, not permission to change server settings or
submit another workflow. Refresh login when needed and explicitly rerun the
read-only check.
