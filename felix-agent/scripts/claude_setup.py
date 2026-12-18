"""Select a saved Felix connection as Claude Code's Messages endpoint, without exposing keys."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import sys
import uuid

from client import Client
from codex_setup import private_write, read_local, replace_files
from jsonc_config import Document, MISSING
from runtime import FelixError, local_lock, normalize_url, profile_name


STATE_FILE = "felix-agent-claude.json"
DESKTOP_STATE_FILE = "felix-agent-claude-desktop.json"
LEGACY_DESKTOP_PROFILE_NAME = "Felix Agent"
DEFAULT_AGENT_NAME = "Felix"
TOKEN_KEY = "ANTHROPIC_AUTH_TOKEN"
AUTO_COMPACT_WINDOW_KEY = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
AUTO_COMPACT_WINDOW = "1000000"
ENV_KEYS = ("ANTHROPIC_BASE_URL", TOKEN_KEY, "ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL",
            AUTO_COMPACT_WINDOW_KEY)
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


def valid_agent_name(value):
    if not isinstance(value, str):
        return None
    value = " ".join(value.split())
    return value if 1 <= len(value) <= 80 and value.isprintable() else None


def advertised_model(listing):
    data = listing.get("data") if isinstance(listing, dict) else None
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        return None
    ids = [item.get("id") for item in data]
    return ids[0] if len(ids) == 1 and valid_model_id(ids[0]) else None


def advertised_agent_name(listing):
    data = listing.get("data") if isinstance(listing, dict) else None
    if not isinstance(data, list) or len(data) != 1 or not isinstance(data[0], dict):
        return None
    return valid_agent_name(data[0].get("display_name"))


def verify_messages(connection):
    """Return (model_id, use_anthropic_mount, agent_name) after proving this instance serves Messages.

    Servers with the /anthropic mount advertise one stable model ID
    (``claude-felix``) and the agent name as display_name; older servers fall
    back to the configured model from agent discovery on the classic endpoint.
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
        name = agent.get("name") if isinstance(agent, dict) else None
        probe_count_tokens(client, "messages.count_tokens", model)
        return model, False, valid_agent_name(name)
    model = advertised_model(listing)
    if model is None:
        raise FelixError("The server must advertise exactly one model on its /anthropic listing. "
                         "No configuration was changed.")
    probe_count_tokens(client, "anthropic.count_tokens", model)
    return model, True, advertised_agent_name(listing)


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
    agent_name = advertised_agent_name(listing) or DEFAULT_AGENT_NAME
    result.update({"supported": True, "model_id": model, "agent_name": agent_name,
                   "model_entry": desktop_model_entry(model, agent_name),
                   "models_url": result["anthropic_base_url"] + "/v1/models",
                   "note": "In Claude Desktop choose Developer → Configure Third-Party Inference, enter "
                           "these values with the model entry declaring supports1m and prefer1m (so Desktop "
                           "uses a 1M window), and type your API Contact key yourself; never paste it into "
                           "chat. Or run --connection NAME setup-claude-desktop to write the profile."})
    return result


def desktop_model_entry(model, agent_name=None):
    return {"name": model, "labelOverride": agent_name or DEFAULT_AGENT_NAME,
            "supports1m": True, "prefer1m": True}


def claude_desktop_config_dir():
    override = os.environ.get("CLAUDE_DESKTOP_CONFIG_DIR")
    if override:
        path = Path(override).expanduser().absolute()
    elif sys.platform == "darwin":
        path = Path.home() / "Library" / "Application Support" / "Claude-3p" / "configLibrary"
    elif sys.platform == "win32":
        path = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "Claude-3p" / "configLibrary"
    else:
        path = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "Claude-3p" / "configLibrary"
    if path.is_symlink():
        raise FelixError("Claude Desktop config directory must not be a symbolic link for this operation.")
    return path


def desktop_paths():
    config_dir = claude_desktop_config_dir()
    return config_dir, config_dir / "_meta.json", config_dir.parent / DESKTOP_STATE_FILE


def desktop_app_config_path(config_dir):
    return config_dir.parent / "claude_desktop_config.json"


def desktop_profile_path(config_dir, profile_id):
    return config_dir / (profile_id + ".json")


def parse_desktop_json(raw, label):
    if raw is None:
        return None
    try:
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError()
        return value
    except (ValueError, UnicodeError, TypeError):
        raise FelixError(f"Claude Desktop {label} is invalid or has incompatible contents. "
                         "Configuration was left unchanged.") from None


def parse_desktop_meta(raw):
    if raw is None:
        return {"appliedId": "", "entries": []}
    value = parse_desktop_json(raw, "_meta.json")
    entries = value.setdefault("entries", [])
    if not isinstance(entries, list) or any(
            not isinstance(item, dict) or not isinstance(item.get("id"), str)
            or not re.fullmatch(r"[a-f0-9-]{36}", item["id"])
            or not isinstance(item.get("name"), str) for item in entries):
        raise FelixError("Claude Desktop _meta.json is invalid or has incompatible contents. "
                         "Configuration was left unchanged.")
    if not isinstance(value.setdefault("appliedId", ""), str):
        raise FelixError("Claude Desktop _meta.json is invalid or has incompatible contents. "
                         "Configuration was left unchanged.")
    return value


def desktop_empty_state():
    return {"version": 1, "connection": None, "profile_id": None,
            "profile_name": DEFAULT_AGENT_NAME,
            "profile_before": {"present": False},
            "entry_before": {"present": False},
            "meta_existed": False,
            "applied_id_before": None,
            "app_config_existed": False,
            "deployment_mode_before": {"present": False},
            "applied": {},
            "applied_key_sha256": None}


def desktop_state_document(raw):
    if raw is None:
        return desktop_empty_state()
    try:
        value = json.loads(raw)
        stored_name = value.get("profile_name")
        if value["version"] != 1 or not isinstance(stored_name, str) or valid_agent_name(stored_name) != stored_name:
            raise ValueError()
        if value["connection"] is not None:
            profile_name(value["connection"])
        profile_id = value["profile_id"]
        if value["connection"] is None:
            if profile_id is not None:
                raise ValueError()
        elif not isinstance(profile_id, str) or not re.fullmatch(r"[a-f0-9-]{36}", profile_id):
            raise ValueError()
        for field in ("profile_before", "entry_before"):
            item = value[field]
            if not isinstance(item, dict) or type(item.get("present")) is not bool:
                raise ValueError()
            if item["present"] and not isinstance(item.get("value"), dict):
                raise ValueError()
        if type(value["meta_existed"]) is not bool:
            raise ValueError()
        if value.get("applied_id_before") is not None and not isinstance(value["applied_id_before"], str):
            raise ValueError()
        if "app_config_existed" in value:
            if type(value["app_config_existed"]) is not bool:
                raise ValueError()
        else:
            value["app_config_existed"] = None
        if "deployment_mode_before" in value:
            mode = value["deployment_mode_before"]
            if (not isinstance(mode, dict) or type(mode.get("present")) is not bool
                    or (mode["present"] and not isinstance(mode.get("value"), str))):
                raise ValueError()
        else:
            # State written before deployment-mode tracking existed; leave the
            # app config untouched on revert for those older states.
            value["deployment_mode_before"] = None
        if not isinstance(value["applied"], dict) or "inferenceGatewayApiKey" in value["applied"]:
            raise ValueError()
        if value.get("applied_key_sha256") is not None and not isinstance(value["applied_key_sha256"], str):
            raise ValueError()
        return value
    except (ValueError, KeyError, TypeError, FelixError):
        raise FelixError("Felix Claude Desktop setup state is invalid. Configuration was left unchanged.") from None


def desktop_replace_files(changes, originals):
    written = []
    try:
        for path, raw in changes.items():
            if read_local(path) != originals[path]:
                raise FelixError("Claude Desktop configuration changed during verification. "
                                 "Retry after the other editor finishes.")
            if raw is None:
                if path.is_symlink():
                    raise FelixError("Claude Desktop setup cannot replace symbolic links.")
                path.unlink(missing_ok=True)
            else:
                private_write(path, raw)
            written.append(path)
    except Exception:
        rollback_failed = False
        for path in reversed(written):
            try:
                if originals[path] is None:
                    path.unlink(missing_ok=True)
                else:
                    private_write(path, originals[path])
            except Exception:
                rollback_failed = True
        raise FelixError("Claude Desktop setup could not finish. Check local file permissions and retry.",
                         rollback_completed=not rollback_failed,
                         configuration_changed=rollback_failed) from None


def desktop_profile_matches(profile, state):
    applied = state["applied"]
    key = profile.get("inferenceGatewayApiKey") if isinstance(profile, dict) else None
    credential_matches = (token_digest(key) == state.get("applied_key_sha256")
                          or (isinstance(key, str) and key.strip().startswith("__sealed__:v1:")))
    return (isinstance(profile, dict)
            and set(profile) == set(applied) | {"inferenceGatewayApiKey"}
            and all(profile.get(key) == value for key, value in applied.items())
            and credential_matches)


def desktop_deployment_mode_before(app_config):
    if isinstance(app_config, dict) and isinstance(app_config.get("deploymentMode"), str):
        return {"present": True, "value": app_config["deploymentMode"]}
    return {"present": False}


def configure_desktop(connections, name):
    name = profile_name(name)
    config_dir, meta_path, state_path = desktop_paths()
    app_config_path = desktop_app_config_path(config_dir)
    with local_lock(connections.home, "claude-desktop:" + str(config_dir)):
        meta_raw, state_raw = read_local(meta_path), read_local(state_path)
        app_config_raw = read_local(app_config_path)
        meta = parse_desktop_meta(meta_raw)
        state = desktop_state_document(state_raw)
        app_config = parse_desktop_json(app_config_raw, "claude_desktop_config.json") or {}
        connection = connections.load(name)
        model, use_anthropic, advertised_name = verify_messages(connection)
        if not use_anthropic:
            raise FelixError("Claude Desktop gateway needs the /anthropic mount (server 0027fbb6 or later); "
                             "this server only offers the classic endpoint — use Claude Code setup instead. "
                             "No configuration was changed.")
        profile_title = advertised_name or DEFAULT_AGENT_NAME
        entries = meta["entries"]
        if state["connection"] is not None:
            profile_id = state["profile_id"]
            if not isinstance(profile_id, str):
                raise FelixError("Felix Claude Desktop setup state is invalid. Configuration was left unchanged.")
            profile_path = desktop_profile_path(config_dir, profile_id)
            profile_raw = read_local(profile_path)
        else:
            existing = next((item for item in entries if item.get("name") == profile_title), None)
            if existing is None and profile_title != LEGACY_DESKTOP_PROFILE_NAME:
                legacy = next((item for item in entries if item.get("name") == LEGACY_DESKTOP_PROFILE_NAME), None)
                if legacy is not None:
                    legacy_path = desktop_profile_path(config_dir, legacy["id"])
                    legacy_raw = read_local(legacy_path)
                    legacy_profile = (parse_desktop_json(legacy_raw, f"profile {legacy['id']}")
                                      if legacy_raw is not None else None)
                    if legacy_profile in (None, {}):
                        existing = legacy
            if existing is not None:
                profile_id = existing["id"]
            else:
                ids = {item["id"] for item in entries}
                profile_id = str(uuid.uuid4())
                while profile_id in ids:
                    profile_id = str(uuid.uuid4())
            profile_path = desktop_profile_path(config_dir, profile_id)
            profile_raw = read_local(profile_path)
            existing_profile = (parse_desktop_json(profile_raw, f"profile {profile_id}")
                                if profile_raw is not None else None)
            if existing_profile not in (None, {}):
                raise FelixError(f"A Claude Desktop profile named '{profile_title}' already exists without Felix "
                                 "setup ownership. Rename or remove it in Developer → Configure Third-Party "
                                 "Inference, then retry. Configuration was left unchanged.")
            state["profile_before"] = ({"present": True, "value": existing_profile}
                                       if profile_raw is not None else {"present": False})
            state["entry_before"] = ({"present": True, "value": dict(existing)}
                                     if existing is not None else {"present": False})
            state["meta_existed"] = meta_raw is not None
            state["applied_id_before"] = meta.get("appliedId") if meta_raw is not None else None
            state["app_config_existed"] = app_config_raw is not None
            state["deployment_mode_before"] = desktop_deployment_mode_before(app_config)
        if state.get("deployment_mode_before") is None:
            state["app_config_existed"] = app_config_raw is not None
            state["deployment_mode_before"] = desktop_deployment_mode_before(app_config)
        app_config["deploymentMode"] = "3p"
        base_url = anthropic_base_url(connection, True)
        profile = {
            "inferenceProvider": "gateway",
            "inferenceCredentialKind": "static",
            "inferenceGatewayBaseUrl": base_url,
            "inferenceGatewayAuthScheme": "bearer",
            "inferenceGatewayApiKey": connection["api_key"],
            "inferenceModels": [desktop_model_entry(model, profile_title)],
        }
        applied = {key: value for key, value in profile.items() if key != "inferenceGatewayApiKey"}
        existing_entry = next((item for item in entries if item.get("id") == profile_id), None)
        if existing_entry is None:
            entries.append({"id": profile_id, "name": profile_title})
        else:
            existing_entry["name"] = profile_title
        meta["appliedId"] = profile_id
        state["connection"] = name
        state["profile_id"] = profile_id
        state["profile_name"] = profile_title
        state["applied"] = applied
        state["applied_key_sha256"] = token_digest(connection["api_key"])
        profile_bytes = (json.dumps(profile, indent=2) + "\n").encode()
        meta_bytes = (json.dumps(meta, indent=2) + "\n").encode()
        app_config_bytes = (json.dumps(app_config, indent=2) + "\n").encode()
        state_bytes = (json.dumps(state, indent=2) + "\n").encode()
        if connections.load(name) != connection:
            raise FelixError("The saved Felix connection changed during verification. Run setup again.")
        if (read_local(meta_path) != meta_raw or read_local(state_path) != state_raw
                or read_local(profile_path) != profile_raw
                or read_local(app_config_path) != app_config_raw):
            raise FelixError("Claude Desktop configuration changed during verification. "
                             "Retry without another editor.")
        desktop_replace_files({profile_path: profile_bytes, meta_path: meta_bytes,
                               app_config_path: app_config_bytes, state_path: state_bytes},
                              {profile_path: profile_raw, meta_path: meta_raw,
                               app_config_path: app_config_raw, state_path: state_raw})
    note = (f"Quit and reopen Claude Desktop after setup: it will open in third-party mode with the "
            f"{profile_title} profile applied. Setup verified the /anthropic model listing and a no-work "
            "count_tokens probe without running a model turn; the profile declares a 1M context window "
            "(supports1m/prefer1m), so Desktop no longer assumes 200K. Live turns require server bbe8a9b2 "
            "(#618) or later. The saved API Contact key is copied into the private Claude Desktop profile "
            "file; revert-claude-desktop restores prior configuration.")
    return {"connection": name, "profile_id": profile_id, "profile_name": profile_title,
            "model": model, "base_url": base_url, "profile_path": str(profile_path),
            "config_path": str(config_dir), "active": True,
            "credential_source": "native", "credential_copied_to_private_config": True,
            "restart_claude_desktop": True, "note": note}


def desktop_status(name=None):
    config_dir, meta_path, state_path = desktop_paths()
    meta = parse_desktop_meta(read_local(meta_path))
    state = desktop_state_document(read_local(state_path))
    app_config_path = desktop_app_config_path(config_dir)
    app_config = parse_desktop_json(read_local(app_config_path), "claude_desktop_config.json") or {}
    deployment_mode = app_config.get("deploymentMode")
    selected = state["connection"]
    matches = selected is not None and (name is None or profile_name(name) == selected)
    profile_id = state["profile_id"]
    profile_path = desktop_profile_path(config_dir, profile_id) if profile_id else None
    profile_raw = read_local(profile_path) if profile_path is not None else None
    profile = parse_desktop_json(profile_raw, f"profile {profile_id}") if profile_raw is not None else None
    entry_present = profile_id is not None and any(item.get("id") == profile_id for item in meta["entries"])
    configured = bool(matches and entry_present and profile is not None)
    active = bool(configured and deployment_mode == "3p" and meta.get("appliedId") == profile_id
                  and desktop_profile_matches(profile, state))
    models = profile.get("inferenceModels") if configured else None
    model = (models[0].get("name") if isinstance(models, list) and models
             and isinstance(models[0], dict) else None)
    return {"connection": selected if matches else None,
            "profile_id": profile_id if matches else None,
            "profile_name": state["profile_name"] if matches else None,
            "configured": configured, "active": active,
            "base_url": profile.get("inferenceGatewayBaseUrl") if configured else None,
            "model": model if configured else None,
            "credential_in_config": bool(profile.get("inferenceGatewayApiKey")) if configured else False,
            "deployment_mode": deployment_mode if isinstance(deployment_mode, str) else None,
            "config_path": str(config_dir),
            "profile_path": str(profile_path) if profile_path is not None and matches else None}


def revert_desktop(connections, name):
    name = profile_name(name)
    config_dir, meta_path, state_path = desktop_paths()
    app_config_path = desktop_app_config_path(config_dir)
    with local_lock(connections.home, "claude-desktop:" + str(config_dir)):
        meta_raw, state_raw = read_local(meta_path), read_local(state_path)
        state = desktop_state_document(state_raw)
        if state["connection"] != name:
            return {"connection": name, "reverted": False, "credential_removed": False}
        app_config_raw = read_local(app_config_path)
        app_config = parse_desktop_json(app_config_raw, "claude_desktop_config.json") or {}
        meta = parse_desktop_meta(meta_raw)
        profile_id = state["profile_id"]
        profile_path = desktop_profile_path(config_dir, profile_id)
        profile_raw = read_local(profile_path)
        profile = parse_desktop_json(profile_raw, f"profile {profile_id}") if profile_raw is not None else None
        if profile is not None and not desktop_profile_matches(profile, state):
            return {"connection": name, "reverted": False, "retained_custom_profile": True,
                    "profile_path": str(profile_path), "credential_removed": False}
        entries = meta["entries"]
        if state["entry_before"]["present"]:
            before_entry = dict(state["entry_before"]["value"])
            restored_entries, replaced = [], False
            for item in entries:
                if item.get("id") == profile_id:
                    if not replaced:
                        restored_entries.append(before_entry)
                        replaced = True
                else:
                    restored_entries.append(item)
            if not replaced:
                restored_entries.append(before_entry)
            entries = restored_entries
        else:
            entries = [item for item in entries if item.get("id") != profile_id]
        meta["entries"] = entries
        if state["meta_existed"]:
            old = state.get("applied_id_before")
            ids = {item["id"] for item in entries}
            if isinstance(old, str) and (old in ids or old == ""):
                meta["appliedId"] = old
            elif entries:
                meta["appliedId"] = entries[0]["id"]
            else:
                meta["appliedId"] = ""
            meta_bytes = (json.dumps(meta, indent=2) + "\n").encode()
        elif entries:
            meta["appliedId"] = entries[0]["id"]
            meta_bytes = (json.dumps(meta, indent=2) + "\n").encode()
        else:
            meta_bytes = None
        profile_bytes = None
        if state["profile_before"]["present"]:
            profile_bytes = (json.dumps(state["profile_before"]["value"], indent=2) + "\n").encode()
        changes = {profile_path: profile_bytes, meta_path: meta_bytes,
                   state_path: (json.dumps(desktop_empty_state(), indent=2) + "\n").encode()}
        originals = {profile_path: profile_raw, meta_path: meta_raw, state_path: state_raw}
        restored_deployment_mode = state.get("deployment_mode_before") is not None
        if restored_deployment_mode:
            mode_before = state["deployment_mode_before"]
            if mode_before["present"]:
                app_config["deploymentMode"] = mode_before["value"]
            else:
                app_config.pop("deploymentMode", None)
            if state.get("app_config_existed") is False and not app_config:
                app_config_bytes = None
            else:
                app_config_bytes = (json.dumps(app_config, indent=2) + "\n").encode()
            changes[app_config_path] = app_config_bytes
            originals[app_config_path] = app_config_raw
        desktop_replace_files(changes, originals)
    return {"connection": name, "reverted": True,
            "restored_profile": bool(state["profile_before"]["present"]),
            "profile_removed": not state["profile_before"]["present"],
            "restored_meta_entry": bool(state["entry_before"]["present"]),
            "restored_deployment_mode": restored_deployment_mode,
            "credential_removed": False, "restart_claude_desktop": True}


def configure(connections, name):
    name = profile_name(name)
    home = claude_home()
    with local_lock(connections.home, "claude:" + str(home)):
        raw, state_raw, doc, state = read_documents()
        env = current_env(doc)
        connection = connections.load(name)
        model, use_anthropic, _agent_name = verify_messages(connection)
        # Claude Code's assumed window for unrecognized gateway IDs varies by
        # version; pin 1M so automatic compaction stays a high backstop above
        # the server's own compaction threshold. Manual /compact remains available.
        applied = {"ANTHROPIC_BASE_URL": anthropic_base_url(connection, use_anthropic),
                   "ANTHROPIC_MODEL": model,
                   "ANTHROPIC_SMALL_FAST_MODEL": model,
                   AUTO_COMPACT_WINDOW_KEY: AUTO_COMPACT_WINDOW}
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
