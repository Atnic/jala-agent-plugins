import copy
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread
import unittest
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/jala-app/scripts"))
from jala_app import Client, Failure, http


class MemoryKeychain:
    def __init__(self):
        self.value = {}

    def read(self):
        return copy.deepcopy(self.value)

    def write(self, value):
        self.value = copy.deepcopy(value)


class MockService(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((self.path, payload))
        if self.path == "/start":
            self.respond(200, dict(device_code="mock-device", user_code="ABCD-EFGH",
                                   verification_uri="https://app.jala.tech/oauth/device",
                                   interval=5, expires_in=90))
        elif self.path == "/poll" and payload == {"device_code": "mock-device"}:
            if self.server.poll_errors:
                self.respond(400, {"error": self.server.poll_errors.pop(0)})
            else:
                self.tokens("first")
        elif self.path == "/refresh" and payload == {"refresh_token": "refresh-first"}:
            self.tokens("second")
        elif self.path == "/api/feeds":
            self.respond(503, {})
        else:
            self.respond(400, {"error": "invalid_grant"})

    def tokens(self, suffix):
        self.respond(200, dict(access_token="access-" + suffix, refresh_token="refresh-" + suffix,
                               token_type="Bearer", expires_in=60))

    def do_GET(self):
        self.server.calls.append((self.path, self.headers.get("Authorization")))
        if self.headers.get("Authorization") == "Bearer access-second":
            self.respond(200, {"data": [{"id": 42, "name": "Mock Farm"}]})
        else:
            self.respond(401, {})


class DeviceSignInTest(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), MockService)
        self.server.calls = []
        self.server.poll_errors = []
        thread = Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.now = 100
        self.store = MemoryKeychain()

    def client(self, origin="https://auth.example"):
        def transport(method, url, **kwargs):
            parsed = urlsplit(url)
            self.assertEqual(parsed.hostname, "app.jala.tech" if parsed.path.startswith("/api/") else "auth.example")
            suffix = "?" + parsed.query if parsed.query else ""
            return http(method, f"http://127.0.0.1:{self.server.server_port}{parsed.path}{suffix}", **kwargs)
        return Client(self.store, origin, transport, now=lambda: self.now)

    def approve(self):
        start = self.client().start()
        self.assertEqual(start["user_code"], "ABCD-EFGH")
        self.assertNotIn("device_code", start)
        self.now += 5
        self.assertEqual(self.client().poll(), {"status": "connected"})

    def test_device_sign_in_pending_slow_down_and_approval(self):
        self.server.poll_errors = ["authorization_pending", "slow_down"]
        self.client().start()
        self.assertEqual(self.client().poll()["retry_after"], 5)
        self.assertEqual(len(self.server.calls), 1)
        self.now += 5
        self.assertEqual(self.client().poll()["status"], "authorization_pending")
        self.now += 5
        self.assertEqual(self.client().poll(), {"status": "slow_down", "retry_after": 10})
        self.now += 10
        self.assertEqual(self.client().poll(), {"status": "connected"})
        self.assertNotIn("pending", self.store.value)
        self.assertEqual(self.store.value["tokens"]["access_token"], "access-first")

    def test_refresh_and_direct_rest_request(self):
        self.approve()
        self.now += 60
        response = self.client().request("GET", "/api/farms", [("per_page", "50")])
        self.assertEqual(response["data"][0]["id"], 42)
        self.assertEqual(self.server.calls[-2:], [
            ("/refresh", {"refresh_token": "refresh-first"}),
            ("/api/farms?per_page=50", "Bearer access-second"),
        ])
        self.assertEqual(self.store.value["tokens"]["refresh_token"], "refresh-second")

    def test_denial_clears_pending(self):
        self.client().start()
        self.now += 5
        self.server.poll_errors = ["access_denied"]
        with self.assertRaises(Failure) as error:
            self.client().poll()
        self.assertEqual(error.exception.result["error"], "access_denied")
        self.assertNotIn("pending", self.store.value)

    def test_expired_code_is_not_sent(self):
        self.client().start()
        self.now += 90
        with self.assertRaises(Failure) as error:
            self.client().poll()
        self.assertEqual(error.exception.result["error"], "expired_token")
        self.assertEqual(len(self.server.calls), 1)

    def test_write_with_server_error_is_not_retried(self):
        self.approve()
        with self.assertRaises(Failure) as error:
            self.client().request("POST", "/api/feeds", data=b'{"amount":25}')
        self.assertEqual(error.exception.result["error"], "write_outcome_unknown")
        self.assertEqual(self.server.calls[-1], ("/api/feeds", {"amount": 25}))
        self.assertEqual(len(self.server.calls), 3)

    def test_changed_origin_cannot_reuse_tokens(self):
        self.approve()
        with self.assertRaises(Failure) as error:
            self.client("https://other.example").token(force=True)
        self.assertEqual(error.exception.result["error"], "auth_origin_changed")
        self.assertEqual(len(self.server.calls), 2)
