"""Codex provider lifecycle with private temporary homes and fake/native contracts."""

import http.client
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import threading
import unittest
from unittest.mock import patch

import test_agents_api as fixtures
import codex_setup
import unified_setup
from manage import main
from runtime import FelixError


class CodexSetupTests(fixtures.StateCase):
    def setUp(self):
        super().setUp()
        self.root = self.home / "codex"
        self.root.mkdir()
        self.config = self.root / "config.toml"
        self.store.save("one", "https://one.example", fixtures.TEST_KEY + "_one")
        self.store.save("two", "https://two.example", fixtures.TEST_KEY + "_two")
        self.environment = patch.dict(os.environ, {"CODEX_HOME": str(self.root)})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.verify = patch("codex_setup.Client.request", return_value={"id": "agent_felix"})
        self.request = self.verify.start()
        self.addCleanup(self.verify.stop)

    def document(self):
        return codex_setup.parse_config(self.config.read_bytes()).unwrap()

    def test_selected_key_url_and_function_catalog_preserve_other_provider(self):
        self.config.write_text('model_provider = "9router-jala"\nmodel = "9router-jala"\napproval_policy = "on-request" # keep\n\n[model_providers.9router-jala]\nbase_url = "https://nine.example/v1"\nexperimental_bearer_token = "other-key"\n\n[profiles.work]\nmodel = "custom"\n')
        self.request.side_effect = lambda *_args, **_kwargs: {"id": "agent_felix"}
        result = codex_setup.configure(self.store, "two")
        doc = self.document()
        self.assertEqual(doc["model_provider"], "felix-agent-two")
        self.assertEqual(doc["model_providers"]["felix-agent-two"]["base_url"], "https://two.example/v1")
        self.assertEqual(doc["model_providers"]["felix-agent-two"]["experimental_bearer_token"], fixtures.TEST_KEY + "_two")
        self.assertTrue(doc["model_providers"]["felix-agent-two"]["requires_openai_auth"])
        self.assertEqual(doc["model_providers"]["9router-jala"]["experimental_bearer_token"], "other-key")
        self.assertEqual(doc["profiles"]["work"], {"model": "custom"})
        self.assertIn("# keep", self.config.read_text())
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        self.assertNotIn(fixtures.TEST_KEY, (self.root / codex_setup.STATE_FILE).read_text())
        models = json.loads(Path(result["catalog_path"]).read_text())["models"]
        catalog = models[0]
        self.assertEqual(catalog["slug"], "felix")
        self.assertEqual(catalog["context_window"], 1000000)
        self.assertEqual(catalog["effective_context_window_percent"], 90)
        self.assertIsNone(catalog["apply_patch_tool_type"])
        self.assertEqual(catalog["input_modalities"], ["text", "image"])
        self.assertIs(catalog["supports_search_tool"], True)
        self.assertTrue(all(item.get("supports_search_tool") is True for item in models))
        self.assertEqual(catalog["tool_mode"], "direct")
        self.assertEqual(doc["web_search"], "disabled")
        self.assertFalse(doc["features"]["multi_agent"])
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o600)

    def test_transport_selection_keeps_native_interrupt_settings_unchanged(self):
        self.config.write_text('[features]\ninterrupt_on_cancel=true\n')
        result = codex_setup.configure(self.store, "one")
        self.assertEqual(result["transport"], "websocket")
        self.assertTrue(self.document()["model_providers"]["felix-agent-one"]["supports_websockets"])
        self.assertTrue(self.document()["features"]["interrupt_on_cancel"])
        self.assertFalse(json.loads(Path(result["catalog_path"]).read_text())["models"][0]["use_responses_lite"])
        codex_setup.configure(self.store, "one", transport="http")
        self.assertFalse(self.document()["model_providers"]["felix-agent-one"]["supports_websockets"])
        self.assertEqual(codex_setup.status()["transport"], "http")
        codex_setup.revert(self.store, "one")
        self.assertTrue(self.document()["features"]["interrupt_on_cancel"])

    def test_custom_model_label_preserves_slug_and_survives_setup(self):
        result = codex_setup.configure(self.store, "one", model_name="My assistant")
        model = json.loads(Path(result["catalog_path"]).read_text())["models"][0]
        self.assertEqual(model["display_name"], "My assistant")
        self.assertEqual(model["slug"], "felix")
        self.assertEqual(self.document()["model"], "felix")
        codex_setup.configure(self.store, "one")
        self.assertEqual(json.loads(Path(result["catalog_path"]).read_text())["models"][0]["display_name"], "My assistant")

    def test_invalid_model_name_stops_before_key_access(self):
        with patch.object(self.store, "load", side_effect=AssertionError("credential access")):
            for value in ["", "   ", "bad\nname", "x" * 81]:
                with self.assertRaises(FelixError): codex_setup.configure(self.store, "one", model_name=value)
        self.assertFalse(self.config.exists())

    def test_switch_then_revert_restores_previous_global_selection(self):
        self.config.write_text('model="nine"\nmodel_provider="9router-jala"\nmodel_catalog_json="/old/catalog.json"\nweb_search="cached"\nforced_login_method="chatgpt"\n[features]\nmulti_agent=true\nother=true\n')
        original = self.document()
        codex_setup.configure(self.store, "one")
        codex_setup.configure(self.store, "two", "api")
        self.assertEqual(codex_setup.status()["connection"], "two")
        self.assertFalse(codex_setup.status("one")["active"])
        codex_setup.revert(self.store, "one")
        self.assertEqual(self.document()["model_provider"], "felix-agent-two")
        codex_setup.revert(self.store, "two")
        restored = self.document()
        restored.pop("model_providers", None)
        self.assertEqual(restored, original)
        self.assertEqual(self.store.load("two")["api_key"], fixtures.TEST_KEY + "_two")
        self.assertFalse(codex_setup.revert(self.store, "two")["reverted"])

    def test_customized_settings_after_setup_are_preserved_on_revert(self):
        self.config.write_text('approval_policy="on-request"\n')
        codex_setup.configure(self.store, "one")
        doc = codex_setup.parse_config(self.config.read_bytes())
        doc["web_search"] = "cached"
        doc["profiles"] = {"special": {"model_provider": "felix-agent-one"}}
        self.config.write_text(codex_setup.toml_module().dumps(doc))
        result = codex_setup.revert(self.store, "one")
        self.assertEqual(self.document()["web_search"], "cached")
        self.assertIn("web_search", result["retained_custom_settings"])
        self.assertIn("profiles.special.model_provider", result["remaining_references"])

    def test_invalid_toml_stops_before_any_credential_or_network_access(self):
        self.config.write_text('model = [broken\n')
        raw = self.config.read_bytes()
        with patch.object(self.store, "load", side_effect=AssertionError("should not access credentials")):
            with self.assertRaises(FelixError): codex_setup.configure(self.store, "one")
        self.assertEqual(self.config.read_bytes(), raw)
        self.request.assert_not_called()

    def test_network_or_native_store_failure_leaves_config_unchanged(self):
        self.config.write_text('model="existing"\n')
        raw = self.config.read_bytes()
        self.request.side_effect = FelixError("Felix returned HTTP 401.")
        with self.assertRaises(FelixError): codex_setup.configure(self.store, "one")
        self.assertEqual(self.config.read_bytes(), raw)
        self.assertFalse((self.root / codex_setup.STATE_FILE).exists())
        with patch.object(self.store, "load", side_effect=FelixError("OS store locked")):
            with self.assertRaises(FelixError): codex_setup.configure(self.store, "one")
        self.assertEqual(self.config.read_bytes(), raw)

    def test_failed_config_write_rolls_back_sidecars_and_keeps_saved_keys(self):
        self.config.write_text('model="existing"\n')
        raw = self.config.read_bytes()
        original = codex_setup.private_write
        def fail(path, data):
            if path == self.config: raise OSError("disk full")
            original(path, data)
        with patch("codex_setup.private_write", side_effect=fail), self.assertRaises(FelixError) as caught:
            codex_setup.configure(self.store, "one")
        self.assertTrue(caught.exception.details["rollback_completed"])
        self.assertEqual(self.config.read_bytes(), raw)
        self.assertFalse((self.root / codex_setup.STATE_FILE).exists())
        self.assertFalse((self.root / "models_felix_agent_one.json").exists())
        self.assertEqual(self.store.load("one")["api_key"], fixtures.TEST_KEY + "_one")

    def test_concurrent_config_edit_is_detected_after_verification(self):
        self.config.write_text('model="existing"\n')
        self.request.side_effect = lambda *_args, **_kwargs: self.config.write_text('model="edited"\n')
        with self.assertRaises(FelixError): codex_setup.configure(self.store, "one")
        self.assertEqual(self.config.read_text(), 'model="edited"\n')

    def test_connection_rotation_during_verification_stops_setup(self):
        self.config.write_text('model="existing"\n')
        self.request.side_effect = lambda *_args, **_kwargs: self.store.save("one", "https://replacement.example", fixtures.TEST_KEY + "_rotated")
        with self.assertRaises(FelixError): codex_setup.configure(self.store, "one")
        self.assertEqual(self.config.read_text(), 'model="existing"\n')

    def test_only_selected_connection_credential_is_read(self):
        with patch.object(self.store, "load", wraps=self.store.load) as load:
            codex_setup.configure(self.store, "two")
        self.assertEqual({call.args[0] for call in load.call_args_list}, {"two"})

    @unittest.skipIf(os.name == "nt", "Symlink creation requires Windows permissions")
    def test_config_symlink_is_rejected(self):
        target = self.home / "sensitive.toml"
        target.write_text('model="existing"\n')
        self.config.symlink_to(target)
        with self.assertRaises(FelixError): codex_setup.configure(self.store, "one")
        self.assertEqual(target.read_text(), 'model="existing"\n')
        self.request.assert_not_called()

    def test_repeated_setup_updates_rotated_os_key_without_losing_original_selection(self):
        self.config.write_text('model_provider="previous"\nmodel="previous-model"\n')
        codex_setup.configure(self.store, "one")
        self.store.save("one", "https://one.example", fixtures.TEST_KEY + "_rotated")
        codex_setup.configure(self.store, "one")
        self.assertEqual(self.document()["model_providers"]["felix-agent-one"]["experimental_bearer_token"], fixtures.TEST_KEY + "_rotated")
        codex_setup.revert(self.store, "one")
        self.assertEqual(self.document()["model_provider"], "previous")

    def test_chooser_lists_connections_without_showing_or_submitting_api_keys(self):
        with codex_setup.setup_server(self.store) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                connection.request("GET", "/")
                response = connection.getresponse()
                document = response.read().decode()
                self.assertIn('value="two"', document)
                self.assertNotIn(fixtures.TEST_KEY, document)
                self.assertNotIn('type="password"', document)
                origin = f"http://127.0.0.1:{server.server_port}"
                headers = {"Content-Type": "application/json", "Origin": origin,
                           "X-Setup-Token": server.setup_url.split("#session=", 1)[1]}
                connection.request("POST", "/api/setup", body=json.dumps({"connection": "two", "auth_mode": "chatgpt", "model_name": "Browser label"}), headers=headers)
                response = connection.getresponse()
                payload = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertNotIn(fixtures.TEST_KEY, payload)
                self.assertEqual(json.loads(payload)["connection"], "two")
                self.assertEqual(json.loads(payload)["model_name"], "Browser label")
                connection.close()
            finally:
                server.shutdown(); thread.join(timeout=2)

    def test_cli_saved_key_setup_and_status_never_emit_keys(self):
        output = io.StringIO()
        with patch("manage.Connections", return_value=self.store), patch("manage.importlib.util.find_spec", return_value=object()), patch("sys.stdout", output):
            self.assertEqual(main(["--connection", "one", "setup-codex", "--reuse-saved-key"]), 0)
            self.assertEqual(main(["codex-status"]), 0)
        self.assertNotIn(fixtures.TEST_KEY, output.getvalue())
        self.assertTrue(all(json.loads(line).get("active") for line in output.getvalue().splitlines()))

    def test_saved_key_activation_requires_explicit_connection_before_runtime_install(self):
        with patch("manage.credential_runtime") as install, patch("sys.stdout", io.StringIO()):
            self.assertEqual(main(["setup-codex", "--reuse-saved-key"]), 1)
        install.assert_not_called()


@unittest.skipUnless(os.environ.get("FELIX_SOURCE_ROOT") and shutil.which("codex"), "Needs FELIX_SOURCE_ROOT and Codex CLI")
class CodexUpstreamTests(fixtures.StateCase):
    codex_mode = True
    setUpClass = classmethod(fixtures.UpstreamContractTests.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.UpstreamContractTests.tearDownClass.__func__)

    def test_generated_config_runs_real_codex_and_local_tool_through_felix(self):
        root = self.home / "codex"
        with patch.dict(os.environ, {"CODEX_HOME": str(root)}):
            result = unified_setup.connect(self.store, "contract", {"base_url": self.fixture["base_url"], "api_key": self.fixture["keys"][0], "client": "codex", "model_name": "Custom Codex"}, auth_mode="api", transport=os.environ.get("FELIX_TEST_TRANSPORT", "websocket"))
        env = {**os.environ, "CODEX_HOME": str(root)}
        env.pop("OPENAI_API_KEY", None)
        env.pop("OPENAI_BASE_URL", None)
        child = subprocess.run([os.environ.get("FELIX_CODEX_BIN", "codex"), "exec", "--ephemeral", "--skip-git-repo-check", "--ignore-rules",
                                "-C", str(self.home), "--json", "-s", "danger-full-access",
                                "Execute the requested tool, then report its result."], env=env, capture_output=True, text=True, timeout=25)
        diagnostic = child.stderr
        for key in self.fixture["keys"]:
            diagnostic = diagnostic.replace(key, "[REDACTED]")
        self.assertEqual(child.returncode, 0, diagnostic[-4000:])
        self.assertIn("FELIX_CODEX_TOOL_OK", child.stdout)
        self.assertIn("FELIX_CODEX_SETUP_OK", child.stdout)
        self.assertTrue(result["active"])
        stats = json.loads(Path(self.fixture["stats_path"]).read_text())
        if result["transport"] == "websocket":
            self.assertGreater(stats["websocketUpgrades"], 0)
            self.assertEqual(stats["httpResponses"], 0, "Unexpected HTTP fallback")
        else:
            self.assertEqual(stats["websocketUpgrades"], 0)
            self.assertGreater(stats["httpResponses"], 0)


if __name__ == "__main__":
    unittest.main()
