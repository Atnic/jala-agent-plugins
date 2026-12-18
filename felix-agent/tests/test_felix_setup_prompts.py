"""Felix setup prompt routing: harness detection and the Claude Code path.

Run with the plugin runtime interpreter (keyring/tomlkit available):
python3 -m unittest discover -s felix-agent/tests -v
"""

import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch
import importlib.util

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import codex_setup
import manage
import opencode_setup
import unified_setup
from runtime import FelixError, detect_host


class DetectHostTests(unittest.TestCase):
    def test_environment_markers(self):
        cases = {
            "claude": [
                {"CLAUDECODE": "1"},
                {"CLAUDE_CODE_ENTRYPOINT": "cli"},
                {"CLAUDE_CODE_SESSION_ID": "abc"},
            ],
            "opencode": [
                {"OPENCODE_SESSION_ID": "abc"},
                {"OPENCODE": "1"},
            ],
            "codex": [
                {"CODEX_THREAD_ID": "abc"},
                {"CODEX_SESSION_ID": "abc"},
                {"CODEX_CI": "true"},
            ],
        }
        for host, envs in cases.items():
            for env in envs:
                with self.subTest(host=host, env=env):
                    self.assertEqual(detect_host(env), host)
        self.assertIsNone(detect_host({}))
        # Precedence for nested launches: claude, then opencode, then codex.
        self.assertEqual(detect_host(
            {"CLAUDECODE": "1", "OPENCODE_SESSION_ID": "a", "CODEX_THREAD_ID": "c"}), "claude")
        self.assertEqual(detect_host(
            {"OPENCODE_SESSION_ID": "a", "CODEX_THREAD_ID": "c"}), "opencode")


class ClaudeSetupDelegationTests(unittest.TestCase):
    def run_args(self, *argv):
        return manage.run(manage.parser().parse_args(list(argv)), Mock())

    def test_setup_claude_reuse_key_configures_claude(self):
        import claude_setup
        with patch.object(claude_setup, "configure", return_value={"client": "claude"}) as configure:
            result = self.run_args("--connection", "one", "setup-claude", "--reuse-saved-key")
        self.assertEqual(result, {"client": "claude"})
        self.assertEqual(configure.call_args.args[1], "one")

    def test_setup_claude_without_reuse_opens_unified_form_for_claude(self):
        with patch.object(unified_setup, "setup_web", return_value={"client": "claude"}) as form:
            result = self.run_args("setup-claude")
        self.assertEqual(result, {"client": "claude"})
        self.assertEqual(form.call_args.kwargs["client"], "claude")

    def test_revert_claude_delegates_with_connection(self):
        import claude_setup
        with patch.object(claude_setup, "revert", return_value={"reverted": True}) as revert:
            result = self.run_args("--connection", "one", "revert-claude")
        self.assertEqual(result, {"reverted": True})
        self.assertEqual(revert.call_args.args[1], "one")

    def test_revert_claude_requires_connection(self):
        with self.assertRaises(FelixError) as caught:
            self.run_args("revert-claude")
        self.assertIn("--connection NAME", str(caught.exception))

    def test_setup_claude_desktop_reuse_key_configures_desktop(self):
        import claude_setup
        with patch.object(claude_setup, "configure_desktop", return_value={"client": "claude-desktop"}) as configure:
            result = self.run_args("--connection", "one", "setup-claude-desktop", "--reuse-saved-key")
        self.assertEqual(result, {"client": "claude-desktop"})
        self.assertEqual(configure.call_args.args[1], "one")

    def test_setup_claude_desktop_without_reuse_opens_unified_form_for_desktop(self):
        with patch.object(unified_setup, "setup_web", return_value={"client": "claude-desktop"}) as form:
            result = self.run_args("setup-claude-desktop")
        self.assertEqual(result, {"client": "claude-desktop"})
        self.assertEqual(form.call_args.kwargs["client"], "claude-desktop")

    def test_revert_claude_desktop_delegates_with_connection(self):
        import claude_setup
        with patch.object(claude_setup, "revert_desktop", return_value={"reverted": True}) as revert:
            result = self.run_args("--connection", "one", "revert-claude-desktop")
        self.assertEqual(result, {"reverted": True})
        self.assertEqual(revert.call_args.args[1], "one")

    def test_revert_claude_desktop_requires_connection(self):
        with self.assertRaises(FelixError) as caught:
            self.run_args("revert-claude-desktop")
        self.assertIn("--connection NAME", str(caught.exception))

    def test_claude_desktop_status_delegates(self):
        import claude_setup
        with patch.object(claude_setup, "desktop_status", return_value={"configured": True}) as status:
            result = self.run_args("claude-desktop-status")
        self.assertEqual(result, {"configured": True})
        self.assertIsNone(status.call_args.args[0])

    def test_setup_detected_in_claude_code_opens_form_for_claude(self):
        with patch.dict(os.environ, {"CLAUDECODE": "1"}), \
                patch.object(unified_setup, "setup_web", return_value={"client": "claude"}) as form:
            result = self.run_args("setup-detected")
        self.assertEqual(result, {"client": "claude"})
        self.assertEqual(form.call_args.kwargs["client"], "claude")

    def test_setup_detected_explicit_claude_reuse_delegates_to_configure(self):
        import claude_setup
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}, clear=True), \
                patch.object(claude_setup, "configure", return_value={"client": "claude"}) as configure:
            result = self.run_args("--connection", "one", "setup-detected", "--client", "claude", "--reuse-saved-key")
        self.assertEqual(result, {"client": "claude"})
        self.assertEqual(configure.call_args.args[1], "one")

    def test_revert_detected_in_claude_code_delegates(self):
        import claude_setup
        with patch.dict(os.environ, {"CLAUDECODE": "1"}), \
                patch.object(claude_setup, "revert", return_value={"reverted": True}) as revert:
            result = self.run_args("--connection", "one", "revert-detected")
        self.assertEqual(result, {"reverted": True})
        self.assertEqual(revert.call_args.args[1], "one")

    def test_setup_detected_without_marker_fails_with_client_hint(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(FelixError) as caught:
                self.run_args("setup-detected")
        self.assertIn("Could not detect the current harness", str(caught.exception))

    def test_main_setup_claude_without_connections_prints_json_error_and_returns_1(self):
        output = io.StringIO()
        empty_store = Mock()
        empty_store.list.return_value = []
        with patch.object(manage, "Connections", return_value=empty_store), \
                patch.object(importlib.util, "find_spec", return_value=object()), \
                patch.object(sys, "stdout", output):
            result = manage.main(["setup-claude"])
        self.assertEqual(result, 1)
        self.assertIn("connections add", json.loads(output.getvalue())["error"])


class DetectedDelegationTests(unittest.TestCase):
    def run_args(self, *argv):
        return manage.run(manage.parser().parse_args(list(argv)), Mock())

    def test_setup_detected_codex_opens_form_for_codex(self):
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "thread"}, clear=True), \
                patch.object(unified_setup, "setup_web", return_value={"client": "codex"}) as form:
            result = self.run_args("setup-detected")
        self.assertEqual(result, {"client": "codex"})
        self.assertEqual(form.call_args.kwargs["client"], "codex")

    def test_setup_detected_opencode_reuse_delegates_to_configure(self):
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}, clear=True), \
                patch.object(opencode_setup, "configure", return_value={"client": "opencode"}) as configure:
            result = self.run_args("--connection", "one", "setup-detected", "--reuse-saved-key")
        self.assertEqual(result, {"client": "opencode"})
        self.assertEqual(configure.call_args.args[1], "one")

    def test_setup_detected_reuse_requires_connection(self):
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}, clear=True):
            with self.assertRaises(FelixError) as caught:
                self.run_args("setup-detected", "--reuse-saved-key")
        self.assertIn("--connection NAME", str(caught.exception))

    def test_revert_detected_opencode_delegates(self):
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}, clear=True), \
                patch.object(opencode_setup, "revert", return_value={"reverted": True}) as revert:
            result = self.run_args("--connection", "one", "revert-detected")
        self.assertEqual(result, {"reverted": True})
        self.assertEqual(revert.call_args.args[1], "one")

    def test_revert_detected_explicit_codex_client_delegates(self):
        with patch.object(codex_setup, "revert", return_value={"reverted": True}) as revert:
            result = self.run_args("--connection", "one", "revert-detected", "--client", "codex")
        self.assertEqual(result, {"reverted": True})
        self.assertEqual(revert.call_args.args[1], "one")


class ConnectionPrerequisiteTests(unittest.TestCase):
    """Provider setup requires a saved connection; the helper must say so."""

    def fake_connections(self, choices):
        connections = Mock()
        connections.list.return_value = choices
        return connections

    def test_no_saved_connections_error_names_connections_add_and_retry(self):
        with self.assertRaises(FelixError) as caught:
            unified_setup.setup_server(self.fake_connections([]), None, client="codex")
        message = str(caught.exception)
        self.assertIn("No saved Felix connections", message)
        self.assertIn("connections add", message)
        self.assertIn("retry setup", message)

    def test_unconfigured_named_connection_error_names_connections_add(self):
        choices = [{"name": "other", "base_url": "https://x.example/v1"}]
        with self.assertRaises(FelixError) as caught:
            unified_setup.setup_server(self.fake_connections(choices), "one", client="opencode")
        message = str(caught.exception)
        self.assertIn("not configured", message)
        self.assertIn("connections add", message)

    def test_setup_detected_with_no_connections_fails_before_form(self):
        args = manage.parser().parse_args(["setup-detected"])
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "thread"}, clear=True):
            with self.assertRaises(FelixError) as caught:
                manage.run(args, self.fake_connections([]))
        self.assertIn("connections add", str(caught.exception))


class InstallEnvTests(unittest.TestCase):
    KEY = "test-env-key-1234567890"

    def fake_connections(self):
        connections = Mock()
        connections.load.return_value = {"api_key": self.KEY, "base_url": "https://x.example/v1"}
        return connections

    def test_install_env_macos_sets_and_verifies_without_printing_key(self):
        done = Mock(returncode=0, stdout="")
        shown = Mock(returncode=0, stdout=self.KEY + "\n")
        with patch.object(opencode_setup.sys, "platform", "darwin"), \
                patch.object(opencode_setup.shutil, "which", return_value="/usr/bin/launchctl"), \
                patch.object(opencode_setup.subprocess, "run", side_effect=[done, shown]) as run:
            result = opencode_setup.install_environment(self.fake_connections(), "one")
        self.assertTrue(result["installed"])
        self.assertTrue(result["verified"])
        self.assertEqual(result["environment_key"], opencode_setup.environment_key("one"))
        self.assertNotIn(self.KEY, json.dumps(result))
        self.assertEqual(run.call_args_list[0].args[0][:2], ["launchctl", "setenv"])

    def test_install_env_failure_is_sanitized(self):
        with patch.object(opencode_setup.sys, "platform", "darwin"), \
                patch.object(opencode_setup.shutil, "which", return_value="/usr/bin/launchctl"), \
                patch.object(opencode_setup.subprocess, "run",
                             side_effect=opencode_setup.subprocess.CalledProcessError(1, "launchctl")):
            with self.assertRaises(FelixError) as caught:
                opencode_setup.install_environment(self.fake_connections(), "one")
        self.assertNotIn(self.KEY, str(caught.exception))

    def test_manage_install_env_delegates_with_connection(self):
        args = manage.parser().parse_args(["--connection", "one", "install-env"])
        with patch.object(opencode_setup, "install_environment", return_value={"installed": True}) as install:
            result = manage.run(args, Mock())
        self.assertEqual(result, {"installed": True})
        self.assertEqual(install.call_args.args[1], "one")


if __name__ == "__main__":
    unittest.main()
