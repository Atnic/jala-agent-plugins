"""Explicit output execution: plan, submit once, then observe server state."""
import time

from tableu_auth import ApiError
from tableu_content import numeric

ACTIVE_RUN_STATUSES = {"PENDING", "INPROGRESS", "RUNNING", "IN_PROGRESS"}
TERMINAL_RUN_STATUSES = {"SUCCESS", "FAILED", "CANCELLED", "CANCELED"}


def run_status(client, flow_id, expected_run=None):
    result = client.rpc("getMostRecentFlowOutputStepRun", {
        "flowId": numeric(flow_id), "completedRunsOnly": False})
    runs = result.get("flowRuns", [])
    if expected_run and not any(str(run.get("id")) == str(expected_run) for run in runs):
        raise ApiError("Latest-run response no longer includes the requested run. Inspect Jobs; do not resubmit.", "run_not_visible")
    selected = {str(run["id"]) for run in runs if not expected_run or str(run.get("id")) == str(expected_run)}
    return {"runs": [r for r in runs if str(r.get("id")) in selected],
            "outputs": [r for r in result.get("flowOutputStepRuns", []) if str(r.get("flowRunId")) in selected]}



def run_flow(client, flow_id, output_ids, all_outputs=False, execute=False, wait=False, timeout=120, interval=5):
    flow_id = numeric(flow_id)
    if bool(output_ids) == bool(all_outputs):
        raise ApiError("Select output IDs or explicitly select all outputs, not both.")
    if timeout < 1 or interval < 1 or interval > 60:
        raise ApiError("Use a positive timeout and a polling interval of 1–60 seconds.")
    flow = client.rpc("getFlow", {"id": flow_id})
    actions = client.rpc("getFlowActions", {"id": flow_id})
    if not actions.get("runFlow"):
        raise ApiError("The account cannot run this flow.", "permission_denied")
    if flow.get("containsParameters") or flow.get("relevantParameters"):
        raise ApiError("Parameterized flow execution is not yet supported by this command.", "unsupported_contract")
    outputs = client.rpc("getFlowOutputSteps", {"flowId": flow_id}).get("outputSteps", [])
    available = {str(item["id"]): item for item in outputs}
    selected = list(available) if all_outputs else [numeric(x, "Output ID") for x in output_ids]
    if not selected or len(set(selected)) != len(selected) or any(x not in available for x in selected):
        raise ApiError("Output IDs must uniquely identify existing steps in this flow.")
    previous = run_status(client, flow_id)
    if any(run.get("status") in ACTIVE_RUN_STATUSES for run in previous["runs"]):
        raise ApiError("A run is already pending/running. Inspect it before starting another.", "run_active")
    if any(run.get("status") not in TERMINAL_RUN_STATUSES for run in previous["runs"]):
        raise ApiError("Existing run status is unknown. Inspect Jobs before starting another.", "unsupported_contract")
    body = {"flowId": flow_id, "flowOutputStepIds": selected,
            "flowRunSpecOutputStepParams": [{"isIncremental": False, "flowOutputStepId": int(x)} for x in selected],
            "parameterParams": []}
    result = {"flow_id": flow_id, "output_ids": selected, "mode": "full", "submitted": False,
              "request": {"method": "runFlowOnOutputSteps", "params": body}}
    if not execute:
        return result
    before_ids = {str(r["id"]) for r in previous["runs"]}
    # Deliberately one submission; timeout/lost acknowledgment is never retried.
    try:
        client.rpc("runFlowOnOutputSteps", body)
    except ApiError as error:
        raise ApiError("Run submission was not confirmed. Inspect the latest run and Jobs before repeating it; no retry sent.",
                       "run_submission_uncertain", error.status, error.codes, uncertain=True) from None
    result.update(submitted=True, acknowledgement="accepted; completion not established")
    deadline = time.monotonic() + timeout
    while True:
        try:
            current = run_status(client, flow_id)
        except ApiError as error:
            raise ApiError("Run submission was acknowledged but status retrieval failed. Inspect the latest run and Jobs; do not resubmit.",
                           "run_tracking_uncertain", error.status, error.codes, uncertain=True) from None
        new_runs = [r for r in current["runs"] if str(r["id"]) not in before_ids]
        if len(new_runs) > 1:
            result.update(tracking="ambiguous concurrent runs; inspect Jobs before further execution")
            return result
        if new_runs:
            candidate = new_runs[0]
            result.update(observed_run_id=candidate["id"], observed_status=candidate.get("status"),
                          tracking="newly observed run; concurrent submissions cannot be conclusively correlated",
                          outputs=[x for x in current["outputs"] if str(x.get("flowRunId")) == str(candidate["id"])])
            if candidate.get("status") in TERMINAL_RUN_STATUSES:
                result["completed"] = True
                return result
            if candidate.get("status") not in ACTIVE_RUN_STATUSES:
                result.update(completed=False, tracking="unknown run status; inspect Jobs before further execution")
                return result
        if not wait or time.monotonic() >= deadline:
            result["completed"] = False
            return result
        time.sleep(min(interval, max(0, deadline - time.monotonic())))
