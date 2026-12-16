import json
import unittest
from unittest.mock import MagicMock, patch

from support import CONNECTION, SITE_RESULT
import tableu_auth as auth
import tableu_client as http


class SessionTests(unittest.TestCase):
    def test_capture_verifies_site_before_replacing_saved_secret(self):
        value = {"request_url": CONNECTION["origin"] + "/vizportal/api/web/v1/getSessionInfo",
                 "site_url": CONNECTION["origin"] + "/#/site/test/home",
                 "cookie": CONNECTION["cookie"] + "; tracking=unused", "xsrf_token": "xsrf-secret"}
        with patch.object(http.Client, "rpc", return_value=SITE_RESULT), patch.object(http, "save_connection") as save:
            result = http.import_session(value)
        self.assertEqual(save.call_args.args[0], CONNECTION)
        self.assertNotIn("session-secret", json.dumps(result))
        with patch.object(http.Client, "rpc", return_value={"site": {"urlName": "other"}}), patch.object(http, "save_connection") as save:
            with self.assertRaises(auth.ApiError):
                http.import_session(value)
            save.assert_not_called()

    def test_failed_verification_preserves_old_connection(self):
        with patch.object(http.Client, "rpc", side_effect=auth.ApiError("expired")), patch.object(http, "save_connection") as save:
            with self.assertRaises(auth.ApiError):
                http.import_session({"request_url": CONNECTION["origin"] + "/vizportal/api/web/v1/getSessionInfo",
                                     "site_url": CONNECTION["origin"] + "/#/site/test/home",
                                     "cookie": CONNECTION["cookie"], "xsrf_token": "xsrf-secret"})
            save.assert_not_called()

    def test_native_store_has_no_plaintext_fallback(self):
        store = MagicMock()
        store.get_password.side_effect = RuntimeError("session-secret")
        with patch.object(auth, "credential_store", return_value=store):
            with self.assertRaises(auth.ApiError) as caught:
                auth.load_connection()
        self.assertNotIn("session-secret", str(caught.exception))

    def test_save_readback_failure_restores_previous_secret(self):
        memory = {"value": "old"}
        def call(method, *args):
            if method == "set_password":
                memory["value"] = args[0]
            elif method == "get_password":
                return memory["value"] if memory["value"] == "old" else "broken"
        with patch.object(auth, "store_operation", side_effect=call), self.assertRaises(auth.ApiError):
            auth.save_connection(CONNECTION)
        self.assertEqual(memory["value"], "old")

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
