"""Tableu Site: browser-session setup, verified reads, previews and explicit writes."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from tableu_auth import (ApiError, DEFAULT_SITE, MAX_IMPORT, forget, install_runtime,
                         list_sites, load_connection, parse_curl, public_connection, read_clipboard, site_location, site_name)
from tableu_client import Client, import_session, read_contracts, safe_output, validate_graphql
from tableu_content import data_query, download_flow, inspect_flow, list_resource, luid, numeric, write_private
from tableu_runs import run_flow, run_status
from tableu_sql import draft_for_flow, draft_summary, preview_sql, save_sql


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ApiError("Invalid arguments; use --help for this command.")


def read_text(path, maximum=16 * 1024 * 1024):
    try:
        if str(path) == "-":
            value = sys.stdin.read(maximum + 1)
        else:
            with Path(path).open(encoding="utf-8") as stream:
                value = stream.read(maximum + 1)
    except (OSError, UnicodeError):
        raise ApiError("Cannot read the UTF-8 input file.") from None
    if len(value) > maximum:
        raise ApiError("Input exceeds its size limit.")
    return value


def read_json(path):
    try:
        return json.loads(read_text(path))
    except ValueError:
        raise ApiError("Input must contain valid JSON.") from None


def parser():
    root = Parser(description=__doc__)
    root.add_argument("--site", help="Actual Tableau site content URL; required before every session/remote command")
    sub = root.add_subparsers(dest="command", required=True)
    sub.add_parser("install-runtime")
    sub.add_parser("import-session", help="Verify structured session capture from private JSON stdin")
    imp = sub.add_parser("import-curl", help="Parse one getSessionInfo cURL capture; never execute it")
    imp.add_argument("--clipboard", action="store_true")
    imp.add_argument("--site-url", default=DEFAULT_SITE)
    status = sub.add_parser("status")
    status.add_argument("--verify", action="store_true")
    p = sub.add_parser("sites", help="Manage saved sites by their actual content URLs")
    sites = p.add_subparsers(dest="site_action", required=True)
    sites.add_parser("list")
    sites.add_parser("remove", help="Remove only the --site session from local storage")
    p = sub.add_parser("contracts", help="Discover verified read requests locally; no session needed")
    p.add_argument("--match", default="", help="Case-insensitive path/RPC-name fragment")
    p.add_argument("--method", choices=("GET", "POST"))
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--limit", type=int, default=10)
    for name in ("projects", "flows"):
        p = sub.add_parser(name)
        p.add_argument("--limit", type=int, default=100)
        p.add_argument("--start", type=int, default=0)
        if name == "projects":
            p.add_argument("--top-level", action="store_true")
    for name in ("flow", "flow-outputs", "flow-inspect", "flow-download", "flow-status", "flow-run"):
        p = sub.add_parser(name)
        p.add_argument("--flow-id", required=True)
        if name == "flow-download":
            p.add_argument("--output", required=True, type=Path)
            p.add_argument("--overwrite", action="store_true")
        if name == "flow-status":
            p.add_argument("--run-id")
        if name == "flow-run":
            choice = p.add_mutually_exclusive_group(required=True)
            choice.add_argument("--output-step", action="append", dest="outputs")
            choice.add_argument("--all-outputs", action="store_true")
            p.add_argument("--execute", action="store_true", help="Submit the reviewed full run; default only plans")
            p.add_argument("--wait", action="store_true")
            p.add_argument("--timeout", type=int, default=120)
            p.add_argument("--interval", type=int, default=5)
    p = sub.add_parser("read", help="Read an allowlisted route; use {siteLuid} for the configured site")
    p.add_argument("path")
    p.add_argument("--method", choices=("GET", "POST"), default="GET")
    p.add_argument("--body", help="JSON file, or - for stdin")
    p = sub.add_parser("rpc", help="Call an allowlisted read RPC")
    p.add_argument("name")
    p.add_argument("--params", help="JSON params file, or - for stdin")
    p = sub.add_parser("metadata-query")
    p.add_argument("--body", required=True)
    for name in ("data-metadata", "data-query"):
        p = sub.add_parser(name)
        p.add_argument("--datasource-luid", required=True)
        if name == "data-query":
            p.add_argument("--query", required=True, help="VDS query JSON file, or - for stdin")
            p.add_argument("--limit", type=int, default=5)
    p = sub.add_parser("draft-for-flow", help="Resolve/open authoring draft context, without saving published content")
    p.add_argument("--flow-luid", required=True)
    p = sub.add_parser("draft-read")
    p.add_argument("--draft-luid", required=True)
    for name in ("sql-preview", "sql-save"):
        p = sub.add_parser(name)
        p.add_argument("--draft-luid", required=True)
        p.add_argument("--node-id", required=True)
        p.add_argument("--sql-file", required=True)
        if name == "sql-preview":
            p.add_argument("--limit", type=int, default=5)
            p.add_argument("--timeout", type=int, default=120)
            p.add_argument("--field-order", help="Optional captured fieldOrdering context as JSON")
        else:
            p.add_argument("--flow-id", required=True)
            p.add_argument("--expected-version")
            p.add_argument("--execute", action="store_true")
            p.add_argument("--publish", action="store_true")
            p.add_argument("--backup", type=Path)
    return root


def dispatch(args, client):
    command = args.command
    if command in ("projects", "flows"):
        return list_resource(client, "getProjects" if command == "projects" else "getFlows",
                             args.limit, args.start, getattr(args, "top_level", False))
    if command == "flow":
        return client.rpc("getFlow", {"id": numeric(args.flow_id)})
    if command == "flow-outputs":
        return client.rpc("getFlowOutputSteps", {"flowId": numeric(args.flow_id)})
    if command == "flow-status":
        return run_status(client, args.flow_id, args.run_id)
    if command == "flow-run":
        return run_flow(client, args.flow_id, args.outputs, all_outputs=args.all_outputs,
                        execute=args.execute, wait=args.wait, timeout=args.timeout, interval=args.interval)
    if command == "flow-inspect":
        return inspect_flow(client, args.flow_id)
    if command == "flow-download":
        flow, raw = download_flow(client, args.flow_id)
        return {"flow_id": flow["id"], **write_private(args.output, raw, args.overwrite)}
    if command == "read":
        return client.read(args.method, args.path, read_json(args.body) if args.body else None)
    if command == "rpc":
        params = read_json(args.params) if args.params else {}
        return client.read("POST", "/vizportal/api/web/v1/" + args.name, {"method": args.name, "params": params})
    if command == "metadata-query":
        body = read_json(args.body)
        validate_graphql(body)
        return client.request("POST", "/api/metadata/graphql", body)
    if command == "data-metadata":
        return client.request("POST", "/api/v1/vizql-data-service/read-metadata", {
            "datasource": {"datasourceLuid": luid(args.datasource_luid)}})
    if command == "data-query":
        return data_query(client, args.datasource_luid, read_json(args.query), args.limit)
    if command == "draft-for-flow":
        return draft_for_flow(client, args.flow_luid)
    if command == "draft-read":
        return draft_summary(client, args.draft_luid)
    if command == "sql-preview":
        return preview_sql(client, args.draft_luid, args.node_id, read_text(args.sql_file, 1024 * 1024),
                           args.limit, read_json(args.field_order) if args.field_order else None, args.timeout)
    if command == "sql-save":
        return save_sql(client, args.flow_id, args.draft_luid, args.node_id,
                        read_text(args.sql_file, 1024 * 1024), execute=args.execute, publish=args.publish,
                        backup=args.backup, expected_version=args.expected_version)
    raise ApiError("Unsupported command.")


def main(argv=None):
    connection = None
    try:
        args = parser().parse_args(argv)
        local = args.command in ("install-runtime", "contracts") or args.command == "sites" and args.site_action == "list"
        selected_site = site_name(args.site) if args.site is not None or not local else None
        if args.command == "install-runtime":
            result = install_runtime()
        elif args.command == "import-session":
            raw = read_text("-", MAX_IMPORT)
            try:
                value = json.loads(raw)
            except ValueError:
                raise ApiError("Session import must be JSON on private stdin.") from None
            result = import_session(value, selected_site)
        elif args.command == "import-curl":
            if site_location(args.site_url)[1] != selected_site:
                raise ApiError("--site and --site-url must identify the same actual site.", "site_mismatch")
            source = read_clipboard() if args.clipboard else read_text("-", MAX_IMPORT)
            result = import_session(parse_curl(source, args.site_url), selected_site)
        elif args.command == "sites":
            result = list_sites() if args.site_action == "list" else forget(selected_site)
        elif args.command == "contracts":
            result = read_contracts(args.match, args.method, args.start, args.limit)
        else:
            connection = load_connection(selected_site)
            client = Client(connection)
            if args.command == "status":
                result = {"configured": True, "storage": "native", **public_connection(connection)}
                if args.verify:
                    client.verify_site()
                    result["verified"] = True
            else:
                client.verify_site()
                result = dispatch(args, client)
        print(json.dumps(safe_output(result, connection), ensure_ascii=False))
        if isinstance(result, dict) and (result.get("observed_status") in ("FAILED", "CANCELLED", "CANCELED")
                or result.get("published_query_matches") is False
                or args.command == "sql-preview" and (result.get("status") != "Finished"
                    or any((result.get("errors") or {}).values()))):
            return 2
        return 0
    except ApiError as error:
        print(json.dumps(error.as_dict(), ensure_ascii=False), file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        print(json.dumps({"error": "Unexpected local/response shape. Verify input and server state before retrying an action.",
                          "kind": "unexpected_error"}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
