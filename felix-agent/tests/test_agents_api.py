"""Run: python3 -m unittest discover -s felix-agent/tests -v

Set FELIX_SOURCE_ROOT to a Felix source checkout with installed Node dependencies
to additionally test against its real HTTP server and engine with a fake Harness.
"""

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
        connection.request("POST", "/api/setup", body=json.dumps({"base_url": "https://felix.example", "api_key": key}), headers=headers)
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
        # Literal source routes plus the two source-generated route families.
        patterns = set()
        for name in ["routes.ts", "sessions.ts", "files.ts"]:
            text = (self.root / "src/server/agents-api" / name).read_text()
            for method, path in re.findall(r'method: "(GET|POST|DELETE)", pattern: "(/v1/[^"\n]+)"', text):
                patterns.add((method, re.sub(r":([A-Za-z]+)", "{}", path)))
        patterns.update({("GET", "/v1/agents/sessions/{}/" + kind) for kind in ["items", "turns"]})
        patterns.update({("GET", "/v1/agents/sessions/{}/subagents/{}" + suffix) for suffix in ["", "/items", "/turns", "/turns/{}", "/turns/{}/items"]})
        patterns.update({("GET", "/v1/agents/sessions/{}/artifacts/{}" + suffix) for suffix in ["", "/content"]})
        catalog = {(op.method, re.sub(r"{\w+}", "{}", "/v1" + op.path)) for op in OPERATIONS.values()}
        self.assertEqual(patterns, catalog)


if __name__ == "__main__":
    unittest.main()
