import io
import json
import unittest
from unittest.mock import MagicMock, patch
import urllib.error

from support import CONNECTION, SITE, DRAFT, FLOW, transport
import tableu_auth as auth
import tableu_client as http
import tableu_api as cli


class TransportTests(unittest.TestCase):
    def test_contract_discovery_is_local_paginated_and_has_native_request_shape(self):
        registry_before = http.REGISTRY.read_bytes()
        with patch.object(cli, "load_connection") as load, patch.object(http.Client, "request") as request, \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(cli.main(["contracts", "--match", "getBackgroundJobs"]), 0)
        load.assert_not_called()
        request.assert_not_called()
        result = json.loads(output.getvalue())
        self.assertTrue(result["routes"][0]["path"].endswith("/getBackgroundJobs"))
        route = next(row for row in result["routes"] if row["path"].endswith("/getBackgroundJobs"))
        body = route["examples"][0]["body"]
        self.assertTrue(route["last_check"]["checked_at"].endswith("Z"))
        self.assertIn("inventory_updated_at", result)
        self.assertEqual(http.REGISTRY.read_bytes(), registry_before)
        self.assertEqual(body["method"], "getBackgroundJobs")
        self.assertIn("page", body["params"])
        self.assertIn("filter", body["params"])
        first = http.read_contracts(limit=2)
        second = http.read_contracts(start=first["next_start"], limit=2)
        self.assertEqual(len(first["routes"]), 2)
        self.assertNotEqual(first["routes"], second["routes"])
        with self.assertRaises(auth.ApiError):
            http.read_contracts(limit=51)

    def test_contract_discovery_excludes_writes_and_distinguishes_disabled_features(self):
        self.assertEqual(http.read_contracts("runFlowOnOutputSteps")["routes"], [])
        self.assertEqual(http.read_contracts("getOrCreate")["routes"], [])
        labels = http.read_contracts("/labelCategories", method="GET")["routes"]
        self.assertEqual(labels[0]["observed_statuses"], [403])

    def test_get_and_post_have_method_appropriate_xsrf_headers(self):
        opener = transport({"result": {}})
        client = http.Client(CONNECTION, opener)
        client.request("GET", "/api/3.16/sites/" + SITE + "/projects")
        req = opener.open.call_args.args[0]
        self.assertEqual(req.get_header("X-xsrf-token"), "xsrf-secret")
        self.assertIsNone(req.get_header("Origin"))
        self.assertIsNone(req.get_header("Content-type"))
        client.rpc("getFlows", {})
        req = opener.open.call_args.args[0]
        self.assertEqual(json.loads(req.data), {"method": "getFlows", "params": {}})
        self.assertEqual(req.get_header("Origin"), CONNECTION["origin"])

    def test_blocks_origin_traversal_other_site_and_body_site(self):
        client = http.Client(CONNECTION, MagicMock())
        for path in ("https://example.com", "//example.com", "/api/../other", "/%252e%252e/other",
                     "/%252f%252fevil.com", "/api/3.16/sites/" + FLOW + "/projects", "/t/other/flows/file.tfl"):
            with self.subTest(path=path), self.assertRaises(auth.ApiError):
                client.request("GET", path)
        with self.assertRaises(auth.ApiError):
            client.rpc("getBackgroundJobs", {"filter": {"field": "siteId", "value": "99999"}})
        client.opener.open.assert_not_called()

    def test_rejects_cross_site_session_on_each_command(self):
        client = http.Client(CONNECTION, transport({"result": {"site": {"urlName": "other"}}}))
        with self.assertRaisesRegex(auth.ApiError, "another site"):
            client.verify_site()

    def test_feature_flags_read_uses_verified_vendor_media_type(self):
        opener = transport({"variations": []}, status=201)
        client = http.Client(CONNECTION, opener)
        client.read("POST", "/api/-/featureflagservice/featureflags:batchGet", {"keys": []})
        self.assertEqual(opener.open.call_args.args[0].get_header("Content-type"),
                         "application/vnd.tableau.featureflagservice.v1.BatchGetVariationsByPostRequest+json")

    def test_http_200_application_errors_are_failures(self):
        client = http.Client(CONNECTION, transport({"result": {"errors": [{"code": 280022}]}}))
        with self.assertRaises(auth.ApiError) as caught:
            client.rpc("getFlowOutputStepRuns", {})
        self.assertEqual(caught.exception.codes, [280022])

    def test_feature_disabled_403_does_not_become_session_expiry(self):
        opener = MagicMock()
        opener.open.side_effect = urllib.error.HTTPError("unused", 403, "Forbidden", {},
            io.BytesIO(b'{"error":{"code":"403157","detail":"Catalog disabled"}}'))
        with self.assertRaises(auth.ApiError) as caught:
            http.Client(CONNECTION, opener).rpc("getFlows", {})
        self.assertEqual(caught.exception.kind, "http_error")
        self.assertEqual(caught.exception.codes, ["403157"])

    def test_redirect_and_transport_failure_never_retry_or_expose_secret(self):
        self.assertIsNone(http.NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.com"))
        opener = MagicMock()
        opener.open.side_effect = TimeoutError("session-secret")
        with self.assertRaises(auth.ApiError) as caught:
            http.Client(CONNECTION, opener).rpc("runFlowOnOutputSteps", {})
        self.assertTrue(caught.exception.uncertain)
        self.assertNotIn("session-secret", str(caught.exception))
        self.assertEqual(opener.open.call_count, 1)

    def test_raw_read_cannot_execute_discovered_write_or_unknown_route(self):
        client = http.Client(CONNECTION, MagicMock())
        for path in ("/vizportal/api/web/v1/runFlows", "/vizportal/api/web/v1/getOrCreateSiteSAMLConfiguration",
                     "/flow-editor/api/drafts/" + DRAFT, "/unverified"):
            with self.subTest(path=path), self.assertRaises(auth.ApiError):
                client.read("POST", path, {"method": path.split("/")[-1], "params": {}})
        client.opener.open.assert_not_called()

    def test_graphql_mutations_cannot_hide_in_multidocument_or_fragments(self):
        http.validate_graphql({"query": 'query { __typename } # mutation is a comment'})
        for query in ('mutation { deleteSomething }', 'query Q { __typename } mutation M { change }', 'subscription { events }'):
            with self.subTest(query=query), self.assertRaises(auth.ApiError):
                http.validate_graphql({"query": query})
