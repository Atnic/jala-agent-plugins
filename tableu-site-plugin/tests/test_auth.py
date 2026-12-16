import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import urllib.error

from support import CONNECTION, SITE_RESULT, transport
import tableu_api as cli
import tableu_auth as auth
import tableu_client as http


class SessionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        state = patch.object(auth, "state_dir", return_value=Path(directory.name))
        state.start()
        self.addCleanup(state.stop)

    def memory_store(self, raw=None):
        memory = {"value": raw}
        def operation(method, *args):
            if method == "get_password":
                return memory["value"]
            if method == "set_password":
                memory["value"] = args[0]
            elif method == "delete_password":
                memory["value"] = None
        replacement = patch.object(auth, "store_operation", side_effect=operation)
        replacement.start()
        self.addCleanup(replacement.stop)
        return memory

    def other_site(self):
        other = copy.deepcopy(CONNECTION)
        other.update(site_content_url="other-site", site_id="999",
                     site_luid="99999999-9999-4999-8999-999999999999",
                     cookie="workgroup_session_id=other-session; XSRF-TOKEN=other-xsrf", xsrf_token="other-xsrf")
        return other

    def test_legacy_session_loads_by_actual_site_without_rewriting_native_storage(self):
        raw = json.dumps(CONNECTION)
        memory = self.memory_store(raw)
        self.assertEqual(auth.load_connection("test"), CONNECTION)
        self.assertEqual(auth.list_sites()["sites"][0]["site_content_url"], "test")
        self.assertEqual(memory["value"], raw)
        with self.assertRaises(auth.ApiError):
            auth.load_connection("alias")
        self.assertEqual(memory["value"], raw)

    def test_second_site_preserves_legacy_session_and_refresh_is_site_scoped(self):
        memory = self.memory_store(json.dumps(CONNECTION))
        other = self.other_site()
        auth.save_connection(other)
        self.assertEqual(json.loads(memory["value"])["schema_version"], 2)
        self.assertEqual(auth.load_connection("test"), CONNECTION)
        self.assertEqual(auth.load_connection("other-site"), other)
        refreshed = dict(CONNECTION, cookie="workgroup_session_id=refreshed; XSRF-TOKEN=xsrf-secret")
        auth.save_connection(refreshed)
        self.assertEqual(auth.load_connection("test"), refreshed)
        self.assertEqual(auth.load_connection("other-site"), other)
        listed = json.dumps(auth.list_sites())
        self.assertNotIn("other-session", listed)
        self.assertNotIn("xsrf-secret", listed)
        self.assertEqual(len(auth.list_sites()["sites"]), 2)

    def test_site_removal_keeps_other_sessions_and_last_removal_deletes_native_value(self):
        memory = self.memory_store()
        auth.save_connection(CONNECTION)
        auth.save_connection(self.other_site())
        result = auth.forget("test")
        self.assertEqual(result["site_content_url"], "test")
        self.assertEqual(auth.load_connection("other-site"), self.other_site())
        with self.assertRaises(auth.ApiError):
            auth.load_connection("test")
        auth.forget("other-site")
        self.assertIsNone(memory["value"])
        self.assertEqual(auth.list_sites()["sites"], [])

    def test_origin_collision_and_alias_registry_preserve_existing_storage(self):
        raw = json.dumps(CONNECTION)
        memory = self.memory_store(raw)
        with self.assertRaises(auth.ApiError):
            auth.save_connection(dict(CONNECTION, origin="https://another.online.tableau.com"))
        self.assertEqual(memory["value"], raw)
        memory["value"] = json.dumps({"schema_version": 2, "sites": {"alias": CONNECTION}})
        with self.assertRaises(auth.ApiError):
            auth.load_connection("alias")

    def test_failed_multi_site_readback_restores_every_saved_site(self):
        original = json.dumps({"schema_version": 2, "sites": {"test": CONNECTION, "other-site": self.other_site()}})
        memory = {"value": original}
        def operation(method, *args):
            if method == "get_password":
                return original if memory["value"] == original else "broken-readback"
            if method == "set_password":
                memory["value"] = args[0]
        with patch.object(auth, "store_operation", side_effect=operation), self.assertRaises(auth.ApiError):
            auth.save_connection(dict(CONNECTION, cookie="workgroup_session_id=refreshed; XSRF-TOKEN=xsrf-secret"))
        self.assertEqual(memory["value"], original)

    def test_site_mutations_hold_a_process_lock_before_read_modify_write(self):
        with auth.site_store_lock(), patch.object(auth, "store_operation") as store:
            with self.assertRaises(auth.ApiError) as caught:
                auth.save_connection(CONNECTION)
        self.assertEqual(caught.exception.kind, "site_store_busy")
        store.assert_not_called()

    def test_unverifiable_rollback_reports_uncertainty_without_exposing_sessions(self):
        original = json.dumps(CONNECTION)
        calls = {"reads": 0}
        def operation(method, *args):
            if method == "get_password":
                calls["reads"] += 1
                return original if calls["reads"] == 1 else "unverifiable"
        with patch.object(auth, "store_operation", side_effect=operation), self.assertRaises(auth.ApiError) as caught:
            auth.save_connection(self.other_site())
        self.assertTrue(caught.exception.uncertain)
        self.assertNotIn(CONNECTION["cookie"], str(caught.exception))

    def test_cli_requires_site_before_secrets_or_http_and_site_list_is_local(self):
        for args in (["flows"], ["status"], ["sites", "remove"], ["import-session"], ["import-curl", "--clipboard"]):
            with self.subTest(args=args), patch.object(cli, "load_connection") as load, \
                    patch.object(cli, "read_clipboard") as clipboard, patch.object(cli.Client, "request") as request, \
                    patch("sys.stderr", new_callable=io.StringIO):
                self.assertEqual(cli.main(args), 1)
                load.assert_not_called()
                clipboard.assert_not_called()
                request.assert_not_called()
        self.memory_store(json.dumps(CONNECTION))
        with patch("sys.stdout", new_callable=io.StringIO) as output, patch.object(cli.Client, "request") as request:
            self.assertEqual(cli.main(["sites", "list"]), 0)
        self.assertEqual(json.loads(output.getvalue())["sites"][0]["site_content_url"], "test")
        request.assert_not_called()

    def test_import_rejects_alias_before_verification_or_saving(self):
        value = {"request_url": CONNECTION["origin"] + "/vizportal/api/web/v1/getSessionInfo",
                 "site_url": CONNECTION["origin"] + "/#/site/test/home",
                 "cookie": CONNECTION["cookie"], "xsrf_token": CONNECTION["xsrf_token"]}
        with patch.object(http.Client, "rpc") as request, patch.object(http, "save_connection") as save:
            with self.assertRaises(auth.ApiError) as caught:
                http.import_session(value, "alias")
            self.assertEqual(caught.exception.kind, "site_mismatch")
            request.assert_not_called()
            save.assert_not_called()

    def test_cli_uses_selected_sites_cookie_and_expired_site_does_not_affect_another(self):
        memory = self.memory_store()
        other = self.other_site()
        auth.save_connection(CONNECTION)
        auth.save_connection(other)
        original = memory["value"]
        expired = MagicMock()
        expired.open.side_effect = urllib.error.HTTPError("unused", 401, "Unauthorized", {}, io.BytesIO(b"{}"))
        active = transport({"result": {"site": {"id": other["site_id"], "luid": other["site_luid"], "urlName": "other-site"}}})
        def client(connection):
            return http.Client(connection, expired if connection["site_content_url"] == "test" else active)
        with patch.object(cli, "Client", side_effect=client), \
                patch("sys.stdout", new_callable=io.StringIO) as output, patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(cli.main(["--site", "test", "status", "--verify"]), 1)
            self.assertEqual(cli.main(["--site", "other-site", "status", "--verify"]), 0)
        self.assertEqual(json.loads(output.getvalue())["site_content_url"], "other-site")
        self.assertEqual(active.open.call_args.args[0].get_header("Cookie"), other["cookie"])
        self.assertEqual(expired.open.call_args.args[0].get_header("Cookie"), CONNECTION["cookie"])
        self.assertEqual(memory["value"], original)

    def test_import_site_url_mismatch_stops_before_clipboard_access(self):
        with patch.object(cli, "read_clipboard") as clipboard, patch("sys.stderr", new_callable=io.StringIO):
            self.assertEqual(cli.main(["--site", "other-site", "import-curl", "--clipboard"]), 1)
        clipboard.assert_not_called()

    def test_capture_verifies_site_before_replacing_saved_secret(self):
        value = {"request_url": CONNECTION["origin"] + "/vizportal/api/web/v1/getSessionInfo",
                 "site_url": CONNECTION["origin"] + "/#/site/test/home",
                 "cookie": CONNECTION["cookie"] + "; tracking=unused", "xsrf_token": "xsrf-secret"}
        with patch.object(http.Client, "rpc", return_value=SITE_RESULT), patch.object(http, "save_connection") as save:
            result = http.import_session(value, "test")
        self.assertEqual(save.call_args.args[0], CONNECTION)
        self.assertNotIn("session-secret", json.dumps(result))
        with patch.object(http.Client, "rpc", return_value={"site": {"urlName": "other"}}), patch.object(http, "save_connection") as save:
            with self.assertRaises(auth.ApiError):
                http.import_session(value, "test")
            save.assert_not_called()

    def test_failed_verification_preserves_old_connection(self):
        with patch.object(http.Client, "rpc", side_effect=auth.ApiError("expired")), patch.object(http, "save_connection") as save:
            with self.assertRaises(auth.ApiError):
                http.import_session({"request_url": CONNECTION["origin"] + "/vizportal/api/web/v1/getSessionInfo",
                                     "site_url": CONNECTION["origin"] + "/#/site/test/home",
                                     "cookie": CONNECTION["cookie"], "xsrf_token": "xsrf-secret"}, "test")
            save.assert_not_called()

    def test_native_store_has_no_plaintext_fallback(self):
        store = MagicMock()
        store.get_password.side_effect = RuntimeError("session-secret")
        with patch.object(auth, "credential_store", return_value=store):
            with self.assertRaises(auth.ApiError) as caught:
                auth.load_connection("test")
        self.assertNotIn("session-secret", str(caught.exception))

    def test_save_readback_failure_restores_previous_secret(self):
        original = json.dumps(CONNECTION, sort_keys=True)
        memory = {"value": original}
        def call(method, *args):
            if method == "set_password":
                memory["value"] = args[0]
            elif method == "get_password":
                return memory["value"] if memory["value"] == original else "broken"
        with patch.object(auth, "store_operation", side_effect=call), self.assertRaises(auth.ApiError):
            auth.save_connection(CONNECTION)
        self.assertEqual(memory["value"], original)

    def test_ansi_curl_unicode_is_decoded_without_shell_execution(self):
        source = ("curl --url 'https://example.online.tableau.com/vizportal/api/web/v1/getSessionInfo' "
                  "-b $'workgroup_session_id=session\\u0021; XSRF-TOKEN=xsrf\\u0021' "
                  "-H $'x-xsrf-token: xsrf\\u0021' --data-raw '{\"method\":\"getSessionInfo\",\"params\":{}}'")
        with patch.object(auth.subprocess, "run") as execute:
            result = auth.parse_curl(source)
        self.assertEqual(result["xsrf_token"], "xsrf!")
        self.assertIn("session!", result["cookie"])
        execute.assert_not_called()

    def test_curl_handoff_rejects_shell_programs_cookie_files_and_writes(self):
        for source in ("curl 'https://example.com'; touch file", "curl -b @cookies --url https://example.com",
                       "curl --url https://example.com --data-raw '{\"method\":\"runFlows\",\"params\":{}}'",
                       "curl --url https://example.com --url https://other.com"):
            with self.subTest(source=source), self.assertRaises(auth.ApiError):
                auth.parse_curl(source)

    def test_mismatched_xsrf_rejected(self):
        with self.assertRaises(auth.ApiError):
            auth.cookie_pair(CONNECTION["cookie"], "wrong")

    def test_secret_output_redacts_echoes_and_credential_fields(self):
        result = http.safe_output({"message": "echo session-secret xsrf-secret", "password": "db-password",
                                   "nextPageToken": "opaque-pagination", "serverKeychain": "hidden",
                                   "encryptionDataKey": "hidden-key", "sessionId": "other-session"}, CONNECTION)
        self.assertNotIn("session-secret", json.dumps(result))
        self.assertNotIn("db-password", json.dumps(result))
        self.assertEqual(result["nextPageToken"], "opaque-pagination")
        self.assertEqual(result["serverKeychain"], "<redacted>")
        self.assertNotIn("hidden-key", json.dumps(result))
        self.assertNotIn("other-session", json.dumps(result))
