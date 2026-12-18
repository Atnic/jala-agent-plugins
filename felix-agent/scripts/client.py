"""Bounded REST/SSE transport and the complete supported Felix route catalog."""

from __future__ import annotations

from dataclasses import dataclass
import http.client
import json
import mimetypes
import os
from pathlib import Path
import re
import socket
import tempfile
import time
from urllib.parse import urlencode, urlsplit
import uuid

from runtime import FelixError, normalize_url


@dataclass(frozen=True)
class Operation:
    method: str
    path: str
    kind: str = "json"
    # "v1" routes under the connection's /v1 base; "anthropic" routes under
    # the /anthropic/v1 alias mount for Anthropic-format clients.
    mount: str = "v1"


OPERATIONS = {
    "agents.list": Operation("GET", "/agents"),
    "agents.get": Operation("GET", "/agents/{agent_id}"),
    "sessions.create": Operation("POST", "/agents/sessions"),
    "sessions.list": Operation("GET", "/agents/sessions"),
    "sessions.get": Operation("GET", "/agents/sessions/{session_id}"),
    "sessions.update": Operation("POST", "/agents/sessions/{session_id}"),
    "sessions.delete": Operation("DELETE", "/agents/sessions/{session_id}"),
    "events.stream": Operation("GET", "/agents/sessions/{session_id}/events", "events"),
    "events.send": Operation("POST", "/agents/sessions/{session_id}/events"),
    "items.list": Operation("GET", "/agents/sessions/{session_id}/items"),
    "turns.list": Operation("GET", "/agents/sessions/{session_id}/turns"),
    "turns.get": Operation("GET", "/agents/sessions/{session_id}/turns/{turn_id}"),
    "turns.items": Operation("GET", "/agents/sessions/{session_id}/turns/{turn_id}/items"),
    "traces.list": Operation("GET", "/agents/sessions/{session_id}/traces"),
    "subagents.list": Operation("GET", "/agents/sessions/{session_id}/subagents"),
    "subagents.get": Operation("GET", "/agents/sessions/{session_id}/subagents/{subagent_id}"),
    "subagents.items": Operation("GET", "/agents/sessions/{session_id}/subagents/{subagent_id}/items"),
    "subagents.turns": Operation("GET", "/agents/sessions/{session_id}/subagents/{subagent_id}/turns"),
    "subagents.turn": Operation("GET", "/agents/sessions/{session_id}/subagents/{subagent_id}/turns/{turn_id}"),
    "subagents.turn-items": Operation("GET", "/agents/sessions/{session_id}/subagents/{subagent_id}/turns/{turn_id}/items"),
    "files.upload": Operation("POST", "/files", "upload"),
    "files.list": Operation("GET", "/files"),
    "files.get": Operation("GET", "/files/{file_id}"),
    "files.download": Operation("GET", "/files/{file_id}/content", "download"),
    "files.delete": Operation("DELETE", "/files/{file_id}"),
    "environment-files.stage": Operation("POST", "/agents/environments/{environment_id}/files"),
    "environment-files.list": Operation("GET", "/agents/environments/{environment_id}/files"),
    "artifacts.list": Operation("GET", "/agents/sessions/{session_id}/artifacts"),
    "artifacts.get": Operation("GET", "/agents/sessions/{session_id}/artifacts/{artifact_id}"),
    "artifacts.download": Operation("GET", "/agents/sessions/{session_id}/artifacts/{artifact_id}/content", "download"),
    "artifacts.delete": Operation("DELETE", "/agents/sessions/{session_id}/artifacts/{artifact_id}"),
    "messages.create": Operation("POST", "/messages"),
    "messages.create-stream": Operation("POST", "/messages", "sse"),
    "messages.count_tokens": Operation("POST", "/messages/count_tokens"),
    "responses.create": Operation("POST", "/responses"),
    "responses.create-stream": Operation("POST", "/responses", "sse"),
    "responses.get": Operation("GET", "/responses/{response_id}"),
    "responses.cancel": Operation("POST", "/responses/{response_id}/cancel"),
    "responses.delete": Operation("DELETE", "/responses/{response_id}"),
    "anthropic.models.list": Operation("GET", "/models", mount="anthropic"),
    "anthropic.messages.create": Operation("POST", "/messages", mount="anthropic"),
    "anthropic.messages.create-stream": Operation("POST", "/messages", "sse", mount="anthropic"),
    "anthropic.count_tokens": Operation("POST", "/messages/count_tokens", mount="anthropic"),
}

# Operations whose replays the server deduplicates under an Idempotency-Key.
IDEMPOTENT_CREATES = {"messages.create", "messages.create-stream", "responses.create", "responses.create-stream",
                      "anthropic.messages.create", "anthropic.messages.create-stream"}


def is_durable_stream(name):
    """Agents API streams reconcile durable session state; inference streams do not."""
    return OPERATIONS[name].kind == "events" or name == "sessions.create"


def resource_path(operation, params):
    fields = re.findall(r"{(\w+)}", operation.path)
    for field in fields:
        if not isinstance(params.get(field), str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", params[field]):
            raise FelixError(f"Provide a valid --{field.replace('_', '-')} for this operation.")
    return operation.path.format(**params)


class Client:
    def __init__(self, connection, timeout=30):
        self.connection = connection
        self.base = urlsplit(normalize_url(connection["base_url"]))
        self.timeout = timeout

    def request(self, name, *, params=None, query=None, body=None, idempotency_key=None,
                upload=None, purpose="user_data", expires_after=None, output=None, seconds=20, timeout=None,
                anthropic_version=None, anthropic_beta=None):
        operation = OPERATIONS[name]
        route = resource_path(operation, params or {})
        headers = {"Authorization": "Bearer " + self.connection["api_key"], "Accept": "application/json"}
        for header_name, header_value in (("anthropic-version", anthropic_version), ("anthropic-beta", anthropic_beta)):
            if header_value is not None:
                if not isinstance(header_value, str) or not re.fullmatch(r"[\x21-\x7e]{1,256}", header_value):
                    raise FelixError("Anthropic headers must be 1–256 visible characters without spaces or controls.")
                headers[header_name] = header_value
        if idempotency_key is not None:
            if not isinstance(idempotency_key, str) or not re.fullmatch(r"[\x21-\x7e]{1,256}", idempotency_key):
                raise FelixError("An idempotency key must be 1–256 visible characters without spaces.")
            if name == "events.send":
                events = body.get("events") if isinstance(body, dict) else None
                if (not isinstance(events, list) or len(events) != 1
                        or not isinstance(events[0], dict) or events[0].get("type") != "agent.session.input.message"):
                    raise FelixError("An idempotency key is supported only for one message input event.")
            elif name not in IDEMPOTENT_CREATES or not isinstance(body, dict):
                raise FelixError("An idempotency key is supported only for message, Responses, and Messages creation.")
            headers["Idempotency-Key"] = idempotency_key
        data = None
        if operation.kind == "upload":
            if body is not None or upload is None or output is not None:
                raise FelixError("File upload needs --file and multipart options, without a JSON body or output path.")
            data, headers["Content-Type"] = multipart(upload, purpose, expires_after)
        elif upload is not None:
            raise FelixError("--file is supported only for files.upload.")
        if operation.kind == "sse":
            if not isinstance(body, dict):
                raise FelixError("Streaming creation needs a JSON body; the stream flag is set for you.")
            body = {**body, "stream": True}
        if body is not None:
            if operation.method != "POST":
                raise FelixError("A JSON body is supported only for POST operations.")
            data = json.dumps(body, allow_nan=False).encode("utf-8")
            if len(data) > 16 * 1024 * 1024:
                raise FelixError("JSON body exceeds the client limit of 16 MiB.")
            headers["Content-Type"] = "application/json"
        stream = operation.kind in ("events", "sse") or (
            name in ("sessions.create", "messages.create", "responses.create", "anthropic.messages.create")
            and isinstance(body, dict) and body.get("stream") is True)
        if output is not None and operation.kind != "download":
            raise FelixError("--output is supported only for content downloads.")
        if operation.kind == "download" and output is None:
            raise FelixError("Content downloads require an explicit --output file.")
        if stream and not 0 < seconds <= 300:
            raise FelixError("Stream duration must be greater than 0 and at most 300 seconds.")
        if stream:
            headers["Accept"] = "text/event-stream"
        if operation.mount == "anthropic":
            root = self.base.path[:-3] if self.base.path.endswith("/v1") else self.base.path
            path = root + "/anthropic/v1" + route
        else:
            path = self.base.path + route
        if query:
            path += "?" + urlencode(query)
        connection_class = http.client.HTTPSConnection if self.base.scheme == "https" else http.client.HTTPConnection
        duration = min(self.timeout, timeout) if timeout is not None else self.timeout
        if stream:
            duration = min(duration, seconds)
        conn = connection_class(self.base.hostname, self.base.port, timeout=max(0.01, duration))
        try:
            conn.request(operation.method, path, body=data, headers=headers)
            # HTTPResponse may detach a close-delimited SSE socket from conn.
            # Retain it so every read still uses the remaining subscription budget.
            transport_socket = conn.sock
            response = conn.getresponse()
            if not 200 <= response.status < 300:
                code, error_type = None, None
                if response.getheader("Content-Type", "").lower().startswith("application/json"):
                    try:
                        envelope = json.loads(response.read(8192))
                        candidate = envelope.get("error", {}).get("code")
                        if isinstance(candidate, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", candidate):
                            code = candidate
                        candidate_type = envelope.get("error", {}).get("type")
                        if isinstance(candidate_type, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", candidate_type):
                            error_type = candidate_type
                    except (ValueError, UnicodeError, AttributeError):
                        pass
                details = {"status": response.status, "code": code, "operation": name,
                           "mutation_may_have_been_admitted": operation.method != "GET" and response.status >= 500}
                if error_type is not None:
                    details["error_type"] = error_type
                if response.getheader("x-should-retry", "").strip().lower() == "false":
                    details["should_retry"] = False
                raise FelixError(f"Felix returned HTTP {response.status} for {name}.", **details)
            if stream:
                if not response.getheader("Content-Type", "").lower().startswith("text/event-stream"):
                    raise FelixError("Felix did not return an event stream. Retrieve durable session state.")
                durable = is_durable_stream(name)
                try:
                    return read_events(response, transport_socket, seconds, durable=durable)
                finally:
                    response.close()
            if operation.kind == "download":
                return download(response, output)
            payload = response.read(16 * 1024 * 1024 + 1)
            if len(payload) > 16 * 1024 * 1024:
                raise FelixError("API response exceeds 16 MiB. Use smaller pages.")
            try:
                return json.loads(payload) if payload else {}
            except (ValueError, UnicodeError):
                raise FelixError("Felix returned invalid JSON. Check the connection URL and installed release.") from None
        except (OSError, http.client.HTTPException):
            raise FelixError("Felix connection failed. Inspect durable state before repeating a write.",
                             operation=name, mutation_may_have_been_admitted=operation.method != "GET") from None
        finally:
            conn.close()

    def pages(self, name, *, params=None, query=None, timeout=None):
        """Collect all pages, including the environment-files inclusive page token."""
        query = list(query or [])
        if any(key == "before" for key, _ in query):
            raise FelixError("Use a single page for before cursors; --all supports forward traversal with after/page.")
        results, seen = [], set()
        for _ in range(1000):
            page = self.request(name, params=params, query=query, timeout=timeout)
            if not isinstance(page, dict) or not isinstance(page.get("data"), list):
                raise FelixError("Expected a paginated Felix list.")
            results.extend(page["data"])
            if not page.get("has_more"):
                return results
            environment = name == "environment-files.list"
            cursor = page.get("next") if environment else page.get("last_id")
            if not cursor or cursor in seen:
                raise FelixError("Felix returned a missing or repeated pagination cursor.")
            seen.add(cursor)
            query = [(k, v) for k, v in query if k not in {"after", "before", "page"}]
            query.append(("page" if environment else "after", cursor))
        raise FelixError("Pagination exceeded 1000 pages. Narrow the query.")


def multipart(path, purpose, expires_after):
    if purpose not in {"user_data", "vision", "assistants"}:
        raise FelixError("File purpose must be user_data, vision, or assistants.")
    path = Path(path)
    if not path.is_file() or path.stat().st_size > 5 * 1024 * 1024:
        raise FelixError("Choose a regular file no larger than 5 MiB.")
    filename = path.name
    if re.search(r'["\r\n\\]', filename):
        raise FelixError("Rename the upload file to remove quotes, backslashes, or line breaks.")
    fields = {"purpose": purpose}
    if expires_after is not None:
        if not 3600 <= expires_after <= 2592000:
            raise FelixError("File expiry must be 3600–2592000 seconds.")
        fields.update({"expires_after[anchor]": "created_at", "expires_after[seconds]": str(expires_after)})
    boundary = "felix-" + uuid.uuid4().hex
    chunks = []
    for key, value in fields.items():
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
    mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode())
    with path.open("rb") as stream:
        data = stream.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise FelixError("Upload file grew beyond 5 MiB.")
    chunks.extend([data, f"\r\n--{boundary}--\r\n".encode()])
    return b"".join(chunks), "multipart/form-data; boundary=" + boundary


def download(response, destination):
    destination = Path(destination).expanduser().absolute()
    if destination.exists() or destination.is_symlink():
        raise FelixError("Download destination exists. Choose a new output file.")
    fd, temporary = tempfile.mkstemp(dir=destination.parent, prefix=".felix-download-")
    size = 0
    try:
        with os.fdopen(fd, "wb") as stream:
            while chunk := response.read(64 * 1024):
                size += len(chunk)
                if size > 200 * 1024 * 1024:
                    raise FelixError("Download exceeds 200 MiB.")
                stream.write(chunk)
        declared = response.getheader("Content-Length")
        if declared is not None and int(declared) != size:
            raise FelixError("Download was incomplete; destination was not created.")
        # Exclusive creation, including a second process racing for the same destination.
        os.link(temporary, destination)
        return {"path": str(destination), "bytes": size}
    finally:
        os.unlink(temporary)


def read_events(response, transport_socket, seconds, durable=True):
    deadline = time.monotonic() + seconds
    events, buffer, size = [], b"", 0
    ended, reason = False, "deadline"
    try:
        while time.monotonic() < deadline:
            if transport_socket:
                transport_socket.settimeout(max(0.01, deadline - time.monotonic()))
            chunk = response.read1(4096)
            if not chunk:
                ended, reason = True, "eof"
                break
            size += len(chunk)
            if size > 2 * 1024 * 1024 or len(events) >= 1000:
                reason = "client_limit"
                break
            buffer += chunk
            buffer = buffer.replace(b"\r\n", b"\n")
            while b"\n\n" in buffer and len(events) < 1000:
                block, buffer = buffer.split(b"\n\n", 1)
                data = b"\n".join(line[5:].lstrip(b" ") for line in block.split(b"\n") if line.startswith(b"data:"))
                if data and data != b"[DONE]":
                    try:
                        events.append(json.loads(data))
                    except (ValueError, UnicodeError):
                        raise FelixError("Invalid SSE JSON. Retrieve durable turns/items.") from None
    except (socket.timeout, TimeoutError):
        pass
    except (OSError, http.client.HTTPException):
        reason = "disconnected"
    result = {"events": events, "stream_ended": ended, "stop_reason": reason}
    if durable:
        result.update({"execution_cancelled": False, "completion_requires_durable_turn": True})
    return result
