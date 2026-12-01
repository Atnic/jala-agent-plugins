"""Durable submission receipts and waits bound to a specific Felix turn."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time
import uuid

from runtime import FelixError, local_lock, write_json

TERMINAL = {"completed", "failed", "cancelled"}


def messages(value):
    if isinstance(value, str):
        if not value.strip():
            raise FelixError("Input must contain nonblank text.")
        return [{"role": "user", "content": [{"type": "input_text", "text": value}]}]
    if not isinstance(value, list) or not value:
        raise FelixError("Input must be text or a nonempty array of user messages.")
    return value


class Sessions:
    def __init__(self, client, home, connection_name):
        self.client, self.home, self.name = client, Path(home), connection_name
        identity = connection_name + ":" + client.connection["revision"]
        self.identity = hashlib.sha256(identity.encode()).hexdigest()

    def receipt_path(self, key):
        return self.home / "receipts" / self.identity / (hashlib.sha256(key.encode()).hexdigest() + ".json")

    def turns(self, session_id):
        return self.client.pages("turns.list", params={"session_id": session_id}, query=[("limit", "100"), ("order", "asc")])

    def bind(self, receipt, path):
        candidates = [t["id"] for t in self.turns(receipt["session_id"]) if t["id"] not in receipt["prior_turn_ids"]]
        receipt["candidate_turn_ids"] = candidates
        receipt["correlation_checked"] = True
        if len(candidates) == 1:
            receipt["turn_id"] = candidates[0]
        write_json(path, receipt)
        return receipt

    def result(self, receipt, path, seconds):
        base = {"connection": self.name, "session_id": receipt["session_id"],
                "receipt": str(path), "idempotency_key": receipt.get("idempotency_key")}
        if not receipt.get("turn_id"):
            return {**base, "admitted": receipt.get("state") == "admitted", "turn_correlation": "ambiguous",
                    "candidate_turn_ids": receipt.get("candidate_turn_ids", []),
                    "note": "Inspect durable turns; another client may share this API Contact. Choose an explicit turn to wait on."}
        try:
            return {**base, "admitted": True, **self.wait(receipt["session_id"], receipt["turn_id"], seconds)}
        except FelixError as error:
            error.details.update({**base, "admitted": True, "turn_id": receipt["turn_id"]})
            raise

    def start(self, value, seconds=20, metadata=None):
        path = self.receipt_path("create:" + str(uuid.uuid4()))
        receipt = {"state": "pending", "operation": "sessions.create", "prior_turn_ids": []}
        write_json(path, receipt)
        body = {"agent_id": "agent_felix", "environment": {"type": "none"}, "input": messages(value)}
        if metadata is not None:
            body["metadata"] = metadata
        try:
            resource = self.client.request("sessions.create", body=body)
        except FelixError as error:
            receipt["state"] = "uncertain"
            write_json(path, receipt)
            error.details.update({"receipt": str(path), "note": "Creation has no idempotency guarantee. Inspect sessions before creating again."})
            raise
        receipt.update({"session_id": resource["id"], "state": "admitted"})
        write_json(path, receipt)
        try:
            self.bind(receipt, path)
        except FelixError as error:
            error.details.update({"receipt": str(path), "session_id": resource["id"], "admitted": True})
            raise
        return self.result(receipt, path, seconds)

    def send(self, session_id, value, seconds=20, key=None, retry_uncertain=False):
        key = key or str(uuid.uuid4())
        body = {"events": [{"type": "agent.session.input.message", "input": messages(value)}]}
        digest = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        path = self.receipt_path(session_id + ":" + key)
        with local_lock(self.home, self.identity + ":" + session_id):
            if path.exists():
                receipt = json.loads(path.read_text(encoding="utf-8"))
                if receipt["request_hash"] != digest:
                    raise FelixError("This idempotency key was already used locally for different input.")
                if receipt.get("turn_id"):
                    return self.result(receipt, path, seconds)
                if receipt["state"] == "admitted":
                    if not receipt.get("correlation_checked"):
                        self.bind(receipt, path)
                    return self.result(receipt, path, seconds)
                if not retry_uncertain:
                    raise FelixError("Prior submission outcome is uncertain. Inspect history; use --retry-uncertain only to explicitly resubmit the same keyed message.",
                                     session_id=session_id, idempotency_key=key, receipt=str(path))
            else:
                receipt = {"state": "pending", "session_id": session_id, "idempotency_key": key,
                           "request_hash": digest, "prior_turn_ids": [t["id"] for t in self.turns(session_id)]}
                write_json(path, receipt)
            try:
                self.client.request("events.send", params={"session_id": session_id}, body=body, idempotency_key=key)
            except FelixError as error:
                receipt["state"] = "uncertain"
                write_json(path, receipt)
                error.details.update({"session_id": session_id, "idempotency_key": key, "receipt": str(path)})
                raise
            receipt["state"] = "admitted"
            write_json(path, receipt)
            try:
                self.bind(receipt, path)
            except FelixError as error:
                error.details.update({"session_id": session_id, "idempotency_key": key, "receipt": str(path), "admitted": True})
                raise
            # Release the local submission lock before the bounded execution wait.
        return self.result(receipt, path, seconds)

    def wait(self, session_id, turn_id, seconds=20):
        if not 0 <= seconds <= 300:
            raise FelixError("Wait duration must be between 0 and 300 seconds.")
        deadline = time.monotonic() + seconds
        params = {"session_id": session_id, "turn_id": turn_id}
        while True:
            remaining = max(0, deadline - time.monotonic())
            try:
                turn = self.client.request("turns.get", params=params, timeout=max(0.05, remaining) if seconds else 5)
            except FelixError as error:
                if error.details.get("status") is None and seconds and time.monotonic() >= deadline:
                    return {"session_id": session_id, "turn_id": turn_id, "terminal": False,
                            "wait_timed_out": True, "execution_cancelled": False, "observation_failed": True}
                raise
            terminal = turn.get("status") in TERMINAL
            if terminal or time.monotonic() >= deadline or seconds == 0:
                result = {"session_id": session_id, "turn_id": turn_id, "turn": turn, "terminal": terminal,
                          "wait_timed_out": not terminal, "execution_cancelled": False}
                if terminal:
                    result["items"] = self.client.pages("turns.items", params=params, query=[("limit", "100"), ("order", "asc")])
                    result["note"] = "Turn completion is execution evidence; read the reply for permission requests or task limitations."
                return result
            time.sleep(min(0.5, max(0, deadline - time.monotonic())))
