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


class ClaudeUnsupportedTests(unittest.TestCase):
    def run_args(self, *argv):
        return manage.run(manage.parser().parse_args(list(argv)), Mock())

    def test_setup_claude_reports_responses_vs_messages(self):
        with self.assertRaises(FelixError) as caught:
            self.run_args("setup-claude")
        message = str(caught.exception)
        self.assertIn("Anthropic Messages API", message)
        self.assertIn("setup-codex", message)
        self.assertIn("setup-opencode", message)

    def test_revert_claude_reports_unsupported(self):
        with self.assertRaises(FelixError) as caught:
            self.run_args("revert-claude")
        self.assertIn("Anthropic Messages API", str(caught.exception))

    def test_setup_detected_in_claude_code_reports_unsupported(self):
        with patch.dict(os.environ, {"CLAUDECODE": "1"}):
            with self.assertRaises(FelixError) as caught:
                self.run_args("setup-detected")
        self.assertIn("Anthropic Messages API", str(caught.exception))

    def test_setup_detected_explicit_claude_client_wins_over_marker(self):
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}, clear=True):
            with self.assertRaises(FelixError) as caught:
                self.run_args("setup-detected", "--client", "claude")
        self.assertIn("Anthropic Messages API", str(caught.exception))

    def test_revert_detected_in_claude_code_reports_nothing_to_revert(self):
        with patch.dict(os.environ, {"CLAUDECODE": "1"}):
            with self.assertRaises(FelixError) as caught:
                self.run_args("--connection", "one", "revert-detected")
        message = str(caught.exception)
        self.assertIn("nothing to revert", message)
        self.assertIn("revert-codex", message)

    def test_setup_detected_without_marker_fails_with_client_hint(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(FelixError) as caught:
                self.run_args("setup-detected")
        self.assertIn("Could not detect the current harness", str(caught.exception))

    def test_main_setup_claude_prints_json_error_and_returns_1(self):
        output = io.StringIO()
        with patch.object(importlib.util, "find_spec", return_value=object()), \
                patch.object(sys, "stdout", output):
            result = manage.main(["setup-claude"])
        self.assertEqual(result, 1)
        self.assertIn("Anthropic Messages API", json.loads(output.getvalue())["error"])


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


if __name__ == "__main__":
    unittest.main()
