# JALA App

Work with your production JALA farms, ponds, cultivation cycles, stock, market data and farm finances in Codex or Claude Code. The plugin includes a JALA App skill and the complete audited Felix JALA App reference set. The runtime calls JALA REST under the signed-in user's permissions.

## Install from this checkout

Run the commands for your host, pointing the marketplace command at this repository's absolute path.

```sh
codex plugin marketplace add /absolute/path/to/jala-agent-plugins
codex plugin add jala-app@jala-agent-plugins
```

```sh
claude plugin marketplace add /absolute/path/to/jala-agent-plugins
claude plugin install jala-app@jala-agent-plugins
```

Use Python 3.9 or newer and install the dependency in the Python environment available to your agent.

```sh
python3 -m pip install -r /absolute/path/to/jala-agent-plugins/jala-app/skills/jala-app/scripts/requirements.txt
```

The runtime uses macOS Keychain, Windows Credential Manager, or Linux Secret Service (with an unlocked session). Set `JALA_APP_AUTH_URL` to the approved JALA-hosted HTTPS sign-in origin in the agent's launch environment. The service must be online before real sign-in is available. The OS credential store holds the access token, refresh token and pending device code per local profile.

## Use

From the installed skill directory:

```sh
python3 scripts/jala_app.py start
python3 scripts/jala_app.py poll
python3 scripts/jala_app.py status
python3 scripts/jala_app.py request GET /api/farms --query per_page=50
python3 scripts/jala_app.py disconnect
```

After `start`, open the returned verification URL, enter the displayed code, and approve access. Run `poll` at the returned interval until connected. `status` verifies access with the JALA profile endpoint. Pass `--profile <name>` before the command to use a different local connection. Disconnect removes the local credentials and pending sign-in for that profile. Use JALA account controls to revoke access server-side where available.

The skill handles target resolution and write confirmation. Requested creates and edits proceed directly when clear. Deletes and other sensitive actions follow the confirmation rules in the skill and its resource references. The CLI is a transport and assumes the caller has applied those rules.

## Hosted sign-in contract

The broker receives JSON POSTs at its configured HTTPS origin. Its production deployment owns the JALA OAuth client ID and secret. The mock implements this proposed contract.

| Route | Request | Success |
| --- | --- | --- |
| `/start` | `{}` | `device_code`, `user_code`, `verification_uri`, `interval`, `expires_in` |
| `/poll` | `device_code` | `access_token`, `refresh_token`, `token_type` (Bearer), `expires_in` |
| `/refresh` | `refresh_token` | Same token response as poll, including the current refresh token |

Durations are positive integer seconds. `verification_uri` is `https://app.jala.tech/oauth/device`. A successful response uses HTTP 200. The service can pass through OAuth errors as JSON with an `error` field and HTTP 400, 401, 403, or 429. Polling recognizes `authorization_pending`, `slow_down`, `access_denied`, and `expired_token`. Refresh recognizes `invalid_grant` as a signal to sign in again. Production sign-in depends on the broker and JALA production device authorization being available.

## Local tests

From the repository root:

```sh
python3 -m unittest discover -s jala-app/tests -v
```

The tests use a loopback mock service and a test credential store. Requests never reach JALA production.
