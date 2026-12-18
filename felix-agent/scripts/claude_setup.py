"""Select a saved Felix connection as Claude Code's Messages endpoint, without exposing keys."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from client import Client
from codex_setup import read_local, replace_files
from jsonc_config import Document, MISSING
from runtime import FelixError, local_lock, normalize_url, profile_name


STATE_FILE = "felix-agent-claude.json"
TOKEN_KEY = "ANTHROPIC_AUTH_TOKEN"
ENV_KEYS = ("ANTHROPIC_BASE_URL", TOKEN_KEY, "ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL")
# Non-secret env values whose prior state revert restores. The auth token is
# never persisted in state (mirroring codex_setup's SETTINGS exclusion): revert
# removes the applied token instead of restoring a previous one.
VALUE_KEYS = tuple(key for key in ENV_KEYS if key != TOKEN_KEY)


def claude_home():
    path = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")).expanduser().absolute()
    if path.is_symlink():
        raise FelixError("Claude config directory must not be a symbolic link for this operation.")
    return path


def settings_path():
    return claude_home() / "settings.json"


def empty_state():
    return {"version": 1, "connection": None, "before": {}, "applied": {},
            "applied_token_sha256": None, "env_before_present": False}


def token_digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest() if isinstance(value, str) else None


def state_document(raw):
    if raw is None:
        return empty_state()
    try:
        value = json.loads(raw)
        if value["version"] != 1 or not isinstance(value["before"], dict) or not isinstance(value["applied"], dict):
            raise ValueError()
        if value["connection"] is not None:
            profile_name(value["connection"])
        if type(value["env_before_present"]) is not bool:
            raise ValueError()
        if value.get("applied_token_sha256") is not None and not isinstance(value["applied_token_sha256"], str):
            raise ValueError()
        # No token value is ever stored in state, before or applied; only its digest.
        if any(key not in VALUE_KEYS for key in value["before"]):
            raise ValueError()
        if any(key not in VALUE_KEYS for key in value["applied"]):
            raise ValueError()
        for item in value["before"].values():
            if not isinstance(item, dict) or type(item.get("present")) is not bool:
                raise ValueError()
            if item["present"] and not isinstance(item.get("value"), str):
                raise ValueError()
        if any(not isinstance(item, str) for item in value["applied"].values()):
            raise ValueError()
        return value
    except (ValueError, KeyError, TypeError, FelixError):
        raise FelixError("Felix Claude Code setup state is invalid. Configuration was left unchanged.") from None


def parse_settings(raw):
    try:
        doc = Document(raw)
        env = doc.get(("env",))
        if env is not MISSING and not isinstance(env, dict):
            raise FelixError("Claude Code env settings must be an object. Configuration was left unchanged.")
        return doc
    except FelixError:
        raise FelixError("Claude Code settings.json is invalid or has incompatible objects. It was left unchanged.") from None


def read_documents():
    raw, state_raw = read_local(settings_path()), read_local(claude_home() / STATE_FILE)
    return raw, state_raw, parse_settings(raw), state_document(state_raw)


def commit(doc, state, raw, state_raw):
    replace_files({claude_home() / STATE_FILE: (json.dumps(state, indent=2) + "\n").encode(),
                   settings_path(): doc.bytes()},
                  {claude_home() / STATE_FILE: state_raw, settings_path(): raw})


def is_applied_value(key, env, state):
    if key == TOKEN_KEY:
        return token_digest(env.get(key)) == state.get("applied_token_sha256")
    return env.get(key) == state["applied"].get(key)


def current_env(doc):
    env = doc.get(("env",))
    return {} if env is MISSING else {key: value for key, value in env.items() if isinstance(value, str)}


def verify_messages(connection):
    """Return the Owner-configured model after proving this instance serves Messages.

    ``count_tokens`` admits no turn and stores nothing, and today always answers
    400 unsupported on a Messages-capable instance — exactly the evidence needed
    without running model work during setup.
    """
    client = Client(connection)
    agent = client.request("agents.get", params={"agent_id": "agent_felix"})
    model = agent.get("model") if isinstance(agent, dict) else None
    if not isinstance(model, str) or not model.strip() or len(model) > 256 or any(ord(c) < 33 or ord(c) == 127 for c in model):
        raise FelixError("Felix did not report a configured model. No configuration was changed.")
    try:
        client.request("messages.count_tokens",
                       body={"model": model, "messages": [{"role": "user", "content": "ping"}]})
    except FelixError as error:
        status = error.details.get("status")
        # Only the Anthropic-envelope unsupported answer proves this is the Messages route
        # with the right model; any other 400 (validation, gateway) must not pass setup.
        if status == 400 and error.details.get("error_type") == "invalid_request_error":
            return model
        if status == 404:
            raise FelixError("This Felix instance does not expose the Anthropic Messages API. "
                             "Upgrade Felix, then run setup again. No configuration was changed.") from None
        raise FelixError("Could not verify the Felix Messages API for this connection. No configuration was changed.",
                         status=status, operation="messages.count_tokens") from None
    return model


def anthropic_base_url(connection):
    value = normalize_url(connection["base_url"])
    return value[:-3] if value.endswith("/v1") else value


def configure(connections, name):
    name = profile_name(name)
    home = claude_home()
    with local_lock(connections.home, "claude:" + str(home)):
        raw, state_raw, doc, state = read_documents()
        env = current_env(doc)
        connection = connections.load(name)
        model = verify_messages(connection)
        applied = {"ANTHROPIC_BASE_URL": anthropic_base_url(connection),
                   "ANTHROPIC_MODEL": model,
                   "ANTHROPIC_SMALL_FAST_MODEL": model}
        if state["connection"] is None:
            state["before"] = {key: ({"present": True, "value": env[key]} if key in env else {"present": False})
                               for key in VALUE_KEYS}
            state["env_before_present"] = doc.get(("env",)) is not MISSING
        else:
            for key in VALUE_KEYS:
                current = {"present": True, "value": env[key]} if key in env else {"present": False}
                if not is_applied_value(key, env, state) and current != state["before"].get(key):
                    state["before"][key] = current
        for key, value in applied.items():
            doc = doc.edit(("env", key), value)
        doc = doc.edit(("env", "ANTHROPIC_AUTH_TOKEN"), connection["api_key"])
        state["connection"], state["applied"] = name, applied
        state["applied_token_sha256"] = token_digest(connection["api_key"])
        if connections.load(name) != connection:
            raise FelixError("The saved Felix connection changed during verification. Run setup again.")
        if read_local(settings_path()) != raw or read_local(home / STATE_FILE) != state_raw:
            raise FelixError("Claude Code configuration changed during verification. Retry without another editor.")
        commit(doc, state, raw, state_raw)
    return {"connection": name, "model": model, "base_url": applied["ANTHROPIC_BASE_URL"],
            "config_path": str(settings_path()), "active": True,
            "credential_source": "native", "credential_copied_to_private_config": True,
            "restart_claude_code": True,
            "note": "Start a new Claude Code session after switching instances. Setup verified agent discovery "
                    "and the Messages route without running a model turn; small/fast calls use the same "
                    "configured model, which Felix requires on every Messages request. Known limitation: "
                    "current Claude Code sends a system-role message inside messages[] that Felix rejects "
                    "with 400 today, so live Claude Code turns fail until the server folds system-role "
                    "messages in (frdteknikelektro/felix-agent#617)."}


def status(name=None):
    _raw, _state_raw, doc, state = read_documents()
    env = current_env(doc)
    selected = state["connection"]
    matches = selected is not None and (name is None or profile_name(name) == selected)
    configured = bool(matches and "ANTHROPIC_BASE_URL" in env)
    active = bool(configured and all(env.get(key) == value for key, value in state["applied"].items())
                  and token_digest(env.get("ANTHROPIC_AUTH_TOKEN")) == state.get("applied_token_sha256"))
    return {"connection": selected if matches else None,
            "configured": configured, "active": active,
            "base_url": env.get("ANTHROPIC_BASE_URL") if configured else None,
            "model": env.get("ANTHROPIC_MODEL") if configured else None,
            "credential_in_config": bool(env.get("ANTHROPIC_AUTH_TOKEN")) if configured else False,
            "config_path": str(settings_path())}


def revert(connections, name):
    name = profile_name(name)
    home = claude_home()
    with local_lock(connections.home, "claude:" + str(home)):
        raw, state_raw, doc, state = read_documents()
        if state["connection"] != name:
            return {"connection": name, "reverted": False, "credential_removed": False}
        env = current_env(doc)
        restored, retained = [], []
        for key in ENV_KEYS:
            if is_applied_value(key, env, state):
                # The applied token is removed, never restored to a stored prior value.
                previous = state["before"].get(key, {"present": False}) if key != TOKEN_KEY else {"present": False}
                doc = doc.edit(("env", key), previous["value"]) if previous["present"] else doc.edit(("env", key))
                restored.append(key)
            elif key in env:
                retained.append(key)
        env_now = doc.get(("env",))
        if isinstance(env_now, dict) and not env_now and not state["env_before_present"]:
            doc = doc.edit(("env",))
        state = empty_state()
        commit(doc, state, raw, state_raw)
    return {"connection": name, "reverted": True, "restored_env_keys": restored,
            "retained_custom_env_keys": retained, "credential_removed": False,
            "restart_claude_code": True}
