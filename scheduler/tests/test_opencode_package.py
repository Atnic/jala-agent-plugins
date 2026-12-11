"""OpenCode TypeScript package boundary: version sync and load smoke."""
import base64
import importlib.util
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path

SCHEDULER_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_DIR = SCHEDULER_ROOT / "opencode"
HELPER = SCHEDULER_ROOT / "scripts/scheduler.py"


class OpenCodePackageTests(unittest.TestCase):
    def test_package_version_mirrors_scheduler_manifest(self):
        manifest = json.loads((SCHEDULER_ROOT / "plugin.json").read_text(encoding="utf-8"))
        package = json.loads((PACKAGE_DIR / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["version"], manifest["version"])

    def test_package_shape_and_entrypoint(self):
        package = json.loads((PACKAGE_DIR / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["type"], "module")
        self.assertIn("@opencode/plugin", package["dependencies"])
        entry = PACKAGE_DIR / package["exports"]["."]
        self.assertTrue(entry.is_file(), entry)
        source = entry.read_text(encoding="utf-8")
        self.assertIn("Plugin.define", source)
        self.assertIn('"scheduler"', source)

    def test_package_invokes_python_core_with_opencode_engine(self):
        source = (PACKAGE_DIR / "src/index.ts").read_text(encoding="utf-8")
        self.assertIn('"opencode"', source)
        self.assertIn('"hook"', source)

    @unittest.skipUnless(shutil.which("opencode"), "OpenCode CLI not available")
    @unittest.skipUnless(importlib.util.find_spec("psutil"), "test interpreter lacks psutil for the hook subprocess")
    def test_opencode_server_autoloads_package_and_prompt_hook_joins_session(self):
        # Loadability-via-autoload only: this copies the package
        # entrypoint into .opencode/plugins/, which OpenCode auto-loads.
        # It deliberately does NOT exercise the generated config
        # `plugins` entry: on OpenCode v2.0.29 the probed entries
        # (absolute package dir, absolute entrypoint file, and the
        # {package} object form) did not execute setup() -- no
        # scheduler plugin appeared and no hook receipt was recorded --
        # while this autoload path did. See README.md.
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            plugin_dir = project / ".opencode/plugins"
            plugin_dir.mkdir(parents=True)
            shutil.copyfile(PACKAGE_DIR / "src/index.ts", plugin_dir / "scheduler.ts")
            state_home = Path(temporary) / "state"
            password = "scheduler-smoke-test"
            auth = base64.b64encode(f"opencode:{password}".encode()).decode()
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            base = f"http://127.0.0.1:{port}"
            env = {
                **os.environ,
                "OPENCODE_SERVER_PASSWORD": password,
                "SESSION_SCHEDULER_HOME": str(state_home),
                "SESSION_SCHEDULER_HELPER": str(HELPER),
                "SESSION_SCHEDULER_PYTHON": sys.executable,
            }
            server = subprocess.Popen(
                ["opencode", "serve", "--port", str(port)],
                cwd=project, env=env,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            try:
                def request(method, path, payload=None):
                    data = json.dumps(payload).encode() if payload is not None else None
                    req = urllib.request.Request(
                        base + path, data=data, method=method,
                        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json"},
                    )
                    with urllib.request.urlopen(req, timeout=10) as response:
                        return json.loads(response.read().decode("utf-8"))

                deadline = time.monotonic() + 30
                while True:
                    try:
                        request("GET", "/api/plugin")
                        break
                    except Exception:
                        if time.monotonic() > deadline or server.poll() is not None:
                            self.fail("OpenCode server did not become ready")
                        time.sleep(0.5)
                session = request("POST", "/api/session", {})["data"]["id"]
                admitted = request("POST", f"/api/session/{session}/prompt",
                                     {"text": "hello scheduler smoke"})
                self.assertEqual(admitted["data"]["payload"]["text"], "hello scheduler smoke")
                state_db = state_home / "state.sqlite"
                self.assertTrue(state_db.is_file(), "prompt hook did not invoke the Python core")
                with sqlite3.connect(f"file:{state_db}?mode=ro", uri=True) as db:
                    row = db.execute(
                        "SELECT data FROM receipts WHERE engine='opencode' AND session=?",
                        (session,),
                    ).fetchone()
                self.assertIsNotNone(row, "no opencode hook receipt was recorded")
                self.assertEqual(json.loads(row[0])["pid"] > 0, True)
            finally:
                server.terminate()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()


if __name__ == "__main__":
    unittest.main()
