#!/usr/bin/env python3
"""Felix API and client setup CLI. JSON output; credentials are handled locally."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys

from client import Client, OPERATIONS, is_durable_stream
from runtime import Connections, FelixError, credential_runtime, detect_host, profile_name, state_dir
from sessions import Sessions


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--connection", help="Explicit named Felix instance/API Contact; no default")
    commands = result.add_subparsers(dest="command", required=True)
    commands.add_parser("operations", help="List every supported API operation and route")
    unified = commands.add_parser("setup-client", help="Choose a saved connection and configure Codex, OpenCode, Claude Code, or Claude Desktop")
    unified.add_argument("--connection", dest="client_connection", help="Preselect a saved connection")
    unified.add_argument("--client", choices=["codex", "opencode", "claude", "claude-desktop"], help="Preselect the client")
    unified.add_argument("--model-name", help="Pre-fill the model display name; API ID stays felix")
    unified.add_argument("--auth-mode", choices=["chatgpt", "api"], default="chatgpt")
    unified.add_argument("--transport", choices=["websocket", "http"], default="websocket")
    unified.add_argument("--config", help="OpenCode JSON/JSONC config path")
    codex = commands.add_parser("setup-codex", help="Open shared client setup with Codex preselected, or apply a saved connection")
    codex.add_argument("--reuse-saved-key", action="store_true", help="Apply --connection directly without opening the chooser")
    codex.add_argument("--auth-mode", choices=["chatgpt", "api"], default="chatgpt",
                       help="ChatGPT identity plus Felix inference (default), or explicit API-only mode")
    codex.add_argument("--transport", choices=["websocket", "http"], default="websocket")
    commands.add_parser("codex-status", help="Inspect active Felix Codex connection without exposing keys")
    commands.add_parser("revert-codex", help="Remove selected Felix provider and restore matching setup-owned settings")
    opencode = commands.add_parser("setup-opencode", help="Open shared client setup with OpenCode preselected, or apply a saved connection")
    opencode.add_argument("--reuse-saved-key", action="store_true")
    opencode.add_argument("--transport", choices=["websocket", "http"], default="websocket")
    codex.add_argument("--model-name", help="Model display name; API model ID stays felix")
    opencode.add_argument("--model-name", help="Model display name; API model ID stays felix")
    for command in [opencode, commands.add_parser("opencode-status"), commands.add_parser("revert-opencode")]:
        command.add_argument("--config", help="Explicit OpenCode JSON/JSONC config path")
    commands.add_parser("install-env", help="Install the saved connection key into the user session environment (launchd/systemd/setx) for direct OpenCode sessions")
    launcher = commands.add_parser("run-opencode", help="Start OpenCode with selected saved key in its child environment")
    launcher.add_argument("--config", help="Explicit OpenCode JSON/JSONC config path")
    launcher.add_argument("--executable", default="opencode", help="Compatible OpenCode CLI executable")
    launcher.add_argument("arguments", nargs=argparse.REMAINDER, help="OpenCode arguments after --")
    claude = commands.add_parser("setup-claude", help="Open shared client setup with Claude Code preselected, or apply a saved connection")
    claude.add_argument("--reuse-saved-key", action="store_true", help="Apply --connection directly without opening the chooser")
    claude_desktop = commands.add_parser("setup-claude-desktop", help="Open shared client setup with Claude Desktop preselected, or apply a saved connection")
    claude_desktop.add_argument("--reuse-saved-key", action="store_true", help="Apply --connection directly without opening the chooser")
    commands.add_parser("claude-status", help="Inspect the saved Felix Claude Code setup without exposing keys")
    commands.add_parser("claude-desktop-status", help="Inspect the saved Felix Claude Desktop profile without exposing keys")
    commands.add_parser("claude-desktop-values", help="Print non-secret Claude Desktop gateway values for a saved connection")
    commands.add_parser("revert-claude", help="Remove the Felix Messages endpoint from Claude Code settings")
    commands.add_parser("revert-claude-desktop", help="Remove the Felix Claude Desktop profile or restore the previous configuration")
    detected = commands.add_parser("setup-detected", help="Configure the detected harness (Codex, OpenCode, or Claude Code) to use Felix")
    detected.add_argument("--client", choices=["auto", "codex", "opencode", "claude"], default="auto",
                          help="Client to configure (default: detect from the environment)")
    detected.add_argument("--reuse-saved-key", action="store_true", help="Apply --connection directly without opening the chooser")
    detected.add_argument("--auth-mode", choices=["chatgpt", "api"], default="chatgpt",
                          help="Codex only: ChatGPT identity plus Felix inference (default), or explicit API-only mode")
    detected.add_argument("--transport", choices=["websocket", "http"], default="websocket")
    detected.add_argument("--model-name", help="Model display name; API model ID stays felix")
    detected.add_argument("--config", help="OpenCode JSON/JSONC config path")
    detected_revert = commands.add_parser("revert-detected", help="Remove provider setup from the detected harness (Codex, OpenCode, or Claude Code)")
    detected_revert.add_argument("--client", choices=["auto", "codex", "opencode", "claude"], default="auto",
                                 help="Client to revert (default: detect from the environment)")
    detected_revert.add_argument("--config", help="OpenCode JSON/JSONC config path")
    connections = commands.add_parser("connections", help="Set up/list/check/remove local connection profiles")
    connections.add_argument("action", choices=["add", "setup", "list", "status", "forget"])
    connections.add_argument("--check", action="store_true", help="Verify current access with agent discovery")
    api = commands.add_parser("api", help="Invoke one supported API operation")
    api.add_argument("operation", choices=sorted(OPERATIONS))
    for field in ["agent", "session", "turn", "subagent", "file", "environment", "artifact", "response"]:
        api.add_argument(f"--{field}-id")
    api.add_argument("--query", action="append", default=[], metavar="KEY=VALUE", help="Repeat for pagination/filters")
    api.add_argument("--body-file", help="JSON request file; '-' reads stdin")
    api.add_argument("--idempotency-key", help="For work-creating operations only; never automatically retries")
    api.add_argument("--anthropic-version", help="Send anthropic-version header (Messages API; selects the Anthropic file-upload shape)")
    api.add_argument("--anthropic-beta", help="Send anthropic-beta header (accepted and ignored by Felix today)")
    api.add_argument("--file", help="Local file for files.upload")
    api.add_argument("--purpose", choices=["user_data", "vision", "assistants"], default="user_data")
    api.add_argument("--expires-after", type=int, help="Upload TTL in seconds")
    api.add_argument("--output", help="New local file for binary content downloads")
    api.add_argument("--seconds", type=float, default=20, help="Bounded SSE subscription duration, at most 300")
    api.add_argument("--all", action="store_true", help="Collect every list page")
    sessions = commands.add_parser("sessions", help="Start/send/wait with durable submission receipts")
    sessions.add_argument("action", choices=["start", "send", "wait", "cancel"])
    sessions.add_argument("--session-id")
    sessions.add_argument("--turn-id", help="Required for wait; optional observed turn for cancel")
    source = sessions.add_mutually_exclusive_group()
    source.add_argument("--input-file", help="UTF-8 prompt file; '-' reads stdin")
    source.add_argument("--messages-file", help="JSON user-message array, including inline images")
    sessions.add_argument("--metadata-file", help="JSON metadata for new sessions")
    sessions.add_argument("--idempotency-key", help="Stable message key; generated and saved if omitted")
    sessions.add_argument("--retry-uncertain", action="store_true", help="Explicitly retry the same uncertain keyed submission")
    sessions.add_argument("--wait-seconds", type=float, default=20, help="0–300 seconds; timeout keeps execution running")
    local = commands.add_parser("local", help="Manage the one plugin-owned local Felix deployment")
    local_actions = local.add_subparsers(dest="action", required=True)
    for action, help_text in (
        ("setup", "Prepare the local deployment and pull the Setup image"),
        ("upgrade", "Verify, back up, replace, and health-check the local deployment"),
    ):
        command = local_actions.add_parser(action, help=help_text)
        command.add_argument("--version", help="Explicit stable Felix version, such as 0.9.0")
        command.add_argument("--digest", help="Explicit multi-architecture sha256 image digest")
        command.add_argument("--accept-drift", action="store_true",
                             help="Explicitly approve replacing a modified Compose file that differs from the template")
    local_actions.add_parser("start", help="Start and health-check the prepared local deployment after Setup")
    local_actions.add_parser("status", help="Inspect the single local deployment without revealing secrets")
    local_actions.add_parser("backup", help="Create a verified backup of .env and deployment metadata")
    local_actions.add_parser("rollback", help="Restore the latest backup and health-check the restored deployment")
    migrate = local_actions.add_parser("migrate", help="Move one existing local Felix deployment to the standard path")
    migrate.add_argument("--from", dest="source", required=True, help="Existing local Felix installation directory")
    migrate.add_argument("--version", help="Optional explicit Felix version after migration")
    migrate.add_argument("--digest", help="Optional explicit multi-architecture sha256 image digest")
    migrate.add_argument("--accept-drift", action="store_true",
                         help="Explicitly approve replacing a modified Compose file that differs from the template")
    return result


def read_file(path, *, as_json=False):
    if path is None:
        return None
    if path == "-":
        text = sys.stdin.read(16 * 1024 * 1024 + 1)
    else:
        with Path(path).open(encoding="utf-8") as stream:
            text = stream.read(16 * 1024 * 1024 + 1)
    if len(text) > 16 * 1024 * 1024:
        raise FelixError("Input file exceeds 16 MiB.")
    return json.loads(text) if as_json else text





def _detected_client(requested="auto"):
    if requested and requested != "auto":
        return requested
    client = detect_host()
    if not client:
        raise FelixError("Could not detect the current harness from the environment. "
                         "Specify --client codex, --client opencode, or --client claude.")
    return client


def run(args, connections, saved_connection=None):
    if args.command == "local":
        from local_deployment import LocalDeployment
        deployment = LocalDeployment()
        if args.action == "setup":
            return deployment.setup(version=args.version, digest=args.digest, accept_drift=args.accept_drift)
        if args.action == "start":
            return deployment.start()
        if args.action == "status":
            return deployment.status()
        if args.action == "backup":
            return deployment.backup()
        if args.action == "upgrade":
            return deployment.upgrade(version=args.version, digest=args.digest, accept_drift=args.accept_drift)
        if args.action == "rollback":
            return deployment.rollback()
        if args.action == "migrate":
            return deployment.migrate(Path(args.source), version=args.version, digest=args.digest,
                                      accept_drift=args.accept_drift)
        raise FelixError("Unknown local action.")
    if args.command == "operations":
        return {name: {"method": op.method,
                       "path": ("/anthropic/v1" if op.mount == "anthropic" else "/v1") + op.path,
                       "kind": op.kind} for name, op in OPERATIONS.items()}
    if args.command == "connections" and args.action == "list":
        return {"connections": connections.list(), "note": "Saved verification is historical; use status --check for current access."}
    if args.command == "setup-client":
        from unified_setup import setup_web
        return setup_web(connections, args.client_connection or args.connection, client=args.client, model_name=args.model_name,
                         auth_mode=args.auth_mode, transport=args.transport, config=args.config)
    if args.command == "setup-claude":
        if args.reuse_saved_key:
            if not args.connection:
                raise FelixError("--reuse-saved-key requires an explicit --connection NAME.")
            from claude_setup import configure
            return configure(connections, args.connection)
        from unified_setup import setup_web
        return setup_web(connections, args.connection, client="claude")
    if args.command == "setup-claude-desktop":
        if args.reuse_saved_key:
            if not args.connection:
                raise FelixError("--reuse-saved-key requires an explicit --connection NAME.")
            from claude_setup import configure_desktop
            return configure_desktop(connections, args.connection)
        from unified_setup import setup_web
        return setup_web(connections, args.connection, client="claude-desktop")
    if args.command == "claude-status":
        from claude_setup import status
        return status(args.connection)
    if args.command == "claude-desktop-status":
        from claude_setup import desktop_status
        return desktop_status(args.connection)
    if args.command == "claude-desktop-values":
        if not args.connection:
            raise FelixError("Choose an explicit --connection NAME.")
        from claude_setup import desktop_values
        value = saved_connection if saved_connection is not None else connections.load(args.connection)
        return {"connection": args.connection, **desktop_values(value)}
    if args.command == "revert-claude":
        if not args.connection:
            raise FelixError("Choose an explicit --connection NAME.")
        from claude_setup import revert
        return revert(connections, args.connection)
    if args.command == "revert-claude-desktop":
        if not args.connection:
            raise FelixError("Choose an explicit --connection NAME.")
        from claude_setup import revert_desktop
        return revert_desktop(connections, args.connection)
    if args.command == "setup-detected":
        client = _detected_client(args.client)
        if args.reuse_saved_key and not args.connection:
            raise FelixError("--reuse-saved-key requires an explicit --connection NAME.")
        if client == "claude":
            if args.reuse_saved_key:
                from claude_setup import configure
                return configure(connections, args.connection)
            from unified_setup import setup_web
            return setup_web(connections, args.connection, client="claude")
        if client == "codex":
            if args.reuse_saved_key:
                from codex_setup import configure
                return configure(connections, args.connection, args.auth_mode, args.transport, args.model_name)
            from unified_setup import setup_web
            return setup_web(connections, args.connection, client="codex", auth_mode=args.auth_mode,
                             transport=args.transport, model_name=args.model_name)
        if args.reuse_saved_key:
            from opencode_setup import configure
            return configure(connections, args.connection, args.config, args.transport, args.model_name)
        from unified_setup import setup_web
        return setup_web(connections, args.connection, client="opencode", config=args.config,
                         transport=args.transport, model_name=args.model_name)
    if args.command == "revert-detected":
        client = _detected_client(args.client)
        if not args.connection:
            raise FelixError("Choose an explicit --connection NAME.")
        if client == "claude":
            from claude_setup import revert
            return revert(connections, args.connection)
        if client == "codex":
            from codex_setup import revert
            return revert(connections, args.connection)
        from opencode_setup import revert
        return revert(connections, args.connection, args.config)
    if args.command == "opencode-status":
        from opencode_setup import status
        return status(args.connection, args.config)
    if args.command == "setup-opencode":
        from opencode_setup import configure
        if args.reuse_saved_key:
            if not args.connection:
                raise FelixError("--reuse-saved-key requires an explicit --connection NAME.")
            return configure(connections, args.connection, args.config, args.transport, args.model_name)
        from unified_setup import setup_web
        return setup_web(connections, args.connection, client="opencode", config=args.config,
                         transport=args.transport, model_name=args.model_name)
    if args.command == "install-env":
        if not args.connection:
            raise FelixError("Choose an explicit --connection NAME.")
        from opencode_setup import install_environment
        return install_environment(connections, args.connection)
    if args.command in {"revert-opencode", "run-opencode"}:
        if not args.connection:
            raise FelixError("Choose an explicit --connection NAME.")
        from opencode_setup import revert, launch
        if args.command == "revert-opencode":
            return revert(connections, args.connection, args.config)
        return launch(connections, args.connection, args.config, args.arguments, args.executable)
    if args.command == "codex-status":
        from codex_setup import status
        return status(args.connection)
    if args.command == "setup-codex":
        from codex_setup import configure
        if args.reuse_saved_key:
            if not args.connection:
                raise FelixError("--reuse-saved-key requires an explicit --connection NAME.")
            return configure(connections, args.connection, args.auth_mode, args.transport, args.model_name)
        from unified_setup import setup_web
        return setup_web(connections, args.connection, client="codex", auth_mode=args.auth_mode,
                         transport=args.transport, model_name=args.model_name)
    if args.command == "connections" and args.action == "add":
        from local_setup import run_setup
        return run_setup()
    if not args.connection:
        raise FelixError("Every connection operation requires an explicit --connection NAME before the command.")
    profile_name(args.connection)
    if args.command == "revert-codex":
        from codex_setup import revert
        return revert(connections, args.connection)
    if args.command == "connections":
        if args.action == "setup":
            from local_setup import run_setup
            return run_setup(args.connection)
        if args.action == "forget":
            return connections.forget(args.connection)
        value = saved_connection if saved_connection is not None else connections.load(args.connection)
        result = {"connection": args.connection, "base_url": value["base_url"], "configured": True, "storage": "native"}
        if args.check:
            result["agent"] = Client(value).request("agents.get", params={"agent_id": "agent_felix"})
            result["access_verified_now"] = True
        return result
    client = Client(saved_connection if saved_connection is not None else connections.load(args.connection))
    if args.command == "api":
        params = {field: getattr(args, field) for field in ["agent_id", "session_id", "turn_id", "subagent_id", "file_id", "environment_id", "artifact_id", "response_id"]}
        query = []
        for pair in args.query:
            if "=" not in pair:
                raise FelixError("Each --query must have KEY=VALUE format.")
            query.append(tuple(pair.split("=", 1)))
        body = read_file(args.body_file, as_json=True)
        if args.all:
            if not (args.operation.endswith(".list") or args.operation in {"turns.items", "subagents.items", "subagents.turns", "subagents.turn-items"}):
                raise FelixError("--all is supported only for paginated list operations.")
            if any([body is not None, args.file, args.output, args.idempotency_key]):
                raise FelixError("List pagination cannot include a body, upload, output, or idempotency key.")
            return {"connection": args.connection, "data": client.pages(args.operation, params=params, query=query)}
        response = client.request(args.operation, params=params, query=query, body=body,
                                  idempotency_key=args.idempotency_key, upload=args.file, purpose=args.purpose,
                                  expires_after=args.expires_after, output=args.output, seconds=args.seconds,
                                  anthropic_version=args.anthropic_version, anthropic_beta=args.anthropic_beta)
        result = {"connection": args.connection, "result": response}
        if isinstance(response, dict) and "events" in response and is_durable_stream(args.operation):
            session_ids = {e.get("session_id") or (e["session"].get("id") if isinstance(e.get("session"), dict) else None)
                           for e in response["events"] if isinstance(e, dict)}
            if args.session_id:
                session_ids.add(args.session_id)
            session_ids.discard(None)
            # SSE is advisory. Reconcile persisted state after every bounded subscription.
            result["durable"] = [{"session": client.request("sessions.get", params={"session_id": sid}),
                                   "turns": client.pages("turns.list", params={"session_id": sid}, query=[("limit", "100")])}
                                  for sid in sorted(session_ids)]
        return result
    workflows = Sessions(client, connections.home, args.connection)
    if not 0 <= args.wait_seconds <= 300:
        raise FelixError("Wait duration must be between 0 and 300 seconds.")
    if args.action in {"start", "send"}:
        if args.input_file is None and args.messages_file is None:
            raise FelixError("Provide --input-file or --messages-file.")
        value = read_file(args.messages_file, as_json=True) if args.messages_file else read_file(args.input_file)
        if args.action == "start":
            if args.idempotency_key or args.retry_uncertain:
                raise FelixError("Session creation has no idempotency guarantee. Message keys apply only to sessions send.")
            return workflows.start(value, args.wait_seconds, read_file(args.metadata_file, as_json=True))
        if not args.session_id:
            raise FelixError("sessions send requires --session-id.")
        if args.retry_uncertain and not args.idempotency_key:
            raise FelixError("--retry-uncertain requires the original --idempotency-key.")
        return workflows.send(args.session_id, value, args.wait_seconds, args.idempotency_key, args.retry_uncertain)
    if not args.session_id:
        raise FelixError("Provide --session-id.")
    if args.action == "wait":
        if not args.turn_id:
            raise FelixError("sessions wait requires an explicit --turn-id.")
        return {"connection": args.connection, **workflows.wait(args.session_id, args.turn_id, args.wait_seconds)}
    client.request("events.send", params={"session_id": args.session_id}, body={"events": [{"type": "agent.session.input.cancel"}]})
    result = {"connection": args.connection, "session_id": args.session_id, "cancel_admitted": True,
              "note": "Cancellation targets active work, not an arbitrary turn. Queued input may survive."}
    if args.turn_id:
        result["observed_turn"] = workflows.wait(args.session_id, args.turn_id, args.wait_seconds)
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    connections = Connections()
    key = None
    saved_connection = None
    try:
        detected_client = None
        if args.command in {"setup-detected", "revert-detected"}:
            try:
                detected_client = _detected_client(args.client)
            except FelixError:
                detected_client = None
        codex_command = args.command in {"setup-client", "setup-codex", "codex-status", "revert-codex"} or detected_client == "codex"
        local_command = args.command == "local" or args.command in {"operations", "setup-client", "codex-status", "setup-codex", "opencode-status", "setup-opencode", "install-env", "run-opencode", "revert-opencode", "setup-claude", "claude-status", "revert-claude", "setup-claude-desktop", "claude-desktop-status", "revert-claude-desktop", "setup-detected", "revert-detected"} or (args.command == "connections" and args.action in {"add", "list"})
        if not local_command and not args.connection:
            raise FelixError("Every connection operation requires an explicit --connection NAME before the command.")
        if args.connection and args.command != "setup-client":
            profile_name(args.connection)
        if args.command in {"setup-codex", "setup-opencode", "setup-claude", "setup-claude-desktop"} and args.reuse_saved_key and not args.connection:
            raise FelixError("--reuse-saved-key requires an explicit --connection NAME.")
        # Reuse this plugin's isolated dependency runtime without changing host Python.
        python = state_dir() / "runtime" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if args.command != "local" and (importlib.util.find_spec("keyring") is None or (codex_command and importlib.util.find_spec("tomlkit") is None)):
            if args.command in {"setup-client", "setup-codex", "setup-opencode", "setup-claude", "setup-claude-desktop", "setup-detected"} or (args.command == "connections" and args.action in {"add", "setup"}):
                python = credential_runtime()
            if python.exists() and Path(sys.prefix).resolve() != python.parent.parent.resolve():
                os.execv(str(python), [str(python), str(Path(__file__).resolve()), *(argv if argv is not None else sys.argv[1:])])
        if args.connection and not local_command and not codex_command and not (args.command == "connections" and args.action in {"setup", "forget"}):
            saved_connection = connections.load(args.connection)
            key = saved_connection["api_key"]
        value = run(args, connections, saved_connection)
        # Lossless JSON even when Windows redirects stdout through a legacy codepage.
        rendered = json.dumps(redact(value, key), ensure_ascii=True)
        print(rendered)
        return value.get("exit_code", 0) if args.command == "run-opencode" else 0
    except FelixError as error:
        value = {"error": str(error), "connection": args.connection, **error.details}
    except (OSError, ValueError, KeyError, TypeError):
        value = {"error": "Local input, saved state, or response is invalid. Check files and connection; inspect Felix state before repeating a write.", "connection": args.connection}
    rendered = json.dumps(redact(value, key), ensure_ascii=True)
    print(rendered)
    return 1


def redact(value, key):
    if isinstance(value, str):
        return value.replace(key, "[REDACTED]") if key else value
    if isinstance(value, dict):
        return {redact(k, key): redact(v, key) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v, key) for v in value]
    return value


if __name__ == "__main__":
    sys.exit(main())
