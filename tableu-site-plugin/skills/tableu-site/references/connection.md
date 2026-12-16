# Browser session and persistent runtime

Read for first setup, connection replacement or expiry. This follows the Crisp
pattern: browser login, private capture, read verification, native storage, then
independent scripts. This plugin does not supply browser/network-inspection tools.

## Runtime

Python 3.9+ and pip are needed once for bootstrap:

```bash
<HOST_PYTHON> <SKILL_DIR>/scripts/tableu_api.py install-runtime
```

Use the returned Python path, normally
`~/.config/tableu-site-plugin/runtime/bin/python` on macOS/Linux or
`~/.config/tableu-site-plugin/runtime/Scripts/python.exe` on Windows.
Dependencies are pinned to compatible major/minor ranges in `requirements.txt`.
Runtime and credentials survive plugin-cache updates. No environment variables
or credential files are needed.

`<SITE>` is the actual content URL in the selected `#/site/<SITE>/...` URL.
For example, use `--site dwiwahyu-dc8998a770`. Put it before every session or
remote command; `install-runtime`, `sites list` and `contracts` are local and
need no selector.

```bash
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py sites list
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> status
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> status --verify
```

Native backends: macOS Keychain, Windows Credential Manager, Linux Secret
Service. An unlocked/available backend is required. Service:
`tech.jala.tableu-site-plugin`; account: `connection`. Each actual site content
URL has its own session within a versioned native registry. A new site preserves
other entries; refresh/removal affects the selected site only. Site selection
has no implicit default or global active state. The original single session
remains readable under its actual content URL; the next successful save migrates
it to the registry. Updates hold a local process lock, verify read-back and
restore the previous native value on failure.

One content URL maps to one pod origin. If that content URL is already stored
on another pod, import stops; explicitly remove the saved site before replacing
it. Entries with the same content URL on different pods are not supported by
this selector.

## Capture and import

Default login URL:
`https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/home`.
Other Tableau Cloud site URLs can be selected explicitly. Self-hosted Tableau
Server, arbitrary origins, automatic cross-site session switching and public REST token
sign-in are outside version 0.1.0.

The supported capture is the observed getSessionInfo POST, with its normal
`{"method":"getSessionInfo","params":{}}` body (null params are also accepted).
Import sends its own read verification; it does not replay arbitrary captured
payloads. Keep request/header values in memory.

Prefer structured JSON over private subprocess stdin. A browser runtime that
supports private subprocess transfer can pass:

```javascript
// request is the actual observed getSessionInfo network request.
const headers = Object.fromEntries(Object.entries(request.headers)
  .map(([k, v]) => [k.toLowerCase(), v]));
const input = JSON.stringify({
  request_url: request.url,
  cookie: headers.cookie,
  xsrf_token: headers['x-xsrf-token'],
  site_url: selectedSiteUrl
});
const {spawnSync} = await import('node:child_process');
const siteContentUrl = new URL(selectedSiteUrl).hash.split('/')[2];
const result = spawnSync(runtimePython, [helperPath, '--site', siteContentUrl, 'import-session'], {
  input, encoding: 'utf8', timeout: 60000
});
// Do not emit input, headers, request objects or the complete subprocess object.
nodeRepl.write({exitCode: result.status, imported: result.status === 0});
```

This snippet requires a runtime that actually exposes those operations. Use only
the browser tool's documented network APIs; it is not permission to read browser
profile databases, use hidden CDP connections or bypass host restrictions.

For the native Computer/Chrome DevTools path used in the research:

1. Select the intended site/profile, open Network and reload normally.
2. Filter `getSessionInfo`, select that POST and use **Copy as cURL** (POSIX
   format). Do not select a run, save, publish, login form, or whole HAR.
3. Invoke the helper immediately:

```bash
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> import-curl --clipboard
```

For a different explicitly chosen Cloud site, append `--site-url <site-url>`.
Its content URL must match `--site <SITE>`; a mismatch stops before clipboard
access or verification. Structured stdin imports are checked before HTTP/save.
The CLI reads/clears the clipboard using pbpaste/pbcopy, PowerShell, wl-paste/
wl-copy, or xclip when available. This is a temporary OS clipboard handoff;
clipboard managers may retain history, so prefer memory-to-stdin when available.
Only use it for the requested session capture. The lexer handles Bash ANSI-C
Unicode escapes, validates the read request, and never runs the copied command.
For a private runtime-held cURL string, omit `--clipboard` and supply it on stdin.

The helper verifies origin, site content URL, site LUID/numeric ID and read
access before saving. Only the two required cookies and matching XSRF header are
saved. Failed verification leaves existing saved credentials untouched.

A site's failed session never selects another saved entry. Per-request site
verification applies to the explicit target. We have not live-tested two sites'
session independence after browser switching; if a stored session fails, repeat
capture for that site while preserving others.

## Expiry and recovery

Tableau Cloud documents a two-hour idle user-session timeout. This integration
has not established an absolute browser-cookie lifetime or whether script calls
extend it. [Cloud security](https://help.tableau.com/current/online/en-us/to_security.htm).
No keepalive or refresh scheduler is included. A missing session, 401 or login
redirect should trigger browser setup again; a 403 can instead mean an account
permission or disabled feature. Fully quitting Chrome was not tested.

Read-only requests may be resumed after recovery. A run/save that lost its
acknowledgment must be reconciled first: the helper never retries it. Delete the
local saved session only when requested:

```bash
<RUNTIME_PYTHON> <SKILL_DIR>/scripts/tableu_api.py --site <SITE> sites remove
```
