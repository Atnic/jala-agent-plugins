"""Content reads, bounded datasource queries and private flow downloads."""
import hashlib
import io
import json
import os
import tempfile
import uuid
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

from tableu_auth import ApiError


def numeric(value, label="ID"):
    if not isinstance(value, (str, int)) or not str(value).isdigit():
        raise ApiError(label + " must be a numeric Tableau ID, not a LUID.")
    return str(value)



def luid(value):
    try:
        return str(uuid.UUID(str(value)))
    except (ValueError, TypeError, AttributeError):
        raise ApiError("Expected a UUID/LUID.") from None



def bounded(value, maximum=10000):
    if type(value) is not int or not 1 <= value <= maximum:
        raise ApiError("Limit must be an integer from 1 to %d." % maximum)
    return value



def list_resource(client, name, limit=100, start=0, top_level=False):
    bounded(limit, 1000)
    if type(start) is not int or start < 0:
        raise ApiError("Start index must be a nonnegative integer.")
    params = {"order": [{"field": "name", "ascending": True}],
              "page": {"startIndex": start, "maxItems": limit}}
    if top_level:
        params["filter"] = {"operator": "and", "clauses": [
            {"operator": "eq", "field": "topLevelProject", "value": True}]}
    return client.rpc(name, params)



def data_query(client, datasource, query, limit=5):
    if (not isinstance(query, dict) or set(query) - {"fields", "filters", "parameters"}
            or not isinstance(query.get("fields"), list) or not query["fields"]):
        raise ApiError("Provide a VDS query object with fields and optional filters/parameters.")
    return client.request("POST", "/api/v1/vizql-data-service/query-datasource", {
        "datasource": {"datasourceLuid": luid(datasource)}, "query": query,
        "options": {"rowLimit": bounded(limit)}})



def write_private(path, data, overwrite=False):
    path = Path(path).expanduser()
    if path.exists() and not overwrite:
        raise ApiError("Output already exists; choose another path or explicitly allow overwrite.")
    if not path.parent.is_dir():
        raise ApiError("Output directory does not exist.")
    fd, name = tempfile.mkstemp(prefix=".tableu-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        if overwrite:
            os.replace(name, path)
        else:
            # Link is atomic and fails if another process created the target meanwhile.
            os.link(name, path)
    except FileExistsError:
        raise ApiError("Output appeared concurrently; nothing was overwritten.") from None
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return {"path": str(path.resolve()), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}



def download_flow(client, flow_id):
    flow = client.rpc("getFlow", {"id": numeric(flow_id, "Flow ID")})
    flow_luid = luid(flow.get("luid"))
    path = flow.get("downloadUrl", "")
    expected = "/t/" + client.connection["site_content_url"] + "/flows/" + flow_luid
    if urlsplit(path).path not in (expected + ".tfl", expected + ".tflx"):
        raise ApiError("Flow download URL does not match this flow/site.", "site_mismatch")
    raw, content_type = client.request("GET", path, binary=True)
    if "html" in content_type.lower():
        raise ApiError("Download returned a login page.", "session_expired")
    return flow, raw



def published_document(raw, keep_wrapper=False):
    try:
        if zipfile.is_zipfile(io.BytesIO(raw)):
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                info = archive.getinfo("flow")
                if info.file_size > 16 * 1024 * 1024:
                    raise ApiError("Flow JSON exceeds the 16 MiB inspection limit.")
                raw = archive.read(info)
        if len(raw) > 16 * 1024 * 1024:
            raise ApiError("Flow JSON exceeds the 16 MiB inspection limit.")
        document = json.loads(raw)
        if not isinstance(document, dict):
            raise ApiError("Unsupported published document shape.", "unexpected_response")
        if keep_wrapper:
            loom = document.get("loomDoc")
            if not isinstance(loom, dict) or not isinstance(loom.get("nodes"), dict):
                raise ApiError("Export does not expose a full native wrapper; clean-draft publication cannot be verified.", "unsupported_contract")
            return document
        if "loomDoc" in document:
            document = document["loomDoc"]
        if not isinstance(document.get("nodes"), dict):
            raise ApiError("Unsupported published document shape.")
        return document
    except ApiError:
        raise
    except (ValueError, KeyError, zipfile.BadZipFile, UnicodeError):
        raise ApiError("Cannot parse this flow archive/document.", "unexpected_response") from None



def inspect_flow(client, flow_id):
    flow, raw = download_flow(client, flow_id)
    doc = published_document(raw)
    nodes = []
    for node_id, node in doc["nodes"].items():
        item = {"id": node_id, "name": node.get("name"), "type": node.get("nodeType", node.get("type"))}
        relation = node.get("relation", {})
        if isinstance(relation, dict) and isinstance(relation.get("query"), str):
            item["sql"] = relation["query"]
        nodes.append(item)
    return {"flow_id": flow["id"], "flow_luid": flow["luid"], "nodes": nodes,
            "note": "Export SQL may be encoded/obfuscated. Preview edits must use the native draft document."}
