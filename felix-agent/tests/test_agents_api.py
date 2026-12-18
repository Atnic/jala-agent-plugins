"""Run: python3 -m unittest discover -s felix-agent/tests -v

Set FELIX_SOURCE_ROOT to a Felix source checkout with installed Node dependencies
to additionally test against its real HTTP server and engine with a fake Harness.
"""

import base64
from contextlib import contextmanager
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from client import Client, OPERATIONS, resource_path
from local_setup import setup_server
from manage import main, parser, run
from runtime import Connections, FelixError, normalize_url
from sessions import Sessions

TEST_KEY = "felix_test_only_not_a_real_credential"


class MemorySecrets:
    def __init__(self):
        self.values = {}

    def get_password(self, service, account):
        return self.values.get((service, account))

    def set_password(self, service, account, value):
        self.values[service, account] = value

    def delete_password(self, service, account):
        del self.values[service, account]


class StateCase(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.home = Path(self.temporary.name)
        self.secrets = MemorySecrets()
        self.store = Connections(self.home, self.secrets)


class LocalState(StateCase):
    def test_cli_redacts_keys_even_inside_json_strings_and_keys(self):
        key = TEST_KEY + '"quoted'
        self.store.save("test", "http://localhost:1", key)
        output = io.StringIO()
        with patch("manage.Connections", return_value=self.store), patch("manage.importlib.util.find_spec", return_value=object()), \
                patch("manage.Client.request", return_value={"text": "echo " + key, key: "secret"}), patch("sys.stdout", output):
            status = main(["--connection", "test", "api", "agents.list"])
        self.assertEqual(status, 0)
        self.assertNotIn(key, json.dumps(json.loads(output.getvalue())))
        self.assertEqual(json.loads(output.getvalue())["result"]["text"], "echo [REDACTED]")

    def test_profiles_keep_keys_out_of_files_and_listings(self):
        self.store.save("local", "http://localhost:3000", TEST_KEY)
        self.store.save("remote", "https://felix.example.com/", TEST_KEY + "_remote")
        self.assertEqual([c["name"] for c in self.store.list()], ["local", "remote"])
        self.assertEqual(self.store.load("local")["api_key"], TEST_KEY)
        for path in self.home.rglob("*.json"):
            self.assertNotIn(TEST_KEY, path.read_text())
        self.assertNotIn(TEST_KEY, json.dumps(self.store.list()))
        self.assertFalse(self.store.forget("local")["remote_key_revoked"])
        self.assertEqual(len(self.store.list()), 1)
        self.assertEqual(self.store.load("remote")["api_key"], TEST_KEY + "_remote")

    def test_failed_save_restores_existing_credential(self):
        self.store.save("test", "https://one.example", TEST_KEY)
        with patch("runtime.write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.store.save("test", "https://two.example", TEST_KEY + "new")
        self.assertEqual(self.store.load("test")["base_url"], "https://one.example/v1")

    def test_url_binding_detects_modified_public_profile(self):
        self.store.save("test", "https://one.example", TEST_KEY)
        path = self.store.path("test")
        value = json.loads(path.read_text())
        value["base_url"] = "https://other.example/v1"
        path.write_text(json.dumps(value))
        with self.assertRaises(FelixError):
            self.store.load("test")

    def test_explicit_connection_required(self):
        with self.assertRaises(FelixError):
            run(parser().parse_args(["api", "agents.list"]), self.store)

    def test_base_url_security_and_mount_prefix(self):
        self.assertEqual(normalize_url("https://EXAMPLE.com/felix/"), "https://example.com/felix/v1")
        self.assertEqual(normalize_url("http://[::1]:3000/v1/"), "http://[::1]:3000/v1")
        for value in ["http://remote.example", "https://key@example.com", "https://x/?key=a", "https://x/#token", "https://x/../v1", "https://x/%2e%2e", "https://x\n", "ftp://x"]:
            with self.subTest(value=value), self.assertRaises(FelixError):
                normalize_url(value)

    def test_resource_ids_cannot_inject_paths(self):
        for value in ["../api/contacts", "x?token=y", "x/../../api", "x%2fy"]:
            with self.assertRaises(FelixError):
                resource_path(OPERATIONS["sessions.get"], {"session_id": value})


@contextmanager
def serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


class TransportTests(StateCase):
    def client(self, server):
        return Client({"base_url": f"http://127.0.0.1:{server.server_port}/mounted/v1", "api_key": TEST_KEY, "revision": "test"})

    def test_redirect_never_forwards_credentials(self):
        calls = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_GET(self):
                calls.append(self.path)
                self.send_response(302)
                self.send_header("Location", "/stolen")
                self.end_headers()
        with serve(Handler) as server, self.assertRaises(FelixError) as caught:
            self.client(server).request("agents.list")
        self.assertEqual(caught.exception.details["status"], 302)
        self.assertEqual(calls, ["/mounted/v1/agents"])

    def test_failed_post_is_never_automatically_retried(self):
        calls = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_POST(self):
                calls.append(self.path)
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                payload = json.dumps({"error": {"code": "internal_error", "message": TEST_KEY}}).encode()
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        with serve(Handler) as server, self.assertRaises(FelixError) as caught:
            self.client(server).request("sessions.create", body={"input": "test"})
        self.assertTrue(caught.exception.details["mutation_may_have_been_admitted"])
        self.assertEqual(caught.exception.details["code"], "internal_error")
        self.assertNotIn(TEST_KEY, str(caught.exception) + json.dumps(caught.exception.details))
        self.assertEqual(len(calls), 1)

    def test_request_auth_mount_and_query_encoding(self):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_GET(self):
                received.append((self.path, self.headers.get("Authorization")))
                body = b'{"data":[],"has_more":false}'
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        with serve(Handler) as server:
            self.client(server).request("sessions.list", query=[("metadata[project]", "a&b")])
        self.assertEqual(received, [("/mounted/v1/agents/sessions?metadata%5Bproject%5D=a%26b", "Bearer " + TEST_KEY)])

    def test_sse_timeout_does_not_cancel_work(self):
        calls = []
        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *_args): pass
            def do_GET(self):
                calls.append(self.path)
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b'data: {"type":"agent.session.in_progress"}\n\n')
                self.wfile.flush()
                time.sleep(.15)
        with serve(Handler) as server:
            started = time.monotonic()
            result = self.client(server).request("events.stream", params={"session_id": "session_test"}, seconds=.05)
            self.assertLess(time.monotonic() - started, .5)
        self.assertFalse(result["execution_cancelled"])
        self.assertEqual(len(result["events"]), 1)
        self.assertEqual(len(calls), 1)

    def test_download_is_explicit_binary_and_exclusive(self):
        body = b"\x00\xffbinary\r\n"
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Content-Disposition", 'attachment; filename="../../other"')
                self.end_headers()
                self.wfile.write(body)
        destination = self.home / "download.bin"
        with serve(Handler) as server:
            result = self.client(server).request("files.download", params={"file_id": "file_test"}, output=destination)
            self.assertEqual(result["bytes"], len(body))
            with self.assertRaises(FelixError):
                self.client(server).request("files.download", params={"file_id": "file_test"}, output=destination)
        self.assertEqual(destination.read_bytes(), body)
        self.assertFalse((self.home.parent / "other").exists())

    def test_cancel_rejects_idempotency_key_before_network(self):
        with self.assertRaises(FelixError):
            Client({"base_url": "http://localhost:1", "api_key": TEST_KEY}).request("events.send", params={"session_id": "session_test"},
                body={"events": [{"type": "agent.session.input.cancel"}]}, idempotency_key="not-for-cancel")

    def test_environment_pagination_uses_inclusive_next_token(self):
        client = Client({"base_url": "http://localhost:1", "api_key": TEST_KEY})
        calls = []
        def request(_name, **kwargs):
            calls.append(kwargs["query"])
            return {"data": [{"path": "/workspace/a" if len(calls) == 1 else "/workspace/b"}],
                    "has_more": len(calls) == 1, "next": "file_b" if len(calls) == 1 else None}
        client.request = request
        self.assertEqual(len(client.pages("environment-files.list", query=[("limit", "1")])), 2)
        self.assertIn(("page", "file_b"), calls[1])
        self.assertFalse(any(k == "after" for k, _ in calls[1]))

    def test_before_all_rejected_instead_of_crossing_the_boundary(self):
        with self.assertRaises(FelixError):
            Client({"base_url": "http://localhost:1", "api_key": TEST_KEY}).pages("turns.list", query=[("before", "turn_before")])


class InferenceTransportTests(StateCase):
    """Messages and Responses operations ride the same bounded transport."""

    def client(self, server):
        return Client({"base_url": f"http://127.0.0.1:{server.server_port}/mounted/v1", "api_key": TEST_KEY, "revision": "test"})

    def test_catalog_includes_messages_and_responses_operations(self):
        expectations = {
            "messages.create": ("POST", "/messages"),
            "messages.create-stream": ("POST", "/messages"),
            "messages.count_tokens": ("POST", "/messages/count_tokens"),
            "responses.create": ("POST", "/responses"),
            "responses.create-stream": ("POST", "/responses"),
            "responses.get": ("GET", "/responses/{response_id}"),
            "responses.cancel": ("POST", "/responses/{response_id}/cancel"),
            "responses.delete": ("DELETE", "/responses/{response_id}"),
            "anthropic.models.list": ("GET", "/models"),
            "anthropic.messages.create": ("POST", "/messages"),
            "anthropic.messages.create-stream": ("POST", "/messages"),
            "anthropic.count_tokens": ("POST", "/messages/count_tokens"),
        }
        for name, (method, path) in expectations.items():
            with self.subTest(name=name):
                self.assertIn(name, OPERATIONS)
                self.assertEqual((OPERATIONS[name].method, OPERATIONS[name].path), (method, path))
        for name in ("anthropic.models.list", "anthropic.messages.create",
                     "anthropic.messages.create-stream", "anthropic.count_tokens"):
            self.assertEqual(OPERATIONS[name].mount, "anthropic")

    def test_anthropic_mount_resolves_against_connection_root(self):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_GET(self):
                received.append((self.path, self.headers.get("Authorization")))
                payload = b'{"object":"list","data":[{"id":"claude-felix","type":"model"}]}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        with serve(Handler) as server:
            result = self.client(server).request("anthropic.models.list")
        self.assertEqual(result["data"][0]["id"], "claude-felix")
        self.assertEqual(received, [("/mounted/anthropic/v1/models", "Bearer " + TEST_KEY)])

    def test_messages_create_sends_bearer_body_and_returns_message(self):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                received.append((self.path, self.headers.get("Authorization"), json.loads(raw)))
                payload = json.dumps({"id": "msg_1", "type": "message", "role": "assistant", "model": "m1",
                                      "content": [{"type": "text", "text": "hi"}], "stop_reason": "end_turn"}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        body = {"model": "m1", "max_tokens": 16, "messages": [{"role": "user", "content": "hi"}]}
        with serve(Handler) as server:
            result = self.client(server).request("messages.create", body=body)
        self.assertEqual(result["id"], "msg_1")
        self.assertEqual(received, [("/mounted/v1/messages", "Bearer " + TEST_KEY, body)])

    def test_messages_stream_parses_event_lines_and_ping(self):
        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *_args): pass
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b'event: message_start\ndata: {"type":"message_start","message":{"id":"msg_1"}}\n\n')
                self.wfile.write(b'event: ping\ndata: {"type": "ping"}\n\n')
                self.wfile.write(b'event: content_block_delta\ndata: {"type":"content_block_delta","delta":{"type":"text_delta","text":"hi"}}\n\n')
                self.wfile.write(b'event: message_stop\ndata: {"type":"message_stop"}\n\n')
                self.wfile.flush()
                self.close_connection = True
        with serve(Handler) as server:
            result = self.client(server).request("messages.create-stream",
                                                 body={"model": "m1", "max_tokens": 16,
                                                       "messages": [{"role": "user", "content": "hi"}]})
        self.assertEqual([event["type"] for event in result["events"]],
                         ["message_start", "ping", "content_block_delta", "message_stop"])
        self.assertTrue(result["stream_ended"])
        self.assertNotIn("completion_requires_durable_turn", result)

    def test_count_tokens_400_surfaces_status_and_error_type(self):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                payload = b'{"type":"error","error":{"type":"invalid_request_error","message":"Token counting is unsupported"}}'
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        with serve(Handler) as server, self.assertRaises(FelixError) as caught:
            self.client(server).request("messages.count_tokens",
                                        body={"model": "m1", "messages": [{"role": "user", "content": "hi"}]})
        self.assertEqual(caught.exception.details["status"], 400)
        self.assertEqual(caught.exception.details["error_type"], "invalid_request_error")
        self.assertNotIn(TEST_KEY, str(caught.exception) + json.dumps(caught.exception.details))

    def test_failed_messages_post_is_never_automatically_retried(self):
        calls = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_POST(self):
                calls.append(self.path)
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                payload = b'{"type":"error","error":{"type":"api_error","message":"boom"}}'
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("x-should-retry", "false")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        with serve(Handler) as server, self.assertRaises(FelixError) as caught:
            self.client(server).request("messages.create",
                                        body={"model": "m1", "max_tokens": 16,
                                              "messages": [{"role": "user", "content": "hi"}]})
        self.assertEqual(len(calls), 1)
        self.assertTrue(caught.exception.details["mutation_may_have_been_admitted"])
        self.assertFalse(caught.exception.details["should_retry"])

    def test_idempotency_key_scoped_to_work_creating_operations(self):
        client = Client({"base_url": "http://localhost:1", "api_key": TEST_KEY})
        body = {"model": "m1", "max_tokens": 16, "messages": [{"role": "user", "content": "hi"}]}
        with self.assertRaises(FelixError):
            client.request("messages.count_tokens", body=body, idempotency_key="k1")
        with self.assertRaises(FelixError):
            client.request("responses.get", params={"response_id": "resp_1"}, idempotency_key="k1")
        with self.assertRaises(FelixError):
            client.request("messages.create", body=body, idempotency_key="bad key")

    def test_anthropic_headers_pass_through_and_reject_control_characters(self):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args): pass
            def do_POST(self):
                received.append((self.headers.get("anthropic-version"), self.headers.get("anthropic-beta"),
                                 self.headers.get("Idempotency-Key")))
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                payload = b'{"id":"msg_1","type":"message"}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        body = {"model": "m1", "max_tokens": 16, "messages": [{"role": "user", "content": "hi"}]}
        with serve(Handler) as server:
            self.client(server).request("messages.create", body=body, idempotency_key="key-1",
                                        anthropic_version="2023-06-01", anthropic_beta="files-api-2025-04-14")
        self.assertEqual(received, [("2023-06-01", "files-api-2025-04-14", "key-1")])
        with self.assertRaises(FelixError):
            Client({"base_url": "http://localhost:1", "api_key": TEST_KEY}).request(
                "messages.create", body=body, anthropic_version="2023-06-01\r\nX-Injected: 1")

    def test_manage_api_passes_response_id_and_anthropic_headers(self):
        self.store.save("test", "http://localhost:1", TEST_KEY)
        captured = {}
        def fake_request(_name, **kwargs):
            captured.update(kwargs)
            return {"id": "msg_1"}
        body = self.home / "body.json"
        body.write_text(json.dumps({"model": "m1", "max_tokens": 8, "messages": []}))
        with patch("manage.Client.request", side_effect=fake_request):
            result = run(parser().parse_args(
                ["--connection", "test", "api", "messages.create", "--body-file", str(body),
                 "--anthropic-version", "2023-06-01", "--anthropic-beta", "files-api-2025-04-14"]), self.store)
        self.assertEqual(result["result"]["id"], "msg_1")
        self.assertEqual(captured["anthropic_version"], "2023-06-01")
        self.assertEqual(captured["anthropic_beta"], "files-api-2025-04-14")
        captured.clear()
        with patch("manage.Client.request", side_effect=fake_request):
            run(parser().parse_args(["--connection", "test", "api", "responses.get", "--response-id", "resp_9"]), self.store)
        self.assertEqual(captured["params"]["response_id"], "resp_9")

    def test_manage_api_inference_stream_skips_agents_reconciliation(self):
        self.store.save("test", "http://localhost:1", TEST_KEY)
        body = self.home / "body.json"
        body.write_text(json.dumps({"input": "hi"}))
        stream_result = {"events": [{"type": "response.completed"}], "stream_ended": True, "stop_reason": "eof"}
        calls = []
        def fake_request(name, **_kwargs):
            calls.append(name)
            return stream_result
        with patch("manage.Client.request", side_effect=fake_request), patch("manage.Client.pages", return_value=[]):
            result = run(parser().parse_args(
                ["--connection", "test", "api", "responses.create-stream", "--body-file", str(body)]), self.store)
        self.assertNotIn("durable", result)
        self.assertEqual(calls, ["responses.create-stream"])

    def test_inference_sse_timeout_is_bounded_and_describes_deadline(self):
        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *_args): pass
            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b'event: ping\ndata: {"type":"ping"}\n\n')
                self.wfile.flush()
                time.sleep(.3)
        with serve(Handler) as server:
            started = time.monotonic()
            result = self.client(server).request("messages.create-stream", seconds=.05,
                                                 body={"model": "m1", "max_tokens": 8,
                                                       "messages": [{"role": "user", "content": "hi"}]})
            self.assertLess(time.monotonic() - started, .5)
        self.assertFalse(result["stream_ended"])
        self.assertEqual(result["stop_reason"], "deadline")
        self.assertEqual([event["type"] for event in result["events"]], ["ping"])

    def test_responses_paths_and_stream(self):
        received = []
        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *_args): pass
            def do_GET(self):
                received.append((self.path, self.headers.get("Authorization")))
                payload = b'{"id":"resp_1","object":"response","status":"completed","model":"felix"}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            def do_POST(self):
                received.append(self.path)
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b'data: {"type":"response.created","response":{"id":"resp_2"}}\n\n')
                self.wfile.write(b'data: {"type":"response.completed","response":{"id":"resp_2"}}\n\n')
                self.wfile.flush()
                self.close_connection = True
        with serve(Handler) as server:
            client = self.client(server)
            self.assertEqual(client.request("responses.get", params={"response_id": "resp_1"})["model"], "felix")
            streamed = client.request("responses.create-stream", body={"input": "hi"})
        self.assertEqual(received, [("/mounted/v1/responses/resp_1", "Bearer " + TEST_KEY), "/mounted/v1/responses"])
        self.assertEqual([event["type"] for event in streamed["events"]], ["response.created", "response.completed"])


class WorkflowTests(StateCase):
    def workflow(self, prior=None, new=None, status="completed"):
        class FakeClient:
            connection = {"revision": "test"}
            posts = 0
            turn_reads = 0
            def pages(self, name, **_kwargs):
                if name == "turns.items": return [{"role": "assistant", "content": [{"text": "permission needed"}]}]
                return (prior or []) + ((new or []) if self.posts else [])
            def request(self, name, **kwargs):
                if name == "events.send": self.posts += 1; return {}
                if name == "sessions.create": self.posts += 1; return {"id": "session_new"}
                self.turn_reads += 1
                return {"id": kwargs["params"]["turn_id"], "status": status}
        client = FakeClient()
        return Sessions(client, self.home, "test"), client

    def test_send_waits_for_new_turn_not_interrupted_old_turn(self):
        workflows, client = self.workflow(prior=[{"id": "turn_old", "status": "cancelled"}], new=[{"id": "turn_new"}])
        result = workflows.send("session_test", "continue", key="stable")
        self.assertEqual(result["turn_id"], "turn_new")
        self.assertTrue(result["terminal"])
        self.assertNotIn("success", result)
        again = workflows.send("session_test", "continue", key="stable")
        self.assertEqual(again["turn_id"], "turn_new")
        self.assertEqual(client.posts, 1)
        self.assertNotIn("continue", Path(result["receipt"]).read_text())

    def test_ambiguous_turns_do_not_claim_completion(self):
        workflows, client = self.workflow(new=[{"id": "turn_one"}, {"id": "turn_two"}])
        result = workflows.send("session_test", "test", key="ambiguous")
        self.assertEqual(result["turn_correlation"], "ambiguous")
        self.assertNotIn("terminal", result)
        self.assertEqual(client.turn_reads, 0)

    def test_uncorrelated_external_key_never_binds_to_a_later_unrelated_turn(self):
        workflows, client = self.workflow(prior=[{"id": "turn_original"}])
        first = workflows.send("session_test", "previously sent elsewhere", key="external-key")
        self.assertEqual(first["candidate_turn_ids"], [])
        prior_pages = client.pages
        client.pages = lambda name, **kwargs: prior_pages(name, **kwargs) + [{"id": "turn_unrelated"}]
        again = workflows.send("session_test", "previously sent elsewhere", key="external-key")
        self.assertNotIn("turn_id", again)
        self.assertEqual(client.posts, 1)
        self.assertEqual(client.turn_reads, 0)

    def test_wait_timeout_never_posts_cancel(self):
        workflows, client = self.workflow(status="in_progress")
        result = workflows.wait("session_test", "turn_test", seconds=.01)
        self.assertTrue(result["wait_timed_out"])
        self.assertFalse(result["terminal"])
        self.assertFalse(result["execution_cancelled"])
        self.assertEqual(client.posts, 0)

    def test_uncertain_message_requires_explicit_same_key_retry(self):
        workflows, client = self.workflow(new=[{"id": "turn_new"}])
        original = client.request
        def fail(name, **kwargs):
            if name == "events.send": raise FelixError("lost connection")
            return original(name, **kwargs)
        client.request = fail
        with self.assertRaises(FelixError) as caught:
            workflows.send("session_test", "test", key="uncertain")
        self.assertEqual(caught.exception.details["idempotency_key"], "uncertain")
        client.request = original
        with self.assertRaises(FelixError):
            workflows.send("session_test", "test", key="uncertain")
        result = workflows.send("session_test", "test", key="uncertain", retry_uncertain=True)
        self.assertEqual(result["turn_id"], "turn_new")
        self.assertEqual(client.posts, 1)

    def test_key_conflict_rejected_locally_without_second_submission(self):
        workflows, client = self.workflow(new=[{"id": "turn_new"}])
        workflows.send("session_test", "first", key="same")
        with self.assertRaises(FelixError):
            workflows.send("session_test", "different", key="same")
        self.assertEqual(client.posts, 1)

    def test_create_failure_retains_receipt_without_retry(self):
        workflows, client = self.workflow()
        def fail(*_args, **_kwargs):
            client.posts += 1
            raise FelixError("lost connection")
        client.request = fail
        with self.assertRaises(FelixError) as caught:
            workflows.start("test")
        self.assertTrue(Path(caught.exception.details["receipt"]).exists())
        self.assertEqual(client.posts, 1)


class SetupTests(StateCase):
    def submit(self, server, *, token=True, origin=True, key=TEST_KEY):
        base = f"http://127.0.0.1:{server.server_port}"
        headers = {"Content-Type": "application/json"}
        if token: headers["X-Setup-Token"] = server.setup_url.split("#session=", 1)[1]
        if origin: headers["Origin"] = base
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        connection.request("POST", "/api/setup", body=json.dumps({"name": "test", "base_url": "https://felix.example", "api_key": key}), headers=headers)
        response = connection.getresponse()
        status, body = response.status, response.read()
        connection.close()
        return status, body

    @contextmanager
    def setup_form(self, **options):
        server = setup_server("test", connections=self.store, **options)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=2)

    def test_setup_requires_origin_and_private_token(self):
        with self.setup_form(verify=lambda _value: None) as server:
            self.assertEqual(self.submit(server, token=False)[0], 403)
            self.assertEqual(self.submit(server, origin=False)[0], 403)
            self.assertEqual(self.store.list(), [])
            status, body = self.submit(server)
            self.assertEqual(status, 200)
            self.assertNotIn(TEST_KEY.encode(), body)
            self.assertEqual(self.submit(server)[0], 410)
        self.assertEqual(self.store.load("test")["api_key"], TEST_KEY)

    def test_failed_verification_never_saves_credentials(self):
        def reject(_value): raise FelixError("Felix returned HTTP 401.")
        with self.setup_form(verify=reject) as server:
            self.assertEqual(self.submit(server)[0], 400)
        self.assertEqual(self.store.list(), [])
        self.assertEqual(self.secrets.values, {})

    def test_expired_setup_rejects_post(self):
        with self.setup_form(verify=lambda _value: None, lifetime=-1) as server:
            self.assertEqual(self.submit(server)[0], 410)


@unittest.skipUnless(os.environ.get("FELIX_SOURCE_ROOT"), "Set FELIX_SOURCE_ROOT for real Felix server contract tests")
class UpstreamContractTests(StateCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(os.environ["FELIX_SOURCE_ROOT"]).resolve()
        fixture = Path(__file__).with_name("upstream_fixture.mts")
        cls.process = subprocess.Popen(["node", str(cls.root / "node_modules/tsx/dist/cli.mjs"), str(fixture), str(cls.root),
                                        getattr(cls, "native_mode", "codex" if getattr(cls, "codex_mode", False) else "agents")],
                                       cwd=cls.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 30
        selector = selectors.DefaultSelector()
        selector.register(cls.process.stdout, selectors.EVENT_READ)
        while time.monotonic() < deadline:
            if selector.select(timeout=.5):
                line = cls.process.stdout.readline()
                if line.startswith("FIXTURE_READY:"):
                    cls.fixture = json.loads(line.removeprefix("FIXTURE_READY:"))
                    selector.close()
                    return
                if not line and cls.process.poll() is not None: break
        selector.close()
        cls.process.terminate()
        cls.process.communicate(timeout=10)
        raise RuntimeError("Temporary upstream Felix fixture did not start; check installed source dependencies.")

    @classmethod
    def tearDownClass(cls):
        cls.process.terminate()
        try: cls.process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            cls.process.kill(); cls.process.communicate()

    def setUp(self):
        super().setUp()
        self.store.save("one", self.fixture["base_url"], self.fixture["keys"][0])
        self.store.save("two", self.fixture["base_url"], self.fixture["keys"][1])
        self.client = Client(self.store.load("one"))
        self.other = Client(self.store.load("two"))
        self.workflows = Sessions(self.client, self.home, "one")

    def test_real_conversation_idempotency_isolation_and_delete(self):
        self.assertEqual(self.client.request("agents.list")["data"][0]["id"], "agent_felix")
        first = self.workflows.start("Hello", seconds=5, metadata={"test": "plugin"})
        self.assertEqual(first["turn"]["status"], "completed")
        params = {"session_id": first["session_id"]}
        with self.assertRaises(FelixError) as caught: self.other.request("sessions.get", params=params)
        self.assertEqual(caught.exception.details["status"], 404)
        second = self.workflows.send(first["session_id"], "Continue", seconds=5, key="contract-key")
        self.assertEqual(second["turn"]["status"], "completed")
        again = self.workflows.send(first["session_id"], "Continue", seconds=5, key="contract-key")
        self.assertEqual(again["turn_id"], second["turn_id"])
        turns = self.client.pages("turns.list", params=params, query=[("limit", "1"), ("order", "asc")])
        self.assertEqual(len(turns), 2)
        updated = self.client.request("sessions.update", params=params, body={"metadata": {"test": "changed"}})
        self.assertEqual(updated["metadata"], {"test": "changed"})
        found = self.client.request("sessions.list", query=[("metadata[test]", "changed")])
        self.assertIn(first["session_id"], [s["id"] for s in found["data"]])
        self.assertEqual(self.client.request("traces.list", params=params)["data"], [])
        self.assertEqual(self.client.request("subagents.list", params=params)["data"], [])
        self.assertTrue(self.client.request("sessions.delete", params=params)["deleted"])

    def test_real_file_roundtrip_staging_and_environment_pagination(self):
        first = self.workflows.start("Prepare files", seconds=5)
        source = self.home / "report.txt"
        source.write_text("plugin file contract")
        uploaded = self.client.request("files.upload", upload=source, expires_after=3600)
        file_id = uploaded["id"]
        self.assertEqual(self.client.request("files.get", params={"file_id": file_id})["id"], file_id)
        target = self.home / "retrieved.txt"
        self.client.request("files.download", params={"file_id": file_id}, output=target)
        self.assertEqual(source.read_bytes(), target.read_bytes())
        params = {"environment_id": "local_" + first["session_id"]}
        for path in ["/workspace/input/a.txt", "/workspace/input/b.txt"]:
            self.client.request("environment-files.stage", params=params, body={"type": "file_id", "file_id": file_id, "path": path})
        staged = self.client.pages("environment-files.list", params=params, query=[("limit", "1")])
        self.assertEqual(len(staged), 2)
        self.assertEqual(self.client.request("artifacts.list", params={"session_id": first["session_id"]})["data"], [])
        self.assertTrue(self.client.request("files.delete", params={"file_id": file_id})["deleted"])

    def test_real_streaming_creation_reconciles_and_idle_subscription_is_bounded(self):
        result = self.client.request("sessions.create", body={"agent_id": "agent_felix", "environment": {"type": "none"}, "input": "Stream a reply", "stream": True}, seconds=.5)
        created = next(event for event in result["events"] if event["type"] == "agent.session.created")
        session_id = created["session"]["id"]
        turns = self.client.pages("turns.list", params={"session_id": session_id})
        observed = self.workflows.wait(session_id, turns[0]["id"], seconds=5)
        self.assertEqual(observed["turn"]["status"], "completed")
        began = time.monotonic()
        recovered = self.client.request("events.stream", params={"session_id": session_id}, seconds=.05)
        self.assertLess(time.monotonic() - began, .5)
        self.assertFalse(recovered["execution_cancelled"])
        self.assertEqual(self.client.request("sessions.get", params={"session_id": session_id})["status"], "idle")

    def test_catalog_covers_all_route_patterns_in_upstream_sources(self):
        # Literal source routes plus the source-generated route families.
        patterns = set()
        route_files = [self.root / "src/server/agents-api" / name for name in ["routes.ts", "sessions.ts", "files.ts"]]
        # Inference APIs share the catalog; Responses routes are plain literals.
        # (The Responses WebSocket transport has no HTTP operation and stays out.)
        route_files += [self.root / "src/server/responses-api/routes.ts"]
        for route_file in route_files:
            text = route_file.read_text()
            for method, path in re.findall(r'method: "(GET|POST|DELETE)", pattern: "(/v1/[^"\n]+)"', text):
                patterns.add((method, re.sub(r":([A-Za-z]+)", "{}", path)))
        patterns.update({("GET", "/v1/agents/sessions/{}/" + kind) for kind in ["items", "turns"]})
        patterns.update({("GET", "/v1/agents/sessions/{}/subagents/{}" + suffix) for suffix in ["", "/items", "/turns", "/turns/{}", "/turns/{}/items"]})
        patterns.update({("GET", "/v1/agents/sessions/{}/artifacts/{}" + suffix) for suffix in ["", "/content"]})
        # Messages routes register over both prefixes programmatically; the
        # catalog exposes both mounts plus the /anthropic models listing.
        patterns.update({
            ("POST", "/v1/messages"), ("POST", "/v1/messages/count_tokens"),
            ("POST", "/anthropic/v1/messages"), ("POST", "/anthropic/v1/messages/count_tokens"),
            ("GET", "/anthropic/v1/models"),
        })
        catalog = {(op.method, re.sub(r"{\w+}", "{}",
                                       ("/anthropic/v1" if op.mount == "anthropic" else "/v1") + op.path))
                   for op in OPERATIONS.values()}
        self.assertEqual(patterns, catalog)

    def test_real_messages_create_replay_continuation_and_count_tokens(self):
        model = self.client.request("agents.get", params={"agent_id": "agent_felix"})["model"]
        body = {"model": model, "max_tokens": 64, "messages": [{"role": "user", "content": "Say hello"}]}
        message = self.client.request("messages.create", body=body)
        self.assertEqual(message["type"], "message")
        self.assertEqual(message["role"], "assistant")
        self.assertEqual(message["model"], model)
        self.assertEqual(message["content"][0]["text"], "ok")
        self.assertEqual(message["stop_reason"], "end_turn")
        # Exact-duplicate resends replay the stored Message without new work.
        replay = self.client.request("messages.create", body=body)
        self.assertEqual(replay["id"], message["id"])
        # Stateless continuation: resend full history plus one user suffix.
        continued = self.client.request("messages.create", body={
            **body, "messages": body["messages"] + [
                {"role": "assistant", "content": message["content"]},
                {"role": "user", "content": "Continue"}]})
        self.assertNotEqual(continued["id"], message["id"])
        self.assertEqual(continued["content"][0]["text"], "ok")
        # Idempotency-Key replays are checked before prefix matching.
        keyed_body = {"model": model, "max_tokens": 64, "messages": [{"role": "user", "content": "Keyed hello"}]}
        keyed = self.client.request("messages.create", body=keyed_body, idempotency_key="contract-msg-key")
        keyed_replay = self.client.request("messages.create", body=keyed_body, idempotency_key="contract-msg-key")
        self.assertEqual(keyed_replay["id"], keyed["id"])
        # count_tokens never counts today: a plain, honest 400 in the Anthropic envelope.
        with self.assertRaises(FelixError) as caught:
            self.client.request("messages.count_tokens", body={"model": model, "messages": body["messages"]})
        self.assertEqual(caught.exception.details["status"], 400)
        self.assertEqual(caught.exception.details["error_type"], "invalid_request_error")
        # A wrong model is rejected before admission.
        with self.assertRaises(FelixError) as caught:
            self.client.request("messages.create", body={**body, "model": "not-the-configured-model"})
        self.assertEqual(caught.exception.details["status"], 400)

    def test_real_messages_stream_is_standard_anthropic_sse(self):
        model = self.client.request("agents.get", params={"agent_id": "agent_felix"})["model"]
        result = self.client.request("messages.create-stream", seconds=10, body={
            "model": model, "max_tokens": 64, "messages": [{"role": "user", "content": "Stream hello"}]})
        types = [event["type"] for event in result["events"]]
        self.assertEqual(types[0], "message_start")
        self.assertEqual(types[-1], "message_stop")
        self.assertIn("content_block_delta", types)
        self.assertTrue(result["stream_ended"])

    def test_real_anthropic_mount_models_and_messages(self):
        listing = self.client.request("anthropic.models.list")
        self.assertEqual([m["id"] for m in listing["data"]], ["claude-felix"])
        body = {"model": "claude-felix", "max_tokens": 64,
                "messages": [{"role": "user", "content": "Say hello via anthropic"}]}
        message = self.client.request("anthropic.messages.create", body=body)
        self.assertEqual(message["type"], "message")
        self.assertEqual(message["content"][0]["text"], "ok")
        # The alias and configured model share one store: /v1 replay returns the same id.
        replay = self.client.request("messages.create", body=body)
        self.assertEqual(replay["id"], message["id"])
        with self.assertRaises(FelixError) as caught:
            self.client.request("anthropic.count_tokens", body={"model": "claude-felix", "messages": body["messages"]})
        self.assertEqual(caught.exception.details["status"], 400)
        self.assertEqual(caught.exception.details["error_type"], "invalid_request_error")

    def test_real_responses_create_stream_get_and_delete(self):
        response = self.client.request("responses.create", body={"input": "Say hello", "store": True})
        self.assertEqual(response["object"], "response")
        self.assertEqual(response["model"], "felix")
        self.assertEqual(response["status"], "completed")
        fetched = self.client.request("responses.get", params={"response_id": response["id"]})
        self.assertEqual(fetched["id"], response["id"])
        streamed = self.client.request("responses.create-stream", seconds=10,
                                       body={"input": "Stream hello", "store": True})
        streamed_types = [event["type"] for event in streamed["events"]]
        self.assertEqual(streamed_types[0], "response.created")
        self.assertIn("response.completed", streamed_types)
        deleted = self.client.request("responses.delete", params={"response_id": response["id"]})
        self.assertTrue(deleted["deleted"])

    def test_real_messages_divergent_history_is_terminal_409(self):
        model = self.client.request("agents.get", params={"agent_id": "agent_felix"})["model"]
        body = {"model": model, "max_tokens": 64, "messages": [{"role": "user", "content": "Divergence probe"}]}
        created = self.client.request("messages.create", body=body)
        continued = self.client.request("messages.create", body={
            **body, "messages": body["messages"] + [
                {"role": "assistant", "content": created["content"]},
                {"role": "user", "content": "Second turn"}]})
        self.assertNotEqual(continued["id"], created["id"])
        # Tampering with stored assistant history diverges: terminal 409, never a resync.
        with self.assertRaises(FelixError) as caught:
            self.client.request("messages.create", body={
                **body, "messages": [
                    {"role": "user", "content": "Divergence probe"},
                    {"role": "assistant", "content": [{"type": "text", "text": "tampered"}]},
                    {"role": "user", "content": "Third turn"}]})
        self.assertEqual(caught.exception.details["status"], 409)
        self.assertEqual(caught.exception.details["error_type"], "conflict_error")
        self.assertFalse(caught.exception.details["should_retry"])

    def test_real_messages_media_and_anthropic_file_upload_slice(self):
        model = self.client.request("agents.get", params={"agent_id": "agent_felix"})["model"]
        png = self.home / "dot.png"
        # 1x1 transparent PNG.
        png.write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="))
        uploaded = self.client.request("files.upload", upload=png, anthropic_version="2023-06-01")
        self.assertEqual(uploaded["type"], "file")
        self.assertTrue(uploaded["id"].startswith("file_"))
        self.assertFalse(uploaded["downloadable"])
        self.assertIsNone(uploaded["expires_at"])
        via_file = self.client.request("messages.create", body={
            "model": model, "max_tokens": 64, "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "file", "file_id": uploaded["id"]}},
                {"type": "text", "text": "Describe this"}]}]})
        self.assertEqual(via_file["content"][0]["text"], "ok")
        via_base64 = self.client.request("messages.create", body={
            "model": model, "max_tokens": 64, "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                              "data": base64.b64encode(png.read_bytes()).decode()}},
                {"type": "text", "text": "Describe this too"}]}]})
        self.assertEqual(via_base64["content"][0]["text"], "ok")
        # Without the anthropic-version header the upload keeps its OpenAI shape.
        plain = self.client.request("files.upload", upload=png)
        self.assertNotIn("downloadable", plain)

    def test_real_responses_cancel_rejects_nonempty_body_and_completed_response(self):
        created = self.client.request("responses.create", body={"input": "Cancel probe", "store": True, "background": True})
        for _ in range(100):
            current = self.client.request("responses.get", params={"response_id": created["id"]})
            if current["status"] == "completed":
                break
            time.sleep(.05)
        self.assertEqual(current["status"], "completed")
        with self.assertRaises(FelixError) as caught:
            self.client.request("responses.cancel", params={"response_id": created["id"]}, body={"bogus": 1})
        self.assertEqual(caught.exception.details["status"], 400)
        with self.assertRaises(FelixError) as caught:
            self.client.request("responses.cancel", params={"response_id": created["id"]}, body={})
        self.assertEqual(caught.exception.details["status"], 409)
        self.assertEqual(caught.exception.details["code"], "response_not_cancellable")


@unittest.skipUnless(os.environ.get("FELIX_SOURCE_ROOT"), "Set FELIX_SOURCE_ROOT for scripted-harness contract tests")
class ScriptedUpstreamContractTests(UpstreamContractTests):
    """Tool pause/resume needs the scripted harness; every other turn replies "ok"."""

    native_mode = "scripted"

    def test_real_messages_client_tool_pause_resume_and_forced_choice(self):
        model = self.client.request("agents.get", params={"agent_id": "agent_felix"})["model"]
        tools = [{"name": "get_weather", "description": "Read a city's weather",
                  "input_schema": {"type": "object", "properties": {"city": {"type": "string"}},
                                   "required": ["city"], "additionalProperties": False}}]
        body = {"model": model, "max_tokens": 64, "tools": tools,
                "messages": [{"role": "user", "content": "Weather in Jakarta?"}]}
        paused = self.client.request("messages.create", body=body)
        self.assertEqual(paused["stop_reason"], "tool_use")
        tool_use = next(block for block in paused["content"] if block["type"] == "tool_use")
        self.assertEqual(tool_use["name"], "get_weather")
        self.assertEqual(tool_use["input"], {"city": "Jakarta"})
        resumed = self.client.request("messages.create", body={
            **body, "messages": body["messages"] + [
                {"role": "assistant", "content": paused["content"]},
                {"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": tool_use["id"], "content": "sunny"}]}]})
        self.assertEqual(resumed["stop_reason"], "end_turn")
        self.assertEqual(resumed["content"][0]["text"], "ok")
        # Forced tool_choice is unsupported pre-admission.
        for choice in ("any", {"type": "tool", "name": "get_weather"}):
            with self.subTest(choice=choice), self.assertRaises(FelixError) as caught:
                self.client.request("messages.create", body={**body, "tool_choice": choice})
            self.assertEqual(caught.exception.details["status"], 400)


if __name__ == "__main__":
    unittest.main()
