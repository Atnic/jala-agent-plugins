"""Temporary loopback form: verify an API Contact key, then save in the OS store."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac
import base64
import html
import json
from pathlib import Path
import secrets
import sys
import threading
import time
import webbrowser

from client import Client
from runtime import Connections, FelixError, normalize_url, profile_name


def setup_server(name=None, *, connections=None, verify=None, lifetime=900,
                 process=None, form_path=None, replacements=None):
    name = profile_name(name) if name else None
    connections = connections or Connections()
    token, nonce = secrets.token_urlsafe(32), secrets.token_urlsafe(20)
    path = form_path or (Path(__file__).parents[1] / "assets/connection-setup.html")
    content = path.read_text(encoding="utf-8")
    if "__SETUP_CSS__" in content:
        stylesheet = Path(__file__).parents[1] / "assets/setup.css"
        font = base64.b64encode((stylesheet.parent / "fonts/geist-latin-wght-normal.woff2").read_bytes()).decode("ascii")
        content = content.replace("__SETUP_CSS__", stylesheet.read_text(encoding="utf-8").replace("__GEIST_FONT__", font))
        content = content.replace("__SETUP_THEME__", (stylesheet.parent / "setup-theme.js").read_text(encoding="utf-8"))
    content = content.replace("__NONCE__", nonce).replace("__CONNECTION__", html.escape(name or "", quote=True))
    default_replacements = {
        "__NAME_READONLY__": "readonly" if name else "",
        "__PAGE_TITLE__": "Update Felix connection" if name else "Add Felix connection",
        "__BUTTON_LABEL__": "Save changes" if name else "Add connection",
        "__SUCCESS_TITLE__": "Connection updated" if name else "Connection added",
    }
    for key, value in {**default_replacements, **(replacements or {})}.items():
        content = content.replace(key, value)
    content = content.encode()
    lock = threading.Lock()

    def check(connection):
        Client(connection).request("agents.get", params={"agent_id": "agent_felix"})

    verify = verify or check

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(5)
            super().setup()

        def log_message(self, *_args):
            pass

        def respond(self, status, value, *, document=False):
            body = content if document else json.dumps(value).encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8" if document else "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; font-src data:; connect-src 'self'; form-action 'none'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass

        def valid_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def expired(self):
            return self.server.completed or time.monotonic() >= self.server.deadline

        def do_GET(self):
            if not self.valid_host() or self.path != "/":
                self.respond(404, {"error": "Not found."})
            elif self.expired():
                self.respond(410, {"error": "Setup ended. Run connections setup again."})
            else:
                self.respond(200, {}, document=True)

        def do_POST(self):
            origin = f"http://127.0.0.1:{self.server.server_port}"
            supplied = self.headers.get("X-Setup-Token", "")
            if (not self.valid_host() or self.path != "/api/setup" or self.headers.get("Origin") != origin
                    or not hmac.compare_digest(supplied.encode(), token.encode())):
                self.respond(403, {"error": "Invalid local setup session. Reopen the setup form."})
                return
            if self.headers.get("Content-Type") != "application/json":
                self.respond(415, {"error": "Expected JSON from the local setup form."})
                return
            if not lock.acquire(blocking=False):
                self.respond(409, {"error": "Connection verification is already running."})
                return
            try:
                if self.expired():
                    self.respond(410, {"error": "Setup ended. Run connections setup again."})
                    return
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 16384:
                    raise FelixError("Setup request is empty or too large.")
                payload = json.loads(self.rfile.read(length))
                if process is not None:
                    self.server.result = process(payload)
                    self.server.completed = True
                    self.respond(200, {"ok": True, **self.server.result})
                    return
                if not isinstance(payload, dict) or set(payload) != {"name", "base_url", "api_key"}:
                    raise FelixError("Provide a connection name, instance URL and API Contact key.")
                selected_name = profile_name(payload["name"])
                if name is not None and selected_name != name:
                    raise FelixError("The connection name cannot be changed while updating a saved connection.")
                if name is None and any(item["name"] == selected_name for item in connections.list()):
                    raise FelixError("That connection name already exists. Choose another name or update the saved connection.")
                key = payload["api_key"]
                if not isinstance(key, str) or not 8 <= len(key) <= 4096 or not all(33 <= ord(c) <= 126 for c in key):
                    raise FelixError("Enter the Felix API key generated for an API Contact.")
                connection = {"base_url": normalize_url(payload["base_url"]), "api_key": key}
                verify(connection)
                public = connections.save(selected_name, connection["base_url"], key)
                self.server.result = {"connection": selected_name, "base_url": public["base_url"], "verified": True, "storage": "native"}
                self.server.completed = True
                self.respond(200, {"ok": True, **self.server.result})
            except FelixError as error:
                self.respond(400, {"error": str(error)})
            except (ValueError, UnicodeError, OSError):
                self.respond(400, {"error": "Setup could not be saved. Check the form and local credential-store access."})
            except Exception:
                self.respond(500, {"error": "Connection setup failed. Check Felix and OS credential-store access."})
            finally:
                lock.release()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    server.timeout = 0.25
    server.completed = False
    server.result = None
    server.deadline = time.monotonic() + lifetime
    server.setup_url = f"http://127.0.0.1:{server.server_port}/#session={token}"
    return server


def run_setup(name=None):
    return run_form(setup_server(name), label="Felix connection setup")


def run_form(server, *, label):
    with server:
        print("Local " + label + ": " + server.setup_url, file=sys.stderr, flush=True)
        if not webbrowser.open(server.setup_url):
            print("Open the local link above in your browser to continue.", file=sys.stderr, flush=True)
        while not server.completed and time.monotonic() < server.deadline:
            server.handle_request()
        if not server.completed:
            raise FelixError("Setup expired before saving. Run connections setup again.")
        return server.result
