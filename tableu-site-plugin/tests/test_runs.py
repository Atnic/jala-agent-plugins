import io
import unittest
from unittest.mock import MagicMock, patch

from support import CONNECTION, FLOW
import tableu_auth as auth
import tableu_api as cli
import tableu_runs as runs


class RunsTests(unittest.TestCase):
    def make_runner(self, status=None):
        client = MagicMock()
        client.connection = CONNECTION
        def rpc(name, params):
            if name == "getFlow": return {"id": "123", "luid": FLOW}
            if name == "getFlowActions": return {"runFlow": True}
            if name == "getFlowOutputSteps": return {"outputSteps": [{"id": "456"}]}
            if name == "getMostRecentFlowOutputStepRun": return status or {"flowRuns": [], "flowOutputStepRuns": []}
            if name == "runFlowOnOutputSteps": return {}
            raise AssertionError(name)
        client.rpc.side_effect = rpc
        return client

    def test_run_requires_explicit_outputs_and_dry_run_does_not_submit(self):
        client = self.make_runner()
        with self.assertRaises(auth.ApiError): runs.run_flow(client, "123", [])
        plan = runs.run_flow(client, "123", ["456"])
        self.assertFalse(plan["submitted"])
        self.assertNotIn("runFlowOnOutputSteps", [x.args[0] for x in client.rpc.call_args_list])

    def test_active_run_prevents_duplicate_submission(self):
        for status in ("PENDING", "INPROGRESS", "UNRECOGNIZED", None):
            with self.subTest(status=status):
                client = self.make_runner({"flowRuns": [{"id": "1", "status": status}]})
                with self.assertRaises(auth.ApiError): runs.run_flow(client, "123", ["456"], execute=True)
                self.assertNotIn("runFlowOnOutputSteps", [x.args[0] for x in client.rpc.call_args_list])

    def test_inprogress_is_not_completion_and_unknown_status_is_explicit(self):
        for status in ("INPROGRESS", "UNRECOGNIZED"):
            with self.subTest(status=status):
                client = self.make_runner()
                states = [{"flowRuns": []}, {"flowRuns": [{"id": "9", "status": status}]}]
                base = client.rpc.side_effect
                client.rpc.side_effect = lambda name, params: states.pop(0) if name == "getMostRecentFlowOutputStepRun" else base(name, params)
                result = runs.run_flow(client, "123", ["456"], execute=True)
                self.assertEqual(result["observed_status"], status)
                self.assertFalse(result["completed"])

    def test_cancelled_workflow_has_nonzero_cli_exit(self):
        with patch.object(cli, "load_connection", return_value=CONNECTION), patch.object(cli.Client, "verify_site"), \
                patch.object(cli, "dispatch", return_value={"observed_status": "CANCELLED"}), \
                patch("sys.stdout", new_callable=io.StringIO):
            self.assertEqual(cli.main(["--site", "test", "flow-run", "--flow-id", "123", "--all-outputs", "--execute"]), 2)

    def test_ack_is_not_completion_and_failed_workflow_is_reported(self):
        client = self.make_runner()
        states = [{"flowRuns": [], "flowOutputStepRuns": []},
                  {"flowRuns": [{"id": "9", "status": "FAILED"}], "flowOutputStepRuns": [
                      {"flowRunId": "9", "rowsProduced": 0, "errors": [{"flowRunErrorCode": 286003}]}]}]
        base = client.rpc.side_effect
        client.rpc.side_effect = lambda name, params: states.pop(0) if name == "getMostRecentFlowOutputStepRun" else base(name, params)
        result = runs.run_flow(client, "123", ["456"], execute=True)
        self.assertEqual(result["observed_status"], "FAILED")
        self.assertEqual(result["outputs"][0]["errors"][0]["flowRunErrorCode"], 286003)
        self.assertEqual(sum(c.args[0] == "runFlowOnOutputSteps" for c in client.rpc.call_args_list), 1)

    def test_ambiguous_submission_is_not_retried(self):
        client = self.make_runner()
        base = client.rpc.side_effect
        def rpc(name, params):
            if name == "runFlowOnOutputSteps":raise auth.ApiError("timeout", uncertain=True)
            return base(name, params)
        client.rpc.side_effect = rpc
        with self.assertRaises(auth.ApiError) as caught:runs.run_flow(client, "123", ["456"], execute=True)
        self.assertTrue(caught.exception.uncertain)
        self.assertEqual(sum(c.args[0] == "runFlowOnOutputSteps" for c in client.rpc.call_args_list), 1)
