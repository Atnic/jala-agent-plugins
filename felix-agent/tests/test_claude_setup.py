"""Claude Code provider lifecycle with private temporary homes and fake contracts."""

import json
import os
import stat
import unittest
from unittest.mock import patch

import test_agents_api as fixtures
import claude_setup
import unified_setup
from runtime import FelixError


class ClaudeSetupTests(fixtures.StateCase):
    def setUp(self):
        super().setUp()
        self.root = self.home / "claude"
        self.root.mkdir()
        self.settings = self.root / "settings.json"
        self.store.save("one", "https://one.example", fixtures.TEST_KEY + "_one")
        self.store.save("two", "https://two.example/felix", fixtures.TEST_KEY + "_two")
        self.environment = patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(self.root)})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.calls = []

        def fake_request(name, **kwargs):
            self.calls.append((name, kwargs))
            if name == "agents.get":
                return {"id": "agent_felix", "model": "configured-model-x"}
            if name == "messages.count_tokens":
                raise FelixError("Felix returned HTTP 400 for messages.count_tokens.",
                                 status=400, error_type="invalid_request_error",
                                 operation="messages.count_tokens")
            raise AssertionError("unexpected operation " + name)

        self.network = patch("claude_setup.Client.request", side_effect=fake_request)
        self.request = self.network.start()
        self.addCleanup(self.network.stop)

    def settings_doc(self):
        return json.loads(self.settings.read_text())

    def test_configure_writes_env_and_preserves_other_settings(self):
        self.settings.write_text(json.dumps({
            "model": "keep-me",
            "env": {"OTHER_SETTING": "keep", "ANTHROPIC_MODEL": "user-old-model"},
        }))
        result = claude_setup.configure(self.store, "two")
        env = self.settings_doc()["env"]
        # Connection URL https://two.example/felix normalizes to .../felix/v1; Claude appends /v1/messages itself.
        self.assertEqual(env["ANTHROPIC_BASE_URL"], "https://two.example/felix")
        self.assertEqual(env["ANTHROPIC_AUTH_TOKEN"], fixtures.TEST_KEY + "_two")
        self.assertEqual(env["ANTHROPIC_MODEL"], "configured-model-x")
        self.assertEqual(env["ANTHROPIC_SMALL_FAST_MODEL"], "configured-model-x")
        self.assertEqual(env["OTHER_SETTING"], "keep")
        self.assertEqual(self.settings_doc()["model"], "keep-me")
        self.assertEqual(result["model"], "configured-model-x")
        self.assertTrue(result["active"])
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        self.assertNotIn(fixtures.TEST_KEY, (self.root / claude_setup.STATE_FILE).read_text())
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(self.settings.stat().st_mode), 0o600)
        # Discovery first, then a no-work count_tokens probe carrying the configured model.
        self.assertEqual([name for name, _ in self.calls], ["agents.get", "messages.count_tokens"])
        probe = self.calls[1][1]["body"]
        self.assertEqual(probe["model"], "configured-model-x")

    def test_pre_messages_instance_is_refused_before_writing(self):
        original = '{"env": {"OTHER_SETTING": "keep"}}\n'
        self.settings.write_text(original)

        def legacy_request(name, **kwargs):
            self.calls.append((name, kwargs))
            if name == "agents.get":
                return {"id": "agent_felix", "model": "configured-model-x"}
            raise FelixError("Felix returned HTTP 404 for messages.count_tokens.", status=404,
                             error_type="not_found_error", operation="messages.count_tokens")

        with patch("claude_setup.Client.request", side_effect=legacy_request):
            with self.assertRaises(FelixError) as caught:
                claude_setup.configure(self.store, "one")
        self.assertIn("Messages API", str(caught.exception))
        self.assertEqual(self.settings.read_text(), original)
        self.assertFalse((self.root / claude_setup.STATE_FILE).exists())

    def test_unrelated_400_does_not_prove_messages_route(self):
        self.settings.write_text("{}\n")

        def gateway_request(name, **kwargs):
            if name == "agents.get":
                return {"id": "agent_felix", "model": "configured-model-x"}
            raise FelixError("Felix returned HTTP 400 for messages.count_tokens.", status=400,
                             error_type="api_error", operation="messages.count_tokens")

        with patch("claude_setup.Client.request", side_effect=gateway_request):
            with self.assertRaises(FelixError) as caught:
                claude_setup.configure(self.store, "one")
        self.assertIn("Could not verify", str(caught.exception))
        self.assertEqual(self.settings.read_text(), "{}\n")

    def test_probe_body_carries_no_count_tokens_foreign_fields(self):
        claude_setup.configure(self.store, "one")
        probe = self.calls[1][1]["body"]
        self.assertEqual(set(probe), {"model", "messages"})

    def test_switch_then_revert_restores_original_env(self):
        self.settings.write_text(json.dumps({"env": {"ANTHROPIC_MODEL": "orig-model", "OTHER_SETTING": "keep"}}))
        claude_setup.configure(self.store, "one")
        claude_setup.configure(self.store, "two")
        self.assertEqual(claude_setup.status()["connection"], "two")
        self.assertTrue(claude_setup.status()["active"])
        self.assertFalse(claude_setup.status("one")["active"])
        result = claude_setup.revert(self.store, "two")
        self.assertTrue(result["reverted"])
        env = self.settings_doc().get("env", {})
        self.assertEqual(env, {"ANTHROPIC_MODEL": "orig-model", "OTHER_SETTING": "keep"})
        self.assertFalse(claude_setup.status()["configured"])
        self.assertFalse(claude_setup.revert(self.store, "two")["reverted"])
        self.assertEqual(self.store.load("two")["api_key"], fixtures.TEST_KEY + "_two")

    def test_customized_env_after_setup_is_preserved_on_revert(self):
        self.settings.write_text("{}\n")
        claude_setup.configure(self.store, "one")
        doc = self.settings_doc()
        doc["env"]["ANTHROPIC_MODEL"] = "user-changed"
        self.settings.write_text(json.dumps(doc))
        result = claude_setup.revert(self.store, "one")
        self.assertEqual(result["retained_custom_env_keys"], ["ANTHROPIC_MODEL"])
        self.assertEqual(self.settings_doc()["env"], {"ANTHROPIC_MODEL": "user-changed"})

    def test_status_reports_configuration_without_leaking_token(self):
        self.assertFalse(claude_setup.status()["configured"])
        claude_setup.configure(self.store, "one")
        status = claude_setup.status()
        self.assertEqual(status["connection"], "one")
        self.assertEqual(status["base_url"], "https://one.example")
        self.assertEqual(status["model"], "configured-model-x")
        self.assertTrue(status["credential_in_config"])
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(status))

    def test_prior_token_is_never_persisted_and_revert_removes_applied_token(self):
        prior = "user-prior-token-value"
        self.settings.write_text(json.dumps({"env": {"ANTHROPIC_AUTH_TOKEN": prior}}))
        claude_setup.configure(self.store, "one")
        state_text = (self.root / claude_setup.STATE_FILE).read_text()
        self.assertNotIn(prior, state_text)
        self.assertNotIn(fixtures.TEST_KEY, state_text)
        result = claude_setup.revert(self.store, "one")
        self.assertIn("ANTHROPIC_AUTH_TOKEN", result["restored_env_keys"])
        self.assertNotIn("ANTHROPIC_AUTH_TOKEN", self.settings_doc().get("env", {}))

    def test_missing_configured_model_stops_before_writing(self):
        with patch("claude_setup.Client.request", return_value={"id": "agent_felix", "model": ""}):
            with self.assertRaises(FelixError):
                claude_setup.configure(self.store, "one")
        self.assertFalse(self.settings.exists())

    def test_unified_connect_configures_claude_without_collecting_key_twice(self):
        payload = {"base_url": "https://one.example", "api_key": fixtures.TEST_KEY,
                   "model_name": "Felix", "client": "claude"}
        with patch("unified_setup.Client.request", return_value={"id": "agent_felix", "model": "configured-model-x"}):
            result = unified_setup.connect(self.store, "one", payload)
        self.assertEqual(result["client"], "claude")
        self.assertEqual(result["model"], "configured-model-x")
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        self.assertEqual(self.settings_doc()["env"]["ANTHROPIC_AUTH_TOKEN"], fixtures.TEST_KEY)


if __name__ == "__main__":
    unittest.main()
