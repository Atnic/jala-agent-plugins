import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from support import CONNECTION, SITE, DRAFT, NODE, FLOW, WRAPPER, DRAFT_RESULT
import tableu_auth as auth
import tableu_api as cli
import tableu_sql as editor


class SqlTests(unittest.TestCase):
    def test_dirty_or_unverifiable_published_baseline_blocks_all_writes(self):
        dirty = copy.deepcopy(WRAPPER)
        dirty["loomDoc"]["nodes"]["output"]["config"]["unchanged"] = False
        for baseline in (dirty, WRAPPER["loomDoc"]):
            client = MagicMock()
            client.rpc.return_value = {"luid": FLOW}
            client.request.return_value = copy.deepcopy(DRAFT_RESULT)
            with self.subTest(baseline=baseline), tempfile.TemporaryDirectory() as directory, \
                    patch.object(editor, "download_flow", return_value=({}, json.dumps(baseline).encode())):
                backup = Path(directory)/"backup"
                with self.assertRaises(auth.ApiError):
                    editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True, publish=True, backup=backup)
                self.assertFalse(backup.exists())
                self.assertTrue(all(c.args[0] == "GET" for c in client.request.call_args_list))

    def test_malformed_readback_after_save_reports_partial_outcome_and_stops_publish(self):
        for malformed in ({"metadata": {}, "doc": editor.replace_sql(WRAPPER, NODE, "SELECT 2")[0]},
                          {"metadata": {}, "doc": None}):
            client = MagicMock()
            client.rpc.return_value = {"luid": FLOW}
            client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {}, malformed]
            with self.subTest(malformed=malformed), tempfile.TemporaryDirectory() as directory, patch.object(editor, "download_flow", return_value=({}, json.dumps(WRAPPER).encode())):
                with self.assertRaises(auth.ApiError) as caught:
                    editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True,
                                    publish=True, backup=Path(directory)/"backup")
                self.assertEqual(caught.exception.kind, "partial_save")
                self.assertTrue(caught.exception.uncertain)
                self.assertEqual(sum(c.args[0] == "POST" for c in client.request.call_args_list), 1)

    def test_published_query_mismatch_has_nonzero_cli_exit(self):
        with patch.object(cli, "load_connection", return_value=CONNECTION), patch.object(cli.Client, "verify_site"), \
                patch.object(cli, "dispatch", return_value={"published": True, "published_query_matches": False}), \
                patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(cli.main(["--site", "test", "sql-save", "--flow-id", "123", "--draft-luid", DRAFT,
                                       "--node-id", NODE, "--sql-file", "unused"]), 2)

    def test_sql_preview_never_saves_and_handles_http_200_validation_failure(self):
        client = MagicMock()
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {"flowState": {
            "status": {"runningStatus": "FailedToStart"}, "errorInfo": {"nodeErrors": {NODE: ["syntax error"]}}}}]
        result = editor.preview_sql(client, DRAFT, NODE, "SELECT FROM")
        self.assertEqual(result["status"], "FailedToStart")
        paths = [c.args[1] for c in client.request.call_args_list]
        self.assertTrue(all("publish" not in x and "autosave" not in x for x in paths))
        body = client.request.call_args_list[1].args[2]
        self.assertEqual(body["doc"]["nodes"][NODE]["relation"]["query"], "SELECT FROM")
        self.assertEqual(WRAPPER["loomDoc"]["nodes"][NODE]["relation"]["query"], "SELECT 1")
        self.assertEqual(body["runToSpecifiers"][0]["runToSpecifier"], ".RunToNode")

    def test_sql_screening_blocks_multistatement_cte_dml_and_select_into(self):
        for sql in ("SELECT 1; DROP TABLE t", "WITH x AS (DELETE FROM t RETURNING *) SELECT * FROM x",
                    "SELECT * INTO new_table FROM t", "UPDATE t SET n=1"):
            with self.subTest(sql=sql), self.assertRaises(auth.ApiError): editor.validate_select(sql)
        editor.validate_select("SELECT 'DELETE' AS text /* UPDATE */")

    def test_successful_preview_returns_schema_and_bounded_sample(self):
        client = MagicMock()
        sample = {"columnNames": ["n"], "rowValues": [[2]]}
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {"flowState": {
            "status": {"runningStatus": "Finished", "flowHash": "cache-hash"},
            "schema": {NODE: {"n": "integer"}}}},
            {"analyzerResults": {"simpleResultAnalyzerDescriptor": sample}}]
        result = editor.preview_sql(client, DRAFT, NODE, "SELECT 2 AS n", limit=3)
        self.assertEqual(result["sample"], sample)
        self.assertFalse(result["saved"])
        request = client.request.call_args_list[-1]
        self.assertIn("runAnalyzerOnCacheRequest?draftLuid=" + DRAFT, request.args[1])
        self.assertEqual(request.args[2]["analyzerDescriptor"]["simpleResultAnalyzerContext"]["limit"], 3)
        self.assertEqual(client.request.call_count, 3)

    def test_preview_timeout_and_missing_async_context_fail_without_save(self):
        client = MagicMock()
        with self.assertRaises(auth.ApiError):
            editor.preview_sql(client, DRAFT, NODE, "SELECT 2", timeout=0)
        client.request.assert_not_called()
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {"flowState": {
            "status": {"runningStatus": "Running"}}}]
        with self.assertRaises(auth.ApiError) as caught:
            editor.preview_sql(client, DRAFT, NODE, "SELECT 2")
        self.assertEqual(caught.exception.kind, "unsupported_contract")
        self.assertEqual(client.request.call_count, 2)

    def test_finished_preview_with_node_errors_has_nonzero_cli_exit(self):
        with patch.object(cli, "load_connection", return_value=CONNECTION), patch.object(cli.Client, "verify_site"), \
                patch.object(cli, "dispatch", return_value={"status": "Finished", "errors": {NODE: ["bad field"]}}), \
                patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(cli.main(["--site", "test", "sql-preview", "--draft-luid", DRAFT, "--node-id", NODE,
                                       "--sql-file", "unused.sql"]), 2)

    def test_draft_resolution_returns_metadata_without_connection_document(self):
        client = MagicMock()
        client.request.return_value = copy.deepcopy(DRAFT_RESULT)
        args = cli.parser().parse_args(["draft-for-flow", "--flow-luid", FLOW])
        self.assertEqual(cli.dispatch(args, client), {"metadata": DRAFT_RESULT["metadata"]})

    def test_sql_edit_preserves_all_other_document_fields(self):
        edited, old = editor.replace_sql(WRAPPER, NODE, "SELECT '\\u0021' WHERE TRUE")
        self.assertEqual(old, "SELECT 1")
        edited["loomDoc"]["nodes"][NODE]["relation"]["query"] = old
        self.assertEqual(edited, WRAPPER)

    def test_wrong_flow_or_stale_version_stops_before_save(self):
        client = MagicMock()
        client.rpc.return_value = {"luid": FLOW}
        client.request.return_value = copy.deepcopy(DRAFT_RESULT)
        with self.assertRaises(auth.ApiError):editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True, expected_version=1)
        self.assertEqual(client.request.call_count, 1)
        client.rpc.return_value = {"luid": SITE}
        with self.assertRaises(auth.ApiError):editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True)
        self.assertTrue(all(c.args[0] == "GET" for c in client.request.call_args_list))

    def test_sql_save_uses_latest_version_and_draft_context(self):
        client = MagicMock()
        client.rpc.return_value = {"luid": FLOW}
        edited, _ = editor.replace_sql(WRAPPER, NODE, "SELECT 2")
        after = {"metadata": {"draftVersion": 8}, "doc": edited}
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {}, after]
        with tempfile.TemporaryDirectory() as directory:
            backup = Path(directory) / "original.json"
            result = editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True, backup=backup)
            self.assertEqual(json.loads(backup.read_text())["original_sql"], "SELECT 1")
            self.assertNotIn("connection", backup.read_text())
        self.assertTrue(result["draft_saved"])
        self.assertFalse(result["published"])
        post = client.request.call_args_list[1]
        self.assertIn("draftLuid=" + DRAFT, post.args[1])
        self.assertEqual(post.args[2]["draftVersion"], 7)

    def test_partial_save_does_not_blindly_restore_or_retry(self):
        client = MagicMock()
        client.rpc.return_value = {"luid": FLOW}
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {}, auth.ApiError("conflict", status=409)]
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(auth.ApiError) as caught, patch.object(editor, "download_flow", return_value=({}, json.dumps(WRAPPER).encode())):
            editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True, publish=True, backup=Path(directory)/"backup")
        self.assertEqual(caught.exception.kind, "partial_save")
        self.assertEqual(sum(c.args[0] == "POST" for c in client.request.call_args_list), 1)

    def test_lost_save_acknowledgement_reports_uncertainty_without_retry(self):
        client = MagicMock()
        client.rpc.return_value = {"luid": FLOW}
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), auth.ApiError("server error", status=500)]
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(auth.ApiError) as caught:
            editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True,
                          backup=Path(directory)/"backup")
        self.assertEqual(caught.exception.kind, "save_submission_uncertain")
        self.assertTrue(caught.exception.uncertain)
        self.assertEqual(sum(c.args[0] == "POST" for c in client.request.call_args_list), 1)

    def test_publish_preserves_thumbnails_credentials_mode_and_fresh_version(self):
        client = MagicMock()
        client.connection = CONNECTION
        client.rpc.return_value = {"luid": FLOW, "flowGraphImageUrl": "/t/test/flows/123/flowGraphImage.png"}
        edited, _ = editor.replace_sql(WRAPPER, NODE, "SELECT 2 WHERE TRUE")
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {},
            {"metadata": {"draftLuid": DRAFT, "draftVersion": 8}, "doc": edited},
            (b"original-png", "image/png"), {}]
        with tempfile.TemporaryDirectory() as directory, patch.object(editor, "download_flow", side_effect=[({}, json.dumps(WRAPPER).encode()),
                ({}, json.dumps(edited["loomDoc"]).encode())]):
            result = editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2 WHERE TRUE", execute=True,
                                   publish=True, backup=Path(directory)/"backup")
        self.assertTrue(result["published_query_matches"])
        publish = client.request.call_args_list[-1]
        self.assertEqual(publish.args[1], "/flow-editor/api/drafts/" + DRAFT + "/publish?draftLuid=" + DRAFT)
        body = publish.args[2]
        self.assertEqual(body["draftVersion"], 8)
        self.assertEqual(body["credentialsEmbedMode"], "Implicit")
        self.assertEqual(body["svgThumbnail"], WRAPPER["svgThumbnail"])
        self.assertEqual(body["flowGraph"], "data:image/png;base64,b3JpZ2luYWwtcG5n")
        self.assertEqual(body["doc"], edited)

    def test_normalized_or_concurrently_changed_draft_stops_publication(self):
        client = MagicMock()
        client.rpc.return_value = {"luid": FLOW}
        client.request.side_effect = [copy.deepcopy(DRAFT_RESULT), {}, copy.deepcopy(DRAFT_RESULT)]
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(auth.ApiError) as caught, patch.object(editor, "download_flow", return_value=({}, json.dumps(WRAPPER).encode())):
            editor.save_sql(client, "123", DRAFT, NODE, "SELECT 2", execute=True, publish=True,
                          backup=Path(directory)/"backup")
        self.assertEqual(caught.exception.kind, "partial_save")
        self.assertEqual(sum(c.args[0] == "POST" for c in client.request.call_args_list), 1)
