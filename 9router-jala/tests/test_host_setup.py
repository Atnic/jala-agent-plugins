import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
import urllib.request


spec = importlib.util.spec_from_file_location("gateway_hosts", Path(__file__).parents[1] / "scripts" / "gateway.py")
gateway = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gateway)


class HostSetupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.codex_root = self.home / "codex"
        self.opencode_dir = self.home / "opencode-config"
        self.claude_dir = self.home / "claude-config"
        for directory in (self.codex_root, self.opencode_dir, self.claude_dir):
            directory.mkdir(parents=True)
        self.opencode_config = self.opencode_dir / "opencode.jsonc"
        self.claude_config = self.claude_dir / "settings.json"
        self.values = {}
        store = Mock()
        store.get_password.side_effect = lambda *args: self.values.get("key")
        store.set_password.side_effect = lambda *args: self.values.update(key=args[-1])
        store.delete_password.side_effect = lambda *args: self.values.pop("key", None)
        self.store = store
        for context in (
            patch.object(gateway.Path, "home", return_value=self.home),
            patch.dict(os.environ, {
                "CODEX_HOME": str(self.codex_root),
                "OPENCODE_CONFIG_DIR": str(self.opencode_dir),
                "CLAUDE_CONFIG_DIR": str(self.claude_dir),
            }, clear=True),
            patch.object(gateway, "credential_store", return_value=store),
            patch.object(gateway, "send", return_value=(b'{"data":[]}', "application/json")),
            patch.object(gateway.sys, "platform", "freebsd"),
        ):
            context.start()
            self.addCleanup(context.stop)

    def command(self, *args):
        output, error = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["gateway.py", *args]), patch.object(sys, "stdout", output), patch.object(sys, "stderr", error):
            result = gateway.main()
        return result, output.getvalue(), error.getvalue()

    def test_setup_opencode_then_revert_preserves_unrelated_settings(self):
        self.opencode_config.write_text(
            '{\n  // user comment\n  "$schema": "https://opencode.ai/config.json",\n'
            '  "theme": "custom",\n  "providers": {"other": {"name": "Other",}},\n}\n')
        self.values["key"] = "test-opencode-secret"
        result, output, error = self.command("setup-opencode", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""), output)
        self.assertIn("OpenCode configuration updated", output)
        document = json.loads(self.opencode_config.read_text())  # plain JSON out
        self.assertEqual(document["theme"], "custom")
        self.assertEqual(document["providers"]["other"], {"name": "Other"})
        provider = document["providers"]["9router-jala"]
        self.assertEqual(provider["settings"]["baseURL"], gateway.GATEWAY + "/v1")
        self.assertEqual(provider["settings"]["apiKey"], "test-opencode-secret")
        self.assertTrue(provider["package"].endswith("openai-compatible"))
        self.assertIn("9router-jala", provider["models"])
        self.assertEqual(document["model"], "9router-jala/9router-jala")

        result, output, error = self.command("revert-opencode")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("OpenCode provider setup reverted", output)
        document = json.loads(self.opencode_config.read_text())
        self.assertEqual(document["providers"], {"other": {"name": "Other"}})
        self.assertNotIn("model", document)
        self.assertEqual(self.values["key"], "test-opencode-secret")

        result, output, error = self.command("revert-opencode")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("already reverted", output)

    def test_opencode_revert_preserves_customized_model(self):
        self.values["key"] = "test-opencode-secret"
        self.assertEqual(self.command("setup-opencode", "--reuse-saved-key")[0], 0)
        document = json.loads(self.opencode_config.read_text())
        document["model"] = "other/model"
        self.opencode_config.write_text(json.dumps(document))
        result, output, error = self.command("revert-opencode")
        self.assertEqual((result, error), (0, ""))
        document = json.loads(self.opencode_config.read_text())
        self.assertEqual(document["model"], "other/model")
        self.assertNotIn("providers", document)

    def test_setup_claude_then_revert_preserves_unrelated_and_foreign_env(self):
        self.claude_config.write_text(json.dumps({
            "env": {
                "MY_FLAG": "1",
                "ANTHROPIC_BASE_URL": "https://foreign.example/api",
                "ANTHROPIC_AUTH_TOKEN": "foreign-token",
            },
            "theme": "dark",
        }))
        self.values["key"] = "test-claude-secret"
        result, output, error = self.command("setup-claude", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""), output)
        self.assertIn("Claude Code configuration updated", output)
        document = json.loads(self.claude_config.read_text())
        self.assertEqual(document["theme"], "dark")
        self.assertEqual(document["model"], "9router-jala")
        env = document["env"]
        self.assertEqual(env["MY_FLAG"], "1")
        self.assertEqual(env["ANTHROPIC_BASE_URL"], gateway.GATEWAY)
        self.assertEqual(env["ANTHROPIC_AUTH_TOKEN"], "test-claude-secret")
        for name in gateway.CLAUDE_DEFAULT_MODEL_ENV:
            self.assertEqual(env[name], "9router-jala")

        result, output, error = self.command("revert-claude")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("Claude Code provider setup reverted", output)
        text = self.claude_config.read_text()
        document = json.loads(text)
        self.assertEqual(document["env"], {"MY_FLAG": "1"})
        self.assertNotIn("model", document)
        # The previous foreign gateway values are not restored by revert.
        self.assertNotIn("foreign-token", text)
        self.assertEqual(self.values["key"], "test-claude-secret")

        result, output, error = self.command("revert-claude")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("already reverted", output)

    def test_claude_revert_preserves_customized_model(self):
        self.values["key"] = "test-claude-secret"
        self.assertEqual(self.command("setup-claude", "--reuse-saved-key")[0], 0)
        document = json.loads(self.claude_config.read_text())
        document["model"] = "opus"
        self.claude_config.write_text(json.dumps(document))
        result, output, error = self.command("revert-claude")
        self.assertEqual((result, error), (0, ""))
        document = json.loads(self.claude_config.read_text())
        self.assertEqual(document["model"], "opus")
        self.assertNotIn("env", document)

    def test_setup_claude_adds_only_default_model_to_available_and_picker(self):
        self.claude_config.write_text(json.dumps({
            "availableModels": ["opus", "custom-model"],
            "modelPicker": {"options": [{"model": "my-row", "label": "Mine"}]},
            "env": {"MY_FLAG": "1"},
        }))
        self.values["key"] = "test-claude-secret"
        result, output, error = self.command("setup-claude", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""), output)
        document = json.loads(self.claude_config.read_text())
        # Only the combo model is added; existing entries/rows survive.
        self.assertEqual(document["availableModels"], ["opus", "custom-model", "9router-jala"])
        self.assertEqual(document["modelPicker"]["options"],
                         [{"model": "my-row", "label": "Mine"},
                          {"model": "9router-jala", "label": "9Router JALA"}])

        result, output, error = self.command("revert-claude")
        self.assertEqual((result, error), (0, ""), output)
        document = json.loads(self.claude_config.read_text())
        self.assertEqual(document["availableModels"], ["opus", "custom-model"])
        self.assertEqual(document["modelPicker"], {"options": [{"model": "my-row", "label": "Mine"}]})
        self.assertEqual(document["env"], {"MY_FLAG": "1"})
        self.assertNotIn("model", document)

    def test_setup_opencode_with_extra_model_adds_only_requested_alias(self):
        catalog = {"data": [
            {"id": "9router-jala"},
            {"id": "9router-farid", "capabilities": {"tools": True, "vision": True, "reasoning": True},
             "context_length": 1000000, "max_completion_tokens": 128000},
            {"id": "xai/grok-test"},
        ]}
        payload = json.dumps(catalog).encode()
        self.values["key"] = "test-opencode-secret"
        with patch.object(gateway, "send", return_value=(payload, "application/json")):
            result, output, error = self.command("setup-opencode", "--reuse-saved-key", "--model", "9router-farid")
        self.assertEqual((result, error), (0, ""), output)
        document = json.loads(self.opencode_config.read_text())
        models = document["providers"]["9router-jala"]["models"]
        self.assertEqual(set(models), {"9router-jala", "9router-farid"})
        self.assertEqual(models["9router-jala"], {"name": "9Router JALA", "modelID": "9router-jala"})
        farid = models["9router-farid"]
        self.assertEqual(farid["modelID"], "9router-farid")
        self.assertEqual(farid["capabilities"]["tools"], True)
        self.assertEqual(farid["capabilities"]["input"], ["text", "image"])
        self.assertEqual(farid["limit"], {"context": 1000000, "output": 128000})

    def test_setup_opencode_unknown_extra_model_is_rejected_before_writing(self):
        self.opencode_config.parent.mkdir(parents=True, exist_ok=True)
        original = '{"theme": "keep"}\n'
        self.opencode_config.write_text(original)
        self.values["key"] = "test-opencode-secret"
        with patch.object(gateway, "send", return_value=(b'{"data":[{"id":"9router-jala"}]}', "application/json")):
            result, output, error = self.command("setup-opencode", "--reuse-saved-key", "--model", "nope/model")
        self.assertEqual(result, 1)
        self.assertIn("not found in the JALA gateway catalog", error)
        self.assertIn("nope/model", error)
        self.assertEqual(self.opencode_config.read_text(), original)

    def test_setup_claude_with_extra_model_adds_only_requested_alias(self):
        self.claude_config.write_text(json.dumps({
            "availableModels": ["opus"],
            "modelPicker": {"options": [{"model": "my-row", "label": "Mine"}]},
            "env": {"MY_FLAG": "1"},
        }))
        catalog = {"data": [{"id": "9router-farid"}, {"id": "xai/grok-test"}]}
        payload = json.dumps(catalog).encode()
        self.values["key"] = "test-claude-secret"
        with patch.object(gateway, "send", return_value=(payload, "application/json")):
            result, output, error = self.command("setup-claude", "--reuse-saved-key", "--model", "9router-farid")
            self.assertEqual((result, error), (0, ""), output)
            document = json.loads(self.claude_config.read_text())
            self.assertEqual(document["availableModels"], ["opus", "9router-jala", "9router-farid"])
            self.assertEqual([row["model"] for row in document["modelPicker"]["options"]],
                             ["my-row", "9router-jala", "9router-farid"])
            result, output, error = self.command("revert-claude")
            self.assertEqual((result, error), (0, ""), output)
        document = json.loads(self.claude_config.read_text())
        self.assertEqual(document["availableModels"], ["opus"])
        self.assertEqual(document["modelPicker"], {"options": [{"model": "my-row", "label": "Mine"}]})
        self.assertEqual(document["env"], {"MY_FLAG": "1"})

    def test_setup_detected_codex_rejects_extra_models(self):
        self.values["key"] = "test-detected-secret"
        result, output, error = self.command("setup-detected", "--host", "codex", "--reuse-saved-key", "--model", "9router-farid")
        self.assertEqual(result, 1)
        self.assertIn("supported for OpenCode and Claude Code setup only", error)

    def test_detect_host_markers(self):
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
                    self.assertEqual(gateway.detect_host(env), host)
        self.assertIsNone(gateway.detect_host({}))
        # Precedence for nested launches: claude, then opencode, then codex.
        self.assertEqual(gateway.detect_host(
            {"CLAUDECODE": "1", "OPENCODE_SESSION_ID": "a", "CODEX_THREAD_ID": "c"}), "claude")
        self.assertEqual(gateway.detect_host(
            {"OPENCODE_SESSION_ID": "a", "CODEX_THREAD_ID": "c"}), "opencode")

    def test_setup_detected_uses_current_harness_marker(self):
        self.values["key"] = "test-detected-secret"
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}):
            result, output, error = self.command("setup-detected", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("OpenCode configuration updated", output)
        self.assertTrue(self.opencode_config.is_file())

        with patch.dict(os.environ, {"CLAUDECODE": "1"}):
            result, output, error = self.command("setup-detected", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("Claude Code configuration updated", output)
        self.assertTrue(self.claude_config.is_file())

        with patch.dict(os.environ, {"CODEX_THREAD_ID": "thread"}):
            result, output, error = self.command("setup-detected", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("Codex configuration updated", output)
        self.assertTrue((self.codex_root / "config.toml").is_file())

    def test_setup_detected_without_marker_fails_with_host_hint(self):
        self.values["key"] = "test-detected-secret"
        result, output, error = self.command("setup-detected", "--reuse-saved-key")
        self.assertEqual(result, 1)
        self.assertIn("Could not detect the current harness", error)

    def test_revert_detected_uses_current_harness_marker(self):
        self.values["key"] = "test-detected-secret"
        self.assertEqual(self.command("setup-opencode", "--reuse-saved-key")[0], 0)
        with patch.dict(os.environ, {"OPENCODE_SESSION_ID": "session"}):
            result, output, error = self.command("revert-detected")
        self.assertEqual((result, error), (0, ""))
        self.assertIn("OpenCode provider setup reverted", output)

    def test_backup_opencode_key_restores_saved_credential(self):
        self.values["key"] = "test-opencode-secret"
        self.assertEqual(self.command("setup-opencode", "--reuse-saved-key")[0], 0)
        self.values.clear()
        result, output, error = self.command("backup-opencode-key")
        self.assertEqual((result, error), (0, ""))
        self.assertEqual(self.values["key"], "test-opencode-secret")

    def test_opencode_browser_form_endpoint_and_post(self):
        with gateway.setup_server(configure="opencode") as server:
            self.assertEqual(server.setup_endpoint, "/api/setup-opencode")
            worker = threading.Thread(target=server.handle_request)
            worker.start()
            with urllib.request.urlopen(server.setup_url.split("#")[0], timeout=5) as response:
                page = response.read()
            worker.join(timeout=5)
            self.assertIn(b'const configureHost = "opencode"', page)
            self.assertIn(b"OpenCode config file", page)

            worker = threading.Thread(target=server.handle_request)
            worker.start()
            request = urllib.request.Request(
                f"http://127.0.0.1:{server.server_port}{server.setup_endpoint}",
                data=b'{"key":"test-browser-opencode"}',
                headers={"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{server.server_port}", "X-Setup-Token": server.setup_url.split("token=")[1]},
            )
            try:
                with urllib.request.urlopen(request, timeout=5) as response:
                    self.assertEqual(response.status, 200)
            finally:
                worker.join(timeout=5)
        document = json.loads(self.opencode_config.read_text())
        self.assertEqual(
            document["providers"]["9router-jala"]["settings"]["apiKey"],
            "test-browser-opencode")

    def test_setup_opencode_adds_only_default_model_and_preserves_custom(self):
        self.opencode_config.parent.mkdir(parents=True, exist_ok=True)
        self.opencode_config.write_text(json.dumps({"providers": {"9router-jala": {
            "models": {"my-alias": {"modelID": "custom-1", "name": "Mine"}}}}}))
        self.values["key"] = "test-opencode-secret"
        result, output, error = self.command("setup-opencode", "--reuse-saved-key")
        self.assertEqual((result, error), (0, ""), output)
        document = json.loads(self.opencode_config.read_text())
        models = document["providers"]["9router-jala"]["models"]
        # Only the combo model is added; a hand-added model is preserved.
        self.assertEqual(set(models), {"9router-jala", "my-alias"})
        self.assertEqual(models["9router-jala"],
                         {"name": "9Router JALA", "modelID": "9router-jala"})
        self.assertEqual(models["my-alias"], {"modelID": "custom-1", "name": "Mine"})

    def test_jsonc_strip_preserves_string_contents(self):
        stripped = gateway._strip_jsonc('{"a": "https://x.example//y", /* note */ "b": 1,}')
        self.assertEqual(json.loads(stripped), {"a": "https://x.example//y", "b": 1})


if __name__ == "__main__":
    unittest.main()
