"""Native draft inspection, isolated SQL previews and versioned save/publication."""
import base64
import copy
import json
import time
import uuid
from urllib.parse import urlencode, urlsplit

from tableu_auth import ApiError
from tableu_content import bounded, download_flow, luid, numeric, published_document, write_private


def draft_for_flow(client, flow_luid):
    """Resolve authoring context while keeping the full connection document private."""
    flow_luid = luid(flow_luid)
    value = client.request("GET", "/flow-editor/api/flows/" + flow_luid + "/draft")
    metadata = value.get("metadata") if isinstance(value, dict) else None
    if not isinstance(metadata, dict) or metadata.get("flowLuid") != flow_luid:
        raise ApiError("Draft response did not establish the selected flow identity.", "unsupported_contract")
    return {"metadata": metadata}


def draft_summary(client, draft_id):
    value = draft_read(client, draft_id)
    return {"metadata": value["metadata"], "sql_nodes": [
        {"id": key, "name": node.get("name"), "sql": node["relation"]["query"]}
        for key, node in value["doc"]["loomDoc"]["nodes"].items()
        if isinstance(node.get("relation"), dict) and isinstance(node["relation"].get("query"), str)]}


def draft_read(client, draft_id):
    draft_id = luid(draft_id)
    value = client.request("GET", "/flow-editor/api/drafts/" + draft_id + "?" + urlencode({"draftLuid": draft_id}))
    if (not isinstance(value, dict) or not isinstance(value.get("metadata"), dict)
            or not isinstance(value.get("doc", {}).get("loomDoc", {}).get("nodes"), dict)):
        raise ApiError("Unexpected draft shape; no write was attempted.", "unsupported_contract")
    return value



def replace_sql(wrapper, node_id, sql):
    luid(node_id)
    if not isinstance(sql, str) or not sql.strip() or len(sql) > 1024 * 1024:
        raise ApiError("SQL must be nonempty UTF-8 text, at most 1 MiB.")
    nodes = wrapper.get("loomDoc", {}).get("nodes", {})
    relation = nodes.get(node_id, {}).get("relation", {})
    if not isinstance(relation.get("query"), str):
        raise ApiError("Select a SQL node by UUID whose relation has a query string.")
    edited = copy.deepcopy(wrapper)
    old = relation["query"]
    edited["loomDoc"]["nodes"][node_id]["relation"]["query"] = sql
    return edited, old



def validate_select(sql):
    try:
        import sqlparse
        from sqlparse import tokens
    except ImportError:
        raise ApiError("Install the persistent runtime for SQL parsing.", "runtime_missing") from None
    statements = [s for s in sqlparse.parse(sql) if str(s).strip()]
    if len(statements) != 1 or statements[0].get_type() != "SELECT":
        raise ApiError("Use one SELECT/SELECT-WITH query. DDL/DML batches are excluded.")
    blocked = {"INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "ALTER", "CREATE", "TRUNCATE",
               "GRANT", "REVOKE", "COPY", "CALL", "EXECUTE", "DO", "SET", "INTO"}
    for token in statements[0].flatten():
        if token.ttype in tokens.Keyword and token.normalized in blocked:
            raise ApiError("Mutating SQL statements are excluded from preview/save commands.")



def preview_sql(client, draft_id, node_id, sql, limit=5, field_order=None, timeout=120):
    """Execute only a node preview; deliberately never autosave, publish or run outputs."""
    draft_id = luid(draft_id)
    validate_select(sql)
    bounded(limit, 1000)
    if not isinstance(timeout, int) or not 1 <= timeout <= 3600:
        raise ApiError("Preview timeout must be between 1 and 3600 seconds.")
    draft = draft_read(client, draft_id)
    edited, _ = replace_sql(draft["doc"], node_id, sql)
    body = {"runToSpecifiers": [{"runToSpecifier": ".RunToNode", "nodeId": node_id,
                                "runType": "DEFAULT", "parameterOverrides": None}],
            "prevNodeId": node_id, "localFileName": "", "compMode": None,
            "includeFlowMetadata": True, "includeExecutionPlans": False,
            "doc": edited["loomDoc"], "filter": None}
    if field_order is not None:
        if not isinstance(field_order, dict) or set(field_order) != {"fieldOrdering"} or not isinstance(field_order["fieldOrdering"], list):
            raise ApiError("Field-order context must contain a fieldOrdering array.")
        body["fieldOrder"] = field_order
    context = "?" + urlencode({"draftLuid": draft_id})
    result = client.request("POST", "/flow-editor/api/flowOperations" + context, body)
    state = result.get("flowState", {})
    deadline = time.monotonic() + timeout
    while state.get("status", {}).get("runningStatus") in ("Running", "Pending", "RUNNING", "PENDING"):
        operation_id = result.get("uuid")
        version = state.get("status", {}).get("version")
        if not operation_id or version is None:
            raise ApiError("Preview is asynchronous but polling context is missing; no save was sent.", "unsupported_contract")
        if time.monotonic() >= deadline:
            return {"finished": False, "note": "Preview may still be running; saved SQL was not changed."}
        time.sleep(min(2, max(0, deadline - time.monotonic())))
        result = client.request("GET", "/flow-editor/api/flowOperations/" + luid(operation_id) + "?" + urlencode({
            "draftLuid": draft_id, "version": version, "excludeStats": "true"}))
        state = result.get("flowState", {})
    status = state.get("status", {}).get("runningStatus")
    errors = state.get("errorInfo", {}).get("nodeErrors", {})
    answer = {"status": status, "errors": errors, "schema": state.get("schema"), "saved": False}
    if status != "Finished" or any(errors.values()):
        return answer
    flow_hash = state.get("status", {}).get("flowHash")
    if not flow_hash:
        raise ApiError("Finished preview omitted cache flowHash.", "unsupported_contract")
    sample = client.request("POST", "/flow-editor/api/cacheOperations/runAnalyzerOnCacheRequest" + context, {
        "uuid": str(uuid.uuid4()), "flowHash": flow_hash,
        "analyzerDescriptor": {"name": "simpleResultAnalyzerDescriptor",
                               "simpleResultAnalyzerContext": {"limit": limit, "hwmColumn": "hwmtableauinternal"}},
        "preAnalyzerTransforms": {"analysisFilter": None, "brushingFilter": None, "sorts": None}})
    answer["sample"] = sample.get("analyzerResults", {}).get("simpleResultAnalyzerDescriptor")
    return answer



def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)



def save_sql(client, flow_id, draft_id, node_id, sql, execute=False, publish=False, backup=None, expected_version=None):
    flow_id, draft_id = numeric(flow_id), luid(draft_id)
    validate_select(sql)
    flow = client.rpc("getFlow", {"id": flow_id})
    flow_luid = luid(flow["luid"])
    draft = draft_read(client, draft_id)
    # Fail closed if the server does not establish draft-to-published-flow identity.
    if draft["metadata"].get("flowLuid") != flow_luid:
        raise ApiError("Draft metadata does not bind this draft to the selected flow; no write sent.", "unsupported_contract")
    version = draft["metadata"].get("draftVersion")
    if version is None or expected_version is not None and str(version) != str(expected_version):
        raise ApiError("Draft version changed or is unavailable. Read and review it again.", "version_conflict")
    edited, original = replace_sql(draft["doc"], node_id, sql)
    plan = {"flow_id": flow_id, "draft_luid": draft_id, "node_id": node_id, "draft_version": version,
            "original_sql": original, "proposed_sql": sql, "draft_saved": False, "published": False,
            "publication_requested": publish}
    if not execute:
        return plan
    if publish:
        # A draft can already contain another author's unsaved work. Publishing
        # its entire wrapper is safe only with an exact published baseline.
        _, baseline = download_flow(client, flow_id)
        if canonical(published_document(baseline, keep_wrapper=True)) != canonical(draft["doc"]):
            raise ApiError("Draft differs from the published native document; publication would include unrelated changes. No write sent.",
                           "dirty_draft")
    if not backup:
        raise ApiError("Select a private backup path for the original SQL before saving.")
    write_private(backup, json.dumps({"flow_id": flow_id, "draft_luid": draft_id, "node_id": node_id,
                                    "draft_version": version, "original_sql": original}, ensure_ascii=False).encode())
    path = "/flow-editor/api/drafts/" + draft_id
    context = "?" + urlencode({"draftLuid": draft_id})
    try:
        client.request("POST", path + context, {"doc": edited, "draftVersion": version})
    except ApiError as error:
        raise ApiError("Draft save was not confirmed. Inspect its version and query before repeating; no retry sent.",
                       "save_submission_uncertain", error.status, error.codes, uncertain=True) from None
    plan["draft_saved"] = True
    try:
        saved = draft_read(client, draft_id)
        if canonical(saved["doc"]) != canonical(edited):
            raise ApiError("Saved draft differs from the reviewed document; publication stopped.", "version_conflict")
        saved_version = saved["metadata"].get("draftVersion")
        if type(saved_version) is not int or saved_version < 0:
            raise ApiError("Saved draft omitted a valid version; publication stopped.", "unsupported_contract")
        plan["draft_version"] = saved_version
        if publish:
            graph = flow.get("flowGraphImageUrl", "")
            graph_prefix = "/t/" + client.connection["site_content_url"] + "/flows/" + flow_id + "/flowGraphImage.png"
            if urlsplit(graph).path != graph_prefix:
                raise ApiError("Original flow graph URL unavailable; publication stopped.", "unsupported_contract")
            png, content_type = client.request("GET", graph, binary=True)
            svg = saved["doc"].get("svgThumbnail")
            if "png" not in content_type.lower() or not isinstance(svg, str) or not svg.lstrip().startswith("<"):
                raise ApiError("Original thumbnails unavailable; publication stopped.", "unsupported_contract")
            client.request("POST", path + "/publish" + context, {
                "doc": saved["doc"], "draftVersion": saved["metadata"]["draftVersion"],
                "flowGraph": "data:image/png;base64," + base64.b64encode(png).decode(),
                "svgThumbnail": svg, "credentialsEmbedMode": "Implicit"})
            plan["published"] = True
            _, raw = download_flow(client, flow_id)
            actual = published_document(raw)["nodes"].get(node_id, {}).get("relation", {}).get("query")
            plan["published_query_matches"] = actual == sql
            if actual != sql:
                plan["verification_note"] = "Published query differs or is export-encoded. Inspect before any further write."
    except (ApiError, KeyError, TypeError, AttributeError, OSError, ValueError) as error:
        raise ApiError("Draft save was acknowledged; publication/read-back did not complete. Inspect draft and published state before retrying.",
                       "partial_save", getattr(error, "status", None), getattr(error, "codes", None), uncertain=True) from None
    return plan
