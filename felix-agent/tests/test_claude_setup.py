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
        self.desktop = self.home / "claude-desktop" / "configLibrary"
        self.settings = self.root / "settings.json"
        self.store.save("one", "https://one.example", fixtures.TEST_KEY + "_one")
        self.store.save("two", "https://two.example/felix", fixtures.TEST_KEY + "_two")
        self.environment = patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(self.root),
                                                  "CLAUDE_DESKTOP_CONFIG_DIR": str(self.desktop)})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.calls = []

        def fake_request(name, **kwargs):
            # Default: older server without the /anthropic mount (legacy fallback path).
            self.calls.append((name, kwargs))
            if name == "anthropic.models.list":
                raise FelixError("Felix returned HTTP 404 for anthropic.models.list.", status=404,
                                 error_type="not_found_error", operation="anthropic.models.list")
            if name == "agents.get":
                return {"id": "agent_felix", "model": "configured-model-x"}
            if name == "messages.count_tokens":
                raise FelixError("Felix returned HTTP 400 for messages.count_tokens.",
                                 status=400, error_type="invalid_request_error",
                                 operation="messages.count_tokens")
            raise AssertionError("unexpected operation " + name)

        self.fake_request = fake_request

        self.network = patch("claude_setup.Client.request", side_effect=fake_request)
        self.request = self.network.start()
        self.addCleanup(self.network.stop)

    def settings_doc(self):
        return json.loads(self.settings.read_text())

    def anthropic_request(self, name, **kwargs):
        self.calls.append((name, kwargs))
        if name == "anthropic.models.list":
            return {"object": "list", "data": [{"id": "claude-felix", "type": "model"}], "has_more": False}
        if name == "anthropic.count_tokens":
            raise FelixError("Felix returned HTTP 400 for anthropic.count_tokens.",
                             status=400, error_type="invalid_request_error",
                             operation="anthropic.count_tokens")
        raise AssertionError("unexpected operation " + name)

    def test_configure_writes_env_and_preserves_other_settings(self):
        self.settings.write_text(json.dumps({
            "model": "keep-me",
            "env": {"OTHER_SETTING": "keep", "ANTHROPIC_MODEL": "user-old-model"},
        }))
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            result = claude_setup.configure(self.store, "two")
        env = self.settings_doc()["env"]
        # Connection URL https://two.example/felix normalizes to .../felix/v1; the
        # /anthropic mount goes after the mount root, and Claude appends /v1/messages.
        self.assertEqual(env["ANTHROPIC_BASE_URL"], "https://two.example/felix/anthropic")
        self.assertEqual(env["ANTHROPIC_AUTH_TOKEN"], fixtures.TEST_KEY + "_two")
        self.assertEqual(env["ANTHROPIC_MODEL"], "claude-felix")
        self.assertEqual(env["ANTHROPIC_SMALL_FAST_MODEL"], "claude-felix")
        self.assertEqual(env["CLAUDE_CODE_AUTO_COMPACT_WINDOW"], "1000000")
        self.assertNotIn("DISABLE_AUTO_COMPACT", env)
        self.assertEqual(env["OTHER_SETTING"], "keep")
        self.assertEqual(self.settings_doc()["model"], "keep-me")
        self.assertEqual(result["model"], "claude-felix")
        self.assertTrue(result["active"])
        self.assertIn("stable across server model changes", result["note"])
        self.assertIn("CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000", result["note"])
        self.assertIn("manual /compact still works", result["note"])
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        self.assertNotIn(fixtures.TEST_KEY, (self.root / claude_setup.STATE_FILE).read_text())
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(self.settings.stat().st_mode), 0o600)
        # Model listing first, then a no-work count_tokens probe carrying the advertised ID.
        self.assertEqual([name for name, _ in self.calls], ["anthropic.models.list", "anthropic.count_tokens"])
        probe = self.calls[1][1]["body"]
        self.assertEqual(probe["model"], "claude-felix")
        status = claude_setup.status()
        self.assertEqual(status["base_url"], "https://two.example/felix/anthropic")
        self.assertEqual(status["model"], "claude-felix")
        self.assertTrue(status["active"])

    def test_legacy_fallback_when_server_has_no_anthropic_mount(self):
        result = claude_setup.configure(self.store, "one")
        env = self.settings_doc()["env"]
        self.assertEqual(env["ANTHROPIC_BASE_URL"], "https://one.example")
        self.assertEqual(env["ANTHROPIC_MODEL"], "configured-model-x")
        self.assertEqual(env["ANTHROPIC_SMALL_FAST_MODEL"], "configured-model-x")
        self.assertEqual(env["CLAUDE_CODE_AUTO_COMPACT_WINDOW"], "1000000")
        self.assertNotIn("DISABLE_AUTO_COMPACT", env)
        self.assertIn("older server has no /anthropic mount", result["note"])
        self.assertIn("CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000", result["note"])
        self.assertEqual([name for name, _ in self.calls],
                         ["anthropic.models.list", "agents.get", "messages.count_tokens"])

    def test_models_listing_must_advertise_exactly_one_model(self):
        self.settings.write_text("{}\n")
        for data in ([], [{"id": "claude-felix"}, {"id": "other"}]):
            def fake(name, **kwargs):
                if name == "anthropic.models.list":
                    return {"object": "list", "data": data}
                raise AssertionError("unexpected operation " + name)
            with patch("claude_setup.Client.request", side_effect=fake):
                with self.assertRaises(FelixError) as caught:
                    claude_setup.configure(self.store, "one")
            self.assertIn("exactly one model", str(caught.exception))
            self.assertEqual(self.settings.read_text(), "{}\n")
            self.assertFalse((self.root / claude_setup.STATE_FILE).exists())

    def test_rerun_migrates_legacy_install_and_revert_restores_originals(self):
        original_env = {"ANTHROPIC_MODEL": "orig-model", "OTHER_SETTING": "keep"}
        self.settings.write_text(json.dumps({"env": dict(original_env)}))
        claude_setup.configure(self.store, "one")  # legacy-shaped install
        self.assertEqual(self.settings_doc()["env"]["ANTHROPIC_MODEL"], "configured-model-x")
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            claude_setup.configure(self.store, "one")  # migrate to /anthropic values
        env = self.settings_doc()["env"]
        self.assertEqual(env["ANTHROPIC_BASE_URL"], "https://one.example/anthropic")
        self.assertEqual(env["ANTHROPIC_MODEL"], "claude-felix")
        result = claude_setup.revert(self.store, "one")
        self.assertTrue(result["reverted"])
        self.assertEqual(self.settings_doc().get("env", {}), original_env)
        self.assertFalse(claude_setup.status()["configured"])

    def test_pre_messages_instance_is_refused_before_writing(self):
        original = '{"env": {"OTHER_SETTING": "keep"}}\n'
        self.settings.write_text(original)

        def legacy_request(name, **kwargs):
            self.calls.append((name, kwargs))
            if name == "anthropic.models.list":
                raise FelixError("Felix returned HTTP 404 for anthropic.models.list.", status=404,
                                 error_type="not_found_error", operation="anthropic.models.list")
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
            if name == "anthropic.models.list":
                raise FelixError("Felix returned HTTP 404 for anthropic.models.list.", status=404,
                                 error_type="not_found_error", operation="anthropic.models.list")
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
        probe = next(kwargs["body"] for name, kwargs in self.calls if name == "messages.count_tokens")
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
        # unified_setup.Client and claude_setup.Client are the same class: dispatch by operation.
        def dispatch(name, **_kwargs):
            if name == "anthropic.models.list":
                raise FelixError("Felix returned HTTP 404 for anthropic.models.list.", status=404,
                                 error_type="not_found_error", operation="anthropic.models.list")
            if name == "messages.count_tokens":
                raise FelixError("Felix returned HTTP 400 for messages.count_tokens.", status=400,
                                 error_type="invalid_request_error", operation="messages.count_tokens")
            return {"id": "agent_felix", "model": "configured-model-x"}
        with patch("unified_setup.Client.request", side_effect=dispatch):
            result = unified_setup.connect(self.store, "one", payload)
        self.assertEqual(result["client"], "claude")
        self.assertEqual(result["model"], "configured-model-x")
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        self.assertEqual(self.settings_doc()["env"]["ANTHROPIC_AUTH_TOKEN"], fixtures.TEST_KEY)

    def test_desktop_values_anthropic_and_legacy(self):
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            values = claude_setup.desktop_values(self.store.load("two"))
        self.assertTrue(values["supported"])
        self.assertEqual(values["anthropic_base_url"], "https://two.example/felix/anthropic")
        self.assertEqual(values["model_id"], "claude-felix")
        self.assertEqual(values["model_entry"], {"name": "claude-felix", "labelOverride": "Felix",
                                                 "supports1m": True, "prefer1m": True})
        self.assertEqual(values["auth_scheme"], "Bearer")
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(values))
        legacy = claude_setup.desktop_values(self.store.load("one"))  # default fake: legacy fallback
        self.assertFalse(legacy["supported"])
        self.assertEqual(legacy["legacy_base_url"], "https://one.example")
        self.assertEqual(legacy["model_id"], "configured-model-x")
        self.assertIn("0027fbb6", legacy["server_requirement"])

    def desktop_meta(self, entries, applied_id):
        self.desktop.mkdir(parents=True, exist_ok=True)
        meta = {"appliedId": applied_id, "entries": entries}
        (self.desktop / "_meta.json").write_text(json.dumps(meta, indent=2) + "\n")
        return meta

    def test_desktop_setup_creates_profile_and_revert_removes_it(self):
        other_id = "a8688b3b-4eb7-4621-87b8-b7112ce7db57"
        other_profile = {"inferenceProvider": "gateway", "inferenceGatewayBaseUrl": "https://other.example"}
        self.desktop.mkdir(parents=True)
        app_config_path = self.desktop.parent / "claude_desktop_config.json"
        original_app_config = {"deploymentMode": "1p", "preferences": {"keep": True}}
        app_config_path.write_text(json.dumps(original_app_config, indent=2) + "\n")
        (self.desktop / (other_id + ".json")).write_text(json.dumps(other_profile) + "\n")
        original_meta = self.desktop_meta([{"id": other_id, "name": "Other"}], other_id)
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            result = claude_setup.configure_desktop(self.store, "two")
        profile_id = result["profile_id"]
        profile_path = self.desktop / (profile_id + ".json")
        profile = json.loads(profile_path.read_text())
        self.assertEqual(result["connection"], "two")
        self.assertEqual(result["model"], "claude-felix")
        self.assertEqual(result["base_url"], "https://two.example/felix/anthropic")
        self.assertTrue(result["active"])
        self.assertTrue(result["restart_claude_desktop"])
        self.assertIn("1M context window", result["note"])
        self.assertEqual(profile, {
            "inferenceProvider": "gateway",
            "inferenceCredentialKind": "static",
            "inferenceGatewayBaseUrl": "https://two.example/felix/anthropic",
            "inferenceGatewayAuthScheme": "bearer",
            "inferenceGatewayApiKey": fixtures.TEST_KEY + "_two",
            "inferenceModels": [{"name": "claude-felix", "labelOverride": "Felix",
                                 "supports1m": True, "prefer1m": True}],
        })
        meta = json.loads((self.desktop / "_meta.json").read_text())
        self.assertEqual(meta["appliedId"], profile_id)
        self.assertEqual(meta["entries"], [{"id": other_id, "name": "Other"},
                                            {"id": profile_id, "name": "Felix"}])
        self.assertEqual(json.loads(app_config_path.read_text()),
                         {"deploymentMode": "3p", "preferences": {"keep": True}})
        self.assertEqual(json.loads((self.desktop / (other_id + ".json")).read_text()), other_profile)
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        state = json.loads((self.desktop.parent / claude_setup.DESKTOP_STATE_FILE).read_text())
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(state))
        self.assertNotIn("inferenceGatewayApiKey", state["applied"])
        self.assertEqual(state["connection"], "two")
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(profile_path.stat().st_mode), 0o600)
        status = claude_setup.desktop_status()
        self.assertEqual(status["connection"], "two")
        self.assertEqual(status["profile_id"], profile_id)
        self.assertEqual(status["base_url"], "https://two.example/felix/anthropic")
        self.assertEqual(status["model"], "claude-felix")
        self.assertTrue(status["configured"])
        self.assertTrue(status["active"])
        self.assertTrue(status["credential_in_config"])
        self.assertEqual(status["deployment_mode"], "3p")
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(status))
        reverted = claude_setup.revert_desktop(self.store, "two")
        self.assertTrue(reverted["reverted"])
        self.assertTrue(reverted["profile_removed"])
        self.assertFalse(reverted["restored_profile"])
        self.assertFalse(reverted["restored_meta_entry"])
        self.assertTrue(reverted["restored_deployment_mode"])
        self.assertFalse(profile_path.exists())
        self.assertEqual(json.loads((self.desktop / "_meta.json").read_text()), original_meta)
        self.assertEqual(json.loads(app_config_path.read_text()), original_app_config)
        self.assertTrue((self.desktop / (other_id + ".json")).exists())
        self.assertFalse(claude_setup.desktop_status()["configured"])
        self.assertFalse(claude_setup.revert_desktop(self.store, "two")["reverted"])

    def test_desktop_setup_reuses_existing_empty_profile_and_restores_it(self):
        other_id = "a8688b3b-4eb7-4621-87b8-b7112ce7db57"
        felix_id = "6ae263d4-c00d-4a2d-bf2a-a9242db1da6e"
        original_meta = self.desktop_meta([
            {"id": other_id, "name": "Other"},
            {"id": felix_id, "name": "Felix Agent"},
        ], other_id)
        (self.desktop / (felix_id + ".json")).write_text("{}")
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            result = claude_setup.configure_desktop(self.store, "one")
        self.assertEqual(result["profile_id"], felix_id)
        self.assertEqual(result["profile_name"], "Felix")
        meta = json.loads((self.desktop / "_meta.json").read_text())
        self.assertEqual(meta["appliedId"], felix_id)
        self.assertEqual(meta["entries"], [{"id": other_id, "name": "Other"},
                                            {"id": felix_id, "name": "Felix"}])
        self.assertEqual(json.loads((self.desktop / (felix_id + ".json")).read_text())["inferenceModels"][0]["supports1m"], True)
        app_config_path = self.desktop.parent / "claude_desktop_config.json"
        self.assertEqual(json.loads(app_config_path.read_text()), {"deploymentMode": "3p"})
        reverted = claude_setup.revert_desktop(self.store, "one")
        self.assertTrue(reverted["reverted"])
        self.assertTrue(reverted["restored_profile"])
        self.assertTrue(reverted["restored_meta_entry"])
        self.assertEqual(json.loads((self.desktop / (felix_id + ".json")).read_text()), {})
        self.assertEqual(json.loads((self.desktop / "_meta.json").read_text()), original_meta)
        self.assertFalse(app_config_path.exists())

    def test_desktop_setup_switches_connection_and_revert_restores_absent_meta(self):
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            first = claude_setup.configure_desktop(self.store, "one")
            second = claude_setup.configure_desktop(self.store, "two")
        profile_path = self.desktop / (first["profile_id"] + ".json")
        self.assertEqual(first["profile_id"], second["profile_id"])
        profile = json.loads(profile_path.read_text())
        self.assertEqual(profile["inferenceGatewayBaseUrl"], "https://two.example/felix/anthropic")
        self.assertEqual(profile["inferenceGatewayApiKey"], fixtures.TEST_KEY + "_two")
        self.assertEqual(claude_setup.desktop_status()["connection"], "two")
        reverted = claude_setup.revert_desktop(self.store, "two")
        self.assertTrue(reverted["reverted"])
        self.assertFalse(profile_path.exists())
        self.assertFalse((self.desktop / "_meta.json").exists())

    def test_desktop_setup_refuses_existing_nonempty_profile_without_ownership(self):
        felix_id = "6ae263d4-c00d-4a2d-bf2a-a9242db1da6e"
        self.desktop_meta([{"id": felix_id, "name": "Felix"}], felix_id)
        original = {"inferenceProvider": "gateway", "inferenceGatewayApiKey": "existing-secret"}
        (self.desktop / (felix_id + ".json")).write_text(json.dumps(original))
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            with self.assertRaises(FelixError) as caught:
                claude_setup.configure_desktop(self.store, "one")
        self.assertIn("already exists", str(caught.exception))
        self.assertEqual(json.loads((self.desktop / (felix_id + ".json")).read_text()), original)
        self.assertFalse((self.desktop.parent / claude_setup.DESKTOP_STATE_FILE).exists())

    def test_desktop_setup_refuses_server_without_anthropic_mount(self):
        with self.assertRaises(FelixError) as caught:
            claude_setup.configure_desktop(self.store, "one")
        self.assertIn("/anthropic mount", str(caught.exception))
        self.assertFalse((self.desktop / "_meta.json").exists())

    def test_desktop_revert_preserves_user_customized_profile(self):
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            result = claude_setup.configure_desktop(self.store, "one")
        profile_path = self.desktop / (result["profile_id"] + ".json")
        profile = json.loads(profile_path.read_text())
        profile["inferenceModels"][0]["prefer1m"] = False
        profile_path.write_text(json.dumps(profile))
        before = profile_path.read_text()
        reverted = claude_setup.revert_desktop(self.store, "one")
        self.assertFalse(reverted["reverted"])
        self.assertTrue(reverted["retained_custom_profile"])
        self.assertEqual(profile_path.read_text(), before)
        self.assertFalse(claude_setup.desktop_status()["active"])

    def test_desktop_status_and_revert_accept_desktop_sealed_key(self):
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            result = claude_setup.configure_desktop(self.store, "one")
        profile_path = self.desktop / (result["profile_id"] + ".json")
        profile = json.loads(profile_path.read_text())
        profile["inferenceGatewayApiKey"] = "__sealed__:v1:app-encrypted-value"
        profile_path.write_text(json.dumps(profile, indent=2) + "\n")
        status = claude_setup.desktop_status()
        self.assertTrue(status["configured"])
        self.assertTrue(status["active"])
        self.assertTrue(status["credential_in_config"])
        reverted = claude_setup.revert_desktop(self.store, "one")
        self.assertTrue(reverted["reverted"])
        self.assertTrue(reverted["profile_removed"])
        self.assertFalse(profile_path.exists())

    def test_desktop_status_inactive_when_app_config_opens_default_mode(self):
        with patch("claude_setup.Client.request", side_effect=self.anthropic_request):
            claude_setup.configure_desktop(self.store, "one")
        app_config_path = self.desktop.parent / "claude_desktop_config.json"
        app_config = json.loads(app_config_path.read_text())
        app_config["deploymentMode"] = "1p"
        app_config_path.write_text(json.dumps(app_config, indent=2) + "\n")
        status = claude_setup.desktop_status()
        self.assertTrue(status["configured"])
        self.assertFalse(status["active"])
        self.assertEqual(status["deployment_mode"], "1p")

    def test_desktop_setup_uses_advertised_agent_name(self):
        def named_request(name, **kwargs):
            self.calls.append((name, kwargs))
            if name == "anthropic.models.list":
                return {"object": "list", "has_more": False,
                        "data": [{"id": "claude-felix", "type": "model", "display_name": "Jali"}]}
            if name == "anthropic.count_tokens":
                raise FelixError("Felix returned HTTP 400 for anthropic.count_tokens.", status=400,
                                 error_type="invalid_request_error", operation="anthropic.count_tokens")
            raise AssertionError("unexpected operation " + name)

        with patch("claude_setup.Client.request", side_effect=named_request):
            result = claude_setup.configure_desktop(self.store, "one")
            values = claude_setup.desktop_values(self.store.load("one"))
        self.assertEqual(result["profile_name"], "Jali")
        self.assertEqual(values["agent_name"], "Jali")
        self.assertEqual(values["model_entry"]["labelOverride"], "Jali")
        profile = json.loads((self.desktop / (result["profile_id"] + ".json")).read_text())
        self.assertEqual(profile["inferenceModels"][0]["labelOverride"], "Jali")
        meta = json.loads((self.desktop / "_meta.json").read_text())
        self.assertIn({"id": result["profile_id"], "name": "Jali"}, meta["entries"])
        self.assertIn("with the Jali profile applied", result["note"])
        self.assertEqual(claude_setup.desktop_status()["profile_name"], "Jali")


if __name__ == "__main__":
    unittest.main()
