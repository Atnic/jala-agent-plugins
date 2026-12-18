"""Select a saved Felix connection as Codex's Responses provider, without exposing keys."""

from __future__ import annotations

from collections.abc import MutableMapping
import html
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from client import Client
from runtime import FelixError, local_lock, normalize_url, profile_name

PREFIX = "felix-agent-"
SETTINGS = ("model", "model_provider", "model_catalog_json", "forced_login_method", "web_search", "features.multi_agent")
STATE_FILE = "felix-agent-codex.json"


# Codex uses this as its client-side context budget/backstop above the
# server compaction threshold; it is not a claim about the backend
# model capacity (the public felix label hides the backend model).
CONTEXT_WINDOW = 1000000
EFFECTIVE_CONTEXT_WINDOW_PERCENT = 90


def toml_module():
    try:
        import tomlkit
        return tomlkit
    except ImportError:
        raise FelixError("Codex setup needs the TOML runtime. Run setup-codex again to install it.") from None


def codex_home():
    path = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().absolute()
    if path.is_symlink():
        raise FelixError("Codex home must not be a symbolic link for this operation.")
    return path


def read_local(path):
    if path.is_symlink():
        raise FelixError("Codex setup cannot read or replace symbolic links.")
    try:
        return path.read_bytes() if path.exists() else None
    except OSError:
        raise FelixError("Could not read local Codex setup files. No configuration was changed.") from None


def parse_config(raw):
    toml = toml_module()
    try:
        doc = toml.parse(raw.decode("utf-8")) if raw else toml.document()
        for key in ("model_providers", "features"):
            if key in doc and not isinstance(doc[key], MutableMapping):
                raise ValueError()
        return doc
    except Exception:
        raise FelixError("Codex config.toml is invalid or has incompatible tables. It was left unchanged.") from None


def state_document(raw):
    if raw is None:
        return {"version": 1, "providers": {}, "before": {}, "applied": {}}
    try:
        value = json.loads(raw)
        if (value["version"] != 1 or not isinstance(value["providers"], dict)
                or not isinstance(value["before"], dict) or not isinstance(value["applied"], dict)):
            raise ValueError()
        for provider, name in value["providers"].items():
            if provider != PREFIX + profile_name(name):
                raise ValueError()
        for collection in (value["before"], value["applied"]):
            if any(key not in SETTINGS for key in collection):
                raise ValueError()
            for item in collection.values():
                if (not isinstance(item, dict) or type(item.get("present")) is not bool
                        or (item["present"] and not isinstance(item.get("value"), (str, bool)))):
                    raise ValueError()
        return value
    except (ValueError, TypeError, KeyError):
        raise FelixError("Felix Codex setup state is invalid. Configuration was left unchanged.") from None


def setting(doc, key):
    parent = doc
    parts = key.split(".")
    for part in parts[:-1]:
        parent = parent.get(part, {})
    if parts[-1] not in parent:
        return {"present": False}
    value = parent[parts[-1]]
    value = value.unwrap() if hasattr(value, "unwrap") else value
    if not isinstance(value, (str, bool)):
        raise FelixError("An existing Codex setting has an incompatible type. No configuration was changed.")
    return {"present": True, "value": value}


def assign(doc, key, value):
    parent = doc
    parts = key.split(".")
    for part in parts[:-1]:
        if part not in parent:
            if not value["present"]:
                return
            parent[part] = toml_module().table()
        parent = parent[part]
    if value["present"]:
        parent[parts[-1]] = value["value"]
    else:
        parent.pop(parts[-1], None)


def private_write(path, raw):
    if path.parent.is_symlink() or path.is_symlink():
        raise FelixError("Codex setup cannot replace symbolic links.")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".felix-codex-")
    try:
        if os.name == "nt":
            identity = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True, check=True).stdout
            sid = re.search(rb"S-1-[0-9-]+", identity)
            if not sid:
                raise FelixError("Could not identify this Windows user for private configuration permissions.")
            subprocess.run(["icacls", temporary, "/inheritance:r", "/grant:r", "*" + sid.group().decode() + ":F"], capture_output=True, check=True)
        else:
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as stream:
            fd = None
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if fd is not None:
            os.close(fd)
        if os.path.exists(temporary):
            os.unlink(temporary)


def replace_files(changes, originals=None):
    """Prepare all contents in memory; restore preceding writes on ordinary failures."""
    originals = originals if originals is not None else {path: read_local(path) for path in changes}
    written = []
    try:
        for path, raw in changes.items():
            if read_local(path) != originals[path]:
                raise FelixError("Codex setup files changed during this operation. Retry after the other editor finishes.")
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
        raise FelixError("Codex setup could not finish. Check local file permissions and retry.",
                         rollback_completed=not rollback_failed, configuration_changed=rollback_failed) from None


def model_label(value):
    if value is None:
        return None
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 80 or not value.isprintable():
        raise FelixError("Model name must be 1–80 printable characters.")
    return value.strip()


def catalog(name, model_name=None):
    # Felix accepts standard function tools; freeform patches and hosted search are unsupported.
    return {"models": [{
        "slug": "felix", "display_name": model_name or "Felix",
        "description": "Owner-configured Felix through the selected API Contact.",
        "default_reasoning_level": "medium", "supported_reasoning_levels": [
            {"effort": effort, "description": effort.capitalize() + " reasoning effort"}
            for effort in ("low", "medium", "high", "xhigh", "max")],
        "shell_type": "unified_exec", "visibility": "list", "supported_in_api": True,
        "priority": 0, "availability_nux": None, "upgrade": None,
        "base_instructions": "You are Codex, a coding assistant connected through Felix. Work with the user to complete their request. Use the declared function tools when needed and verify results before reporting completion.",
        "include_skills_usage_instructions": True, "include_plugin_usage_instructions": True,
        "include_apps_usage_instructions": True, "default_reasoning_summary": "none",
        "support_verbosity": False, "default_verbosity": None, "apply_patch_tool_type": None,
        "truncation_policy": {"mode": "tokens", "limit": 10000},
        "context_window": CONTEXT_WINDOW, "effective_context_window_percent": EFFECTIVE_CONTEXT_WINDOW_PERCENT,
        "experimental_supported_tools": [], "input_modalities": ["text", "image"],
        "supports_search_tool": True, "use_responses_lite": False,
        "node_repl_disabled": True, "tool_mode": "direct",
    }]}


def profile_overrides(doc):
    result = []
    profiles = doc.get("profiles", {})
    if isinstance(profiles, MutableMapping):
        for name, profile in profiles.items():
            if not isinstance(profile, MutableMapping):
                continue
            conflicting = any(key in profile and profile[key] != doc.get(key) for key in SETTINGS if "." not in key)
            features = profile.get("features", {})
            if isinstance(features, MutableMapping) and features.get("multi_agent") is True:
                conflicting = True
            if conflicting:
                result.append(str(name))
    return result


def configure(connections, name, auth_mode="chatgpt", transport="websocket", model_name=None):
    name = profile_name(name)
    model_name = model_label(model_name)
    if auth_mode not in {"chatgpt", "api"}:
        raise FelixError("Choose chatgpt or api authentication mode.")
    if transport not in {"websocket", "http"}:
        raise FelixError("Choose websocket or http transport.")
    root = codex_home()
    config_path, state_path = root / "config.toml", root / STATE_FILE
    provider_id = PREFIX + name
    catalog_path = root / ("models_felix_agent_" + name + ".json")
    with local_lock(connections.home, "codex:" + str(root)):
        original = read_local(config_path)
        state_raw = read_local(state_path)
        doc = parse_config(original)
        state = state_document(state_raw)
        catalog_raw = read_local(catalog_path)  # Reject unsafe destinations before credential access.
        providers = doc.get("model_providers", {})
        if model_name is None and provider_id in state["providers"] and catalog_raw:
            try:
                existing_catalog = json.loads(catalog_raw)
                existing_name = model_label(existing_catalog["models"][0]["display_name"])
                if existing_name != "Felix: " + name:
                    model_name = existing_name
            except (ValueError, KeyError, IndexError, TypeError):
                raise FelixError("Existing Felix model catalog is invalid. Configuration was left unchanged.") from None
        if provider_id in providers and provider_id not in state["providers"]:
            raise FelixError("This Felix provider name already exists without setup ownership. Choose another connection name.")
        if provider_id in providers and not isinstance(providers[provider_id], MutableMapping):
            raise FelixError("The selected Codex provider has an incompatible table.")
        # Only the selected connection's credential and URL go to its own server.
        connection = connections.load(name)
        Client(connection).request("agents.get", params={"agent_id": "agent_felix"})
        if doc.get("model_provider") not in state["providers"]:
            state["before"] = {key: setting(doc, key) for key in SETTINGS}
        else:
            for key in SETTINGS:
                current = setting(doc, key)
                if current != state["applied"].get(key):
                    state["before"][key] = current
        applied = {"model": "felix", "model_provider": provider_id,
                   "model_catalog_json": str(catalog_path), "forced_login_method": auth_mode,
                   "web_search": "disabled", "features.multi_agent": False}
        for key, value in applied.items():
            assign(doc, key, {"present": True, "value": value})
        if "model_providers" not in doc:
            doc["model_providers"] = toml_module().table()
        provider = doc["model_providers"].get(provider_id, toml_module().table())
        for key, value in {"name": "Felix", "base_url": normalize_url(connection["base_url"]),
                           "wire_api": "responses", "supports_websockets": transport == "websocket",
                           "requires_openai_auth": auth_mode == "chatgpt",
                           "experimental_bearer_token": connection["api_key"], "request_max_retries": 0}.items():
            provider[key] = value
        doc["model_providers"][provider_id] = provider
        state["providers"][provider_id] = name
        state["applied"] = {key: setting(doc, key) for key in SETTINGS}
        merged = toml_module().dumps(doc).encode()
        parse_config(merged)
        if connections.load(name) != connection:
            raise FelixError("The saved Felix connection changed during verification. Run setup again.")
        if read_local(config_path) != original or read_local(state_path) != state_raw:
            raise FelixError("Codex configuration changed during verification. Retry without another editor.")
        replace_files({catalog_path: (json.dumps(catalog(name, model_name), indent=2) + "\n").encode(),
                       state_path: (json.dumps(state, indent=2) + "\n").encode(), config_path: merged},
                      {catalog_path: catalog_raw, state_path: state_raw, config_path: original})
    return {"connection": name, "provider": provider_id, "model": "felix", "auth_mode": auth_mode, "transport": transport, "model_name": model_name or "Felix",
            "config_path": str(config_path), "catalog_path": str(catalog_path), "active": True,
            "credential_source": "native", "credential_copied_to_private_config": True,
            "profiles_with_overrides": profile_overrides(doc),
            "restart_codex": True, "note": "Start a new Codex chat after switching instances. Live Responses/model execution was not tested by setup."}


def status(name=None):
    root = codex_home()
    doc = parse_config(read_local(root / "config.toml"))
    state = state_document(read_local(root / STATE_FILE))
    active = doc.get("model_provider")
    selected = PREFIX + profile_name(name) if name else (active if isinstance(active, str) else "")
    provider = doc.get("model_providers", {}).get(selected, {})
    if not isinstance(provider, MutableMapping):
        raise FelixError("Codex provider has an incompatible table.")
    base_url = None
    if selected in state["providers"] and provider:
        try:
            base_url = normalize_url(provider.get("base_url"))
        except FelixError:
            pass
    return {"connection": state["providers"].get(selected), "provider": selected or None,
            "configured": selected in state["providers"] and bool(provider),
            "active": selected in state["providers"] and active == selected,
            "base_url": base_url, "transport": "websocket" if provider.get("supports_websockets") else "http",
            "credential_in_config": bool(provider.get("experimental_bearer_token")) if selected in state["providers"] else False,
            "config_path": str(root / "config.toml")}


def revert(connections, name):
    name = profile_name(name)
    root = codex_home()
    config_path, state_path = root / "config.toml", root / STATE_FILE
    provider_id = PREFIX + name
    with local_lock(connections.home, "codex:" + str(root)):
        original, state_raw = read_local(config_path), read_local(state_path)
        doc = parse_config(original)
        state = state_document(state_raw)
        providers = doc.get("model_providers", {})
        if provider_id not in state["providers"]:
            if provider_id in providers:
                raise FelixError("Provider was not created by this helper. Configuration was left unchanged.")
            return {"connection": name, "reverted": False, "credential_removed": False}
        restored, retained = [], []
        if doc.get("model_provider") == provider_id:
            for key, previous in state["before"].items():
                if setting(doc, key) == state["applied"].get(key):
                    assign(doc, key, previous)
                    restored.append(key)
                else:
                    retained.append(key)
            state["before"], state["applied"] = {}, {}
        providers.pop(provider_id, None)
        del state["providers"][provider_id]
        remaining = []
        def walk(value, path=""):
            if isinstance(value, MutableMapping):
                for key, item in value.items():
                    field = path + "." + str(key) if path else str(key)
                    if key == "model_provider" and item == provider_id:
                        remaining.append(field)
                    walk(item, field)
        walk(doc)
        replace_files({state_path: (json.dumps(state, indent=2) + "\n").encode(),
                       config_path: toml_module().dumps(doc).encode()},
                      {state_path: state_raw, config_path: original})
    return {"connection": name, "reverted": True, "restored_settings": restored,
            "retained_custom_settings": retained, "remaining_references": remaining,
            "credential_removed": False, "restart_codex": True}


def setup_server(connections, selected=None, auth_mode="chatgpt", transport="websocket", model_name=None):
    from local_setup import setup_server as form_server
    choices = [item for item in connections.list() if not item.get("invalid")]
    if not choices:
        raise FelixError("No saved Felix connections. Run --connection NAME connections setup first.")
    if selected is not None and selected not in {item["name"] for item in choices}:
        raise FelixError("The selected connection is not configured. Run connections setup first.")
    options = '<option value="" disabled' + ('' if selected else ' selected') + '>Choose a connection</option>' + "".join(
        '<option value="' + html.escape(item["name"], quote=True) + '"' +
        (' selected' if item["name"] == selected else '') + '>' + html.escape(item["name"] + " - " + item["base_url"]) + '</option>'
        for item in choices)
    def process(payload):
        if not isinstance(payload, dict) or set(payload) not in ({"connection", "auth_mode"}, {"connection", "auth_mode", "model_name"}):
            raise FelixError("Choose a saved connection and Codex authentication mode.")
        return configure(connections, payload["connection"], payload["auth_mode"], transport, payload.get("model_name", model_name))
    return form_server("Codex", connections=connections, process=process,
                       form_path=Path(__file__).parents[1] / "assets/codex-setup.html",
                       replacements={"__OPTIONS__": options, "__MODEL_NAME__": html.escape(model_label(model_name) or "", quote=True), "__CHATGPT__": "checked" if auth_mode == "chatgpt" else "",
                                     "__API__": "checked" if auth_mode == "api" else ""})


def setup_web(connections, selected=None, auth_mode="chatgpt", transport="websocket", model_name=None):
    from local_setup import run_form
    return run_form(setup_server(connections, selected, auth_mode, transport, model_name), label="Felix Codex setup")
