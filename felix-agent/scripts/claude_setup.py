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
AUTO_COMPACT_WINDOW_KEY = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
AUTO_COMPACT_WINDOW = "1000000"
LEGACY_COMPACT_KEY = "DISABLE_AUTO_COMPACT"
ENV_KEYS = ("ANTHROPIC_BASE_URL", TOKEN_KEY, "ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL",
            AUTO_COMPACT_WINDOW_KEY, LEGACY_COMPACT_KEY)
# Non-secret env values whose prior state revert restores. The auth token is
# never persisted in state (mirroring codex_setup's SETTINGS exclusion): revert
# removes the applied token instead of restoring a previous one. The legacy
# DISABLE_AUTO_COMPACT key stays accepted in state version 1 so setups written
# by plugin 0.6.1 can migrate cleanly.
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
            "applied_token_sha256": None, "env_before_present": False, "retired": []}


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
        retired = value.get("retired", [])
        if not isinstance(retired, list) or any(key not in VALUE_KEYS for key in retired):
            raise ValueError()
        value["retired"] = retired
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
    return key in state["applied"] and env.get(key) == state["applied"][key]


def current_env(doc):
    env = doc.get(("env",))
    return {} if env is MISSING else {key: value for key, value in env.items() if isinstance(value, str)}


def valid_model_id(value):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= 256
            and not any(ord(c) < 33 or ord(c) == 127 for c in value))


def probe_count_tokens(client, operation, model):
    """Prove a Messages route with a no-work probe.

    ``count_tokens`` admits no turn and stores nothing, and today always answers
    400 unsupported on a Messages-capable instance — exactly the evidence needed
    without running model work during setup. Only that Anthropic-envelope answer
    proves the route with the right model; any other 400 must not pass setup.
    """
    try:
        client.request(operation, body={"model": model, "messages": [{"role": "user", "content": "ping"}]})
    except FelixError as error:
        status = error.details.get("status")
        if status == 400 and error.details.get("error_type") == "invalid_request_error":
            return
        if status == 404:
            raise FelixError("This server instance does not expose the Anthropic Messages API. "
                             "Upgrade the server, then run setup again. No configuration was changed.") from None
        raise FelixError("Could not verify the Messages API for this connection. No configuration was changed.",
                         status=status, operation=operation) from None


def advertised_model(listing):
    data = listing.get("data") if isinstance(listing, dict) else None
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        return None
    ids = [item.get("id") for item in data]
    return ids[0] if len(ids) == 1 and valid_model_id(ids[0]) else None


def verify_messages(connection):
    """Return (model_id, use_anthropic_mount) after proving this instance serves Messages.

    Servers with the /anthropic mount advertise one stable model ID
    (``claude-felix``); older servers fall back to the configured model from
    agent discovery on the classic endpoint.
    """
    client = Client(connection)
    try:
        listing = client.request("anthropic.models.list")
    except FelixError as error:
        if error.details.get("status") != 404:
            raise FelixError("Could not verify the server's model listing for this connection. "
                             "No configuration was changed.",
                             status=error.details.get("status"), operation="anthropic.models.list") from None
        agent = client.request("agents.get", params={"agent_id": "agent_felix"})
        model = agent.get("model") if isinstance(agent, dict) else None
        if not valid_model_id(model):
            raise FelixError("The server did not report a configured model. No configuration was changed.")
        probe_count_tokens(client, "messages.count_tokens", model)
        return model, False
    model = advertised_model(listing)
    if model is None:
        raise FelixError("The server must advertise exactly one model on its /anthropic listing. "
                         "No configuration was changed.")
    probe_count_tokens(client, "anthropic.count_tokens", model)
    return model, True


def anthropic_base_url(connection, use_anthropic=False):
    value = normalize_url(connection["base_url"])
    root = value[:-3] if value.endswith("/v1") else value
    return root + "/anthropic" if use_anthropic else root


def desktop_values(connection):
    """Non-secret Claude Desktop gateway values for one saved connection."""
    client = Client(connection)
    result = {"provider": "Gateway", "auth_scheme": "Bearer",
              "anthropic_base_url": anthropic_base_url(connection, True)}
    try:
        listing = client.request("anthropic.models.list")
    except FelixError as error:
        if error.details.get("status") != 404:
            raise FelixError("Could not verify the server's model listing for this connection.",
                             status=error.details.get("status"), operation="anthropic.models.list") from None
        agent = client.request("agents.get", params={"agent_id": "agent_felix"})
        model = agent.get("model") if isinstance(agent, dict) else None
        result.update({"supported": False, "model_id": model if valid_model_id(model) else None,
                       "legacy_base_url": anthropic_base_url(connection),
                       "server_requirement": "Claude Desktop gateway needs the /anthropic mount "
                                             "(server 0027fbb6 or later); this server only offers the "
                                             "classic endpoint — use Claude Code setup instead.",
                       "note": "Enter your API Contact key yourself in Claude Desktop; never paste it into chat."})
        return result
    model = advertised_model(listing)
    if model is None:
        raise FelixError("The server must advertise exactly one model on its /anthropic listing.")
    result.update({"supported": True, "model_id": model,
                   "models_url": result["anthropic_base_url"] + "/v1/models",
                   "note": "In Claude Desktop choose Developer → Configure Third-Party Inference, enter "
                           "these values with Models left empty for discovery, and type your API Contact "
                           "key yourself; never paste it into chat."})
    return result


def configure(connections, name):
    name = profile_name(name)
    home = claude_home()
    with local_lock(connections.home, "claude:" + str(home)):
        raw, state_raw, doc, state = read_documents()
        env = current_env(doc)
        connection = connections.load(name)
        model, use_anthropic = verify_messages(connection)
        # Claude Code's assumed window for unrecognized gateway IDs varies by
        # version; pin 1M so automatic compaction stays a high backstop above
        # the server's own compaction threshold. Manual /compact remains available.
        applied = {"ANTHROPIC_BASE_URL": anthropic_base_url(connection, use_anthropic),
                   "ANTHROPIC_MODEL": model,
                   "ANTHROPIC_SMALL_FAST_MODEL": model,
                   AUTO_COMPACT_WINDOW_KEY: AUTO_COMPACT_WINDOW}
        legacy_applied = is_applied_value(LEGACY_COMPACT_KEY, env, state)
        # Keys this setup removed during migration, kept so revert can restore
        # their pre-first-setup value.
        retired = [key for key in state.get("retired", [])
                   if key != LEGACY_COMPACT_KEY or LEGACY_COMPACT_KEY not in env]
        if state["connection"] is None:
            state["before"] = {key: ({"present": True, "value": env[key]} if key in env else {"present": False})
                               for key in VALUE_KEYS}
            state["env_before_present"] = doc.get(("env",)) is not MISSING
            retired = []
        else:
            for key in VALUE_KEYS:
                if key == LEGACY_COMPACT_KEY and LEGACY_COMPACT_KEY in state.get("retired", []) and key not in env:
                    continue
                current = {"present": True, "value": env[key]} if key in env else {"present": False}
                if not is_applied_value(key, env, state) and current != state["before"].get(key):
                    state["before"][key] = current
            if legacy_applied and LEGACY_COMPACT_KEY not in retired:
                retired.append(LEGACY_COMPACT_KEY)
        for key, value in applied.items():
            doc = doc.edit(("env", key), value)
        if legacy_applied:
            doc = doc.edit(("env", LEGACY_COMPACT_KEY))
        doc = doc.edit(("env", "ANTHROPIC_AUTH_TOKEN"), connection["api_key"])
        state["connection"], state["applied"] = name, applied
        state["retired"] = retired
        state["applied_token_sha256"] = token_digest(connection["api_key"])
        if connections.load(name) != connection:
            raise FelixError("The saved Felix connection changed during verification. Run setup again.")
        if read_local(settings_path()) != raw or read_local(home / STATE_FILE) != state_raw:
            raise FelixError("Claude Code configuration changed during verification. Retry without another editor.")
        commit(doc, state, raw, state_raw)
    if use_anthropic:
        note = ("Start a new Claude Code session after switching instances. Setup verified the /anthropic "
                "model listing and a no-work count_tokens probe without running a model turn; the advertised "
                "model ID is stable across server model changes. Live turns require server bbe8a9b2 (#618) "
                "or later for system-role acceptance (included in every server with the /anthropic mount). "
                "Automatic compaction uses a 1M-token window (CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000) "
                "above the server's own compaction threshold; manual /compact still works.")
    else:
        note = ("Start a new Claude Code session after switching instances. This older server has no "
                "/anthropic mount: configured the classic endpoint with the configured model from agent "
                "discovery. Rerun setup after upgrading the server to 0027fbb6 or later to switch to the "
                "stable model ID. Live turns require server bbe8a9b2 (#618) or later for system-role acceptance. "
                "Automatic compaction uses a 1M-token window (CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000) "
                "above the server's own compaction threshold; manual /compact still works.")
    return {"connection": name, "model": model, "base_url": applied["ANTHROPIC_BASE_URL"],
            "config_path": str(settings_path()), "active": True,
            "credential_source": "native", "credential_copied_to_private_config": True,
            "restart_claude_code": True, "note": note}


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
            elif key == LEGACY_COMPACT_KEY and key in state.get("retired", []) and key not in env:
                previous = state["before"].get(key, {"present": False})
                if previous["present"]:
                    doc = doc.edit(("env", key), previous["value"])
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
