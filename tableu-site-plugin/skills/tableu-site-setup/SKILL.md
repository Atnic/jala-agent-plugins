---
name: tableu-site-setup
description: Connect Tableu Site using an existing Tableau Cloud browser login, privately import its session into the native OS secret store, or replace an expired/rejected session. Use when Tableu Site has no working saved connection.
---

# Tableu Site setup

Setup is **user browser login → capture getSessionInfo → verify the intended
site → save to native storage → resume scripts**. It creates no API token,
changes no Tableau credentials, and does not run workflows.

1. Resolve `../tableu-site/scripts/tableu_api.py` and read the
   [connection reference](../tableu-site/references/connection.md).
2. Reuse the persistent runtime; if missing run `install-runtime` with Python
   3.9+. Use its returned Python. Resolve the actual content URL from the user's
   `#/site/<SITE>/...` URL, e.g. `dwiwahyu-dc8998a770`. Run `sites list`, then
   `--site <SITE> status --verify` to reuse that site's session unless replacement
   was requested. Missing another site preserves existing sessions. A confirmed
   feature/permission 403 does not require recapture.
3. Reuse the user's preferred browser/profile and authenticated site tab. For
   the JALA default, use the Support Jala Chrome profile when available. Let the
   user complete login/SSO/MFA. Do not change browser security settings or create
   a new PAT to bypass a missing session.
4. Observe the actual `POST /vizportal/api/web/v1/getSessionInfo` request from a
   normal site-page reload. Capture its Cookie and X-XSRF-TOKEN headers. Keep the
   values in the browser/runtime, never in output. The helper retains only
   `workgroup_session_id` and `XSRF-TOKEN`, and validates the pair.
5. Prefer the private structured-stdin import in the connection reference. With
   native DevTools-only access, choose **Copy as cURL** for that one read request
   and run `--site <SITE> import-curl --clipboard --site-url <full-site-url>`.
   The selected value must match the actual site, and the command reads/clears the clipboard
   before verification and parses the text as data; it never executes cURL.
   Never paste a capture into a shell, chat or file. If no private transfer is
   available, report the concrete capture blocker.
6. With the same explicit `--site <SITE>`, `status --verify` and a bounded
   `projects --limit 1` must succeed before
   reporting connection success. Report status/counts, not header values or
   private content. Resume the user's original task after successful recovery.

Failed verification preserves the previously saved connection. If native secret
storage is unavailable, report it; there is no plaintext fallback. Saving an
expiring user session does not make it permanent. For setup alone, stop after
the read checks. `--site <SITE> sites remove` removes only that saved site's local
session; it does not log out/revoke Tableau or remove other saved sites.
