#!/usr/bin/env python3
"""Local credential setup and authenticated requests to the JALA gateway."""
import argparse
import getpass
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
import secrets
import subprocess
import tempfile
import re
from pathlib import Path
import sys
import time
try:
    import tomllib
except ModuleNotFoundError:
    try:
        import tomli as tomllib
    except ModuleNotFoundError:
        tomllib = None
try:
    import tomlkit
    from tomlkit.items import InlineTable, Table
    TOML_TABLE_TYPES = (InlineTable, Table)
except ModuleNotFoundError:
    tomlkit = None
    TOML_TABLE_TYPES = ()
import urllib.error
import urllib.parse
import urllib.request
import uuid
import venv
import webbrowser

GATEWAY = "https://9router.jala.tech"
KEYRING_SERVICE = "tech.jala.9router"
KEYRING_ACCOUNT = "api-key"
CODEX_PROVIDER = "9router-jala"
CODEX_SETUP_VALUES = {
    "model": CODEX_PROVIDER,
    "model_provider": CODEX_PROVIDER,
}
OPENCODE_PROVIDER = "9router-jala"
OPENCODE_MODEL = OPENCODE_PROVIDER + "/" + OPENCODE_PROVIDER
CLAUDE_MODEL = "9router-jala"
CLAUDE_DEFAULT_MODEL_ENV = (
    "ANTHROPIC_DEFAULT_OPUS_MODEL",
    "ANTHROPIC_DEFAULT_SONNET_MODEL",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL",
    "ANTHROPIC_DEFAULT_FABLE_MODEL",
)
PROVIDER_HOSTS = ("codex", "opencode", "claude")
HOST_DISPLAY = {"codex": "Codex", "opencode": "OpenCode", "claude": "Claude Code"}


class ProviderSetupError(ValueError):
    """A sanitized lifecycle failure describing completed persistence stages."""


class CodexSetupError(ProviderSetupError):
    """Codex-specific setup failure, kept for existing callers and tests."""


def _setup_host(configure):
    """Normalize a configure flag to a host name or None.

    ``True`` keeps the historical meaning (Codex); a host name selects
    that host's provider setup; ``False``/``None`` means credential-only.
    """
    if configure is True:
        return "codex"
    if not configure:
        return None
    if configure in PROVIDER_HOSTS:
        return configure
    raise ValueError("Unknown setup host: " + str(configure))


def detect_host(environ=None):
    """Detect the harness this helper was launched from, by environment.

    Claude Code sets ``CLAUDECODE=1`` (and ``CLAUDE_CODE_*``) for its
    subprocesses, OpenCode sets ``OPENCODE_SESSION_ID``, and Codex sets
    ``CODEX_THREAD_ID``. Returns ``None`` when no marker is present; the
    calling agent's own known harness takes precedence over this
    fallback (see the ``setup-detected`` command).
    """
    env = os.environ if environ is None else environ
    if env.get("CLAUDECODE") or env.get("CLAUDE_CODE_ENTRYPOINT") or env.get("CLAUDE_CODE_SESSION_ID"):
        return "claude"
    if env.get("OPENCODE_SESSION_ID") or env.get("OPENCODE"):
        return "opencode"
    if env.get("CODEX_THREAD_ID") or env.get("CODEX_SESSION_ID") or env.get("CODEX_CI"):
        return "codex"
    return None


def runtime_python():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "9router-jala"
        return base / "runtime" / "Scripts" / "python.exe"
    return Path.home() / ".config" / "9router-jala" / "runtime" / "bin" / "python"


def install_runtime():
    python = runtime_python()
    directory = python.parents[1]
    venv.EnvBuilder(with_pip=True).create(directory)
    subprocess.run([str(python), "-m", "pip", "install", "-r", str(Path(__file__).parents[1] / "requirements.txt")], check=True)
    print("Credential helper dependencies installed in a private Python environment.")


def credential_store():
    """Choose native encrypted storage explicitly; never select fallback plugins."""
    try:
        if sys.platform == "darwin":
            from keyring.backends.macOS import Keyring
            return Keyring()
        if sys.platform == "win32":
            from keyring.backends.Windows import WinVaultKeyring
            store = WinVaultKeyring()
            store.persist = "local machine"
            _ = store.priority  # Ensure the native Windows bindings are available.
            return store
        if sys.platform.startswith("linux"):
            from keyring.backends.SecretService import Keyring
            store = Keyring()
            _ = store.priority  # Check SecretStorage and the session D-Bus service.
            return store
    except ImportError:
        raise ValueError("Run gateway.py install-runtime before setup.") from None
    except Exception:
        raise ValueError("Native credential storage is unavailable in this Python environment.") from None
    raise ValueError("Native saved-key storage supports macOS Keychain, Windows Credential Manager, and Linux Secret Service.")


def store_operation(store, operation, *args):
    try:
        return getattr(store, operation)(KEYRING_SERVICE, KEYRING_ACCOUNT, *args)
    except Exception:
        # Native backend exceptions can include sensitive data. Never display them.
        raise ValueError("Credential store operation failed. Unlock or allow access to your OS credential store and try again.") from None


def credential_path():
    return Path.home() / ".config" / "9router-jala" / "api-key"


def codex_home():
    configured = os.environ.get("CODEX_HOME")
    root = Path(configured).expanduser() if configured else Path.home() / ".codex"
    if root.is_symlink():
        raise ValueError("The Codex home directory cannot be a symlink for this operation.")
    return root.resolve()


def restrict_windows_file(path):
    identity = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True, check=True).stdout
    sid = re.search(rb"S-1-[0-9-]+", identity)
    if not sid:
        raise ValueError("Could not identify the Windows user for private file permissions.")
    subprocess.run(["icacls", str(path), "/inheritance:r", "/grant:r", "*" + sid.group().decode("ascii") + ":F"], capture_output=True, check=True)


def atomic_private_write(path, contents):
    path = Path(path)
    if path.parent.is_symlink():
        raise ValueError("Private file directory cannot be a symlink.")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError("Refusing to replace a symlink.")
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + ".")
    try:
        if os.name == "posix":
            os.fchmod(fd, 0o600)
        elif os.name == "nt":
            restrict_windows_file(temporary)
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            fd = None
            handle.write(contents)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except subprocess.CalledProcessError:
        raise ValueError("Could not set private Windows file permissions; no file was replaced.") from None
    finally:
        if fd is not None:
            os.close(fd)
        if os.path.exists(temporary):
            os.unlink(temporary)


def parse_codex_config(existing):
    if tomlkit is None:
        raise ValueError("Run gateway.py install-runtime to install the Codex TOML parser.")
    try:
        document = tomlkit.parse(existing) if existing.strip() else tomlkit.document()
    except Exception:
        raise ValueError("Codex config.toml is not valid TOML; it was left unchanged.") from None
    providers = document.get("model_providers")
    if providers is not None and not isinstance(providers, TOML_TABLE_TYPES):
        raise ValueError("Codex config.toml has an incompatible model_providers entry; it was left unchanged.")
    provider = providers.get(CODEX_PROVIDER) if providers is not None else None
    if provider is not None and not isinstance(provider, TOML_TABLE_TYPES):
        raise ValueError("Codex config.toml has an incompatible 9Router provider entry; it was left unchanged.")
    return document


def merge_codex_config(existing, catalog_path, key):
    document = parse_codex_config(existing)
    providers = document.get("model_providers")
    provider = providers.get(CODEX_PROVIDER) if providers is not None else None

    top_values = {**CODEX_SETUP_VALUES, "model_catalog_json": str(catalog_path)}
    provider_values = {
        "name": "9Router JALA",
        "base_url": GATEWAY + "/v1",
        "wire_api": "responses",
        "experimental_bearer_token": key,
        "requires_openai_auth": True,
    }
    if provider is not None and "requires_openai_auth" in provider:
        provider_values.pop("requires_openai_auth")
    try:
        for name, value in top_values.items():
            document[name] = value
        if providers is None:
            providers = tomlkit.table()
            document["model_providers"] = providers
        if provider is None:
            provider = tomlkit.table()
            providers[CODEX_PROVIDER] = provider
        for name, value in provider_values.items():
            provider[name] = value
        merged = tomlkit.dumps(document)
        tomlkit.parse(merged)
    except Exception:
        raise ValueError("Could not safely merge the 9Router settings into config.toml; it was left unchanged.") from None
    return merged


def load_bundled_codex_catalog():
    asset_path = Path(__file__).parents[1] / "skills" / "9router-setup" / "assets" / "models_9router_jala.json"
    try:
        catalog = json.loads(asset_path.read_text(encoding="utf-8"))
        if not any(item.get("slug") == CODEX_PROVIDER for item in catalog.get("models", []) if isinstance(item, dict)):
            raise ValueError
        # Every entry opts into client-side tool_search, including models
        # added to the catalog later that omit the field.
        for item in catalog.get("models", []):
            if isinstance(item, dict):
                item["supports_search_tool"] = True
    except (OSError, ValueError, TypeError):
        raise ValueError("The bundled Codex model catalog is missing or invalid.") from None
    return catalog


def prepare_codex_config(key):
    root = codex_home()
    catalog_path = root / "models_9router_jala.json"
    catalog = load_bundled_codex_catalog()
    catalog_text = json.dumps(catalog, ensure_ascii=True, indent=2) + "\n"
    config_path = root / "config.toml"
    if root.is_symlink():
        raise ValueError("The Codex home directory cannot be a symlink for this setup.")
    if config_path.is_symlink():
        raise ValueError("Codex config.toml cannot be a symlink for this setup.")
    try:
        existing = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
    except (OSError, UnicodeError):
        raise ValueError("Could not read Codex config.toml; no settings were changed.") from None
    merged = merge_codex_config(existing, catalog_path, key)
    return config_path, catalog_path, catalog_text, merged


def validate_codex_config():
    prepare_codex_config("configuration-preflight-placeholder")


def configure_codex(key):
    config_path, catalog_path, catalog_text, merged = prepare_codex_config(key)
    if catalog_path.parent.is_symlink():
        raise ValueError("The Codex home directory cannot be a symlink for this setup.")
    try:
        atomic_private_write(catalog_path, catalog_text)
    except (OSError, ValueError, subprocess.CalledProcessError):
        raise CodexSetupError("Model catalog unchanged. Codex configuration unchanged.") from None
    try:
        atomic_private_write(config_path, merged)
    except (OSError, ValueError, subprocess.CalledProcessError):
        raise CodexSetupError("Model catalog updated. Codex configuration unchanged.") from None
    return config_path


def update_codex_catalog():
    """Sync the installed Codex catalog from the bundled plugin catalog.

    Bundled entries win per slug; installed-only entries are preserved.
    Configuration and credentials are never changed.
    """
    root = codex_home()
    catalog_path = root / "models_9router_jala.json"
    if catalog_path.is_symlink():
        raise ValueError("The installed Codex model catalog cannot be a symlink for this update.")
    config_path = root / "config.toml"
    if config_path.is_symlink():
        raise ValueError("Codex config.toml cannot be a symlink for this update.")
    bundled = load_bundled_codex_catalog()
    if config_path.exists():
        if tomllib is None:
            raise ValueError("Could not read Codex config.toml; model catalog unchanged.")
        try:
            document = tomllib.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            raise ValueError("Could not read Codex config.toml; model catalog unchanged.") from None
        configured = document.get("model_catalog_json") if isinstance(document, dict) else None
        if configured is not None and not codex_catalog_matches(configured, catalog_path):
            raise ValueError("model_catalog_json in config.toml points elsewhere; model catalog unchanged. Run setup-codex to repoint Codex at the bundled catalog.")
    existing = None
    if catalog_path.exists():
        try:
            existing = json.loads(catalog_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            raise ValueError("The installed Codex model catalog is invalid; it was left unchanged.") from None
        if (not isinstance(existing, dict) or not isinstance(existing.get("models"), list)
                or not all(isinstance(item, dict) for item in existing["models"])):
            raise ValueError("The installed Codex model catalog is invalid; it was left unchanged.")
    bundled_models = bundled.get("models", [])
    bundled_slugs = {item.get("slug") for item in bundled_models if isinstance(item, dict)}
    existing_models = existing["models"] if existing else []
    existing_by_slug = {item.get("slug"): item for item in existing_models}
    preserved = [item for item in existing_models if item.get("slug") not in bundled_slugs]
    for item in preserved:
        item["supports_search_tool"] = True
    merged = {**bundled, "models": [*bundled_models, *preserved]}
    summary = {
        "catalog_path": str(catalog_path),
        "changed": merged != existing,
        "added_models": [item.get("slug") for item in bundled_models if item.get("slug") not in existing_by_slug],
        "updated_models": [item.get("slug") for item in bundled_models
                           if item.get("slug") in existing_by_slug and existing_by_slug[item.get("slug")] != item],
        "preserved_models": [item.get("slug") for item in preserved],
    }
    if summary["changed"]:
        try:
            atomic_private_write(catalog_path, json.dumps(merged, ensure_ascii=True, indent=2) + "\n")
        except (OSError, ValueError, subprocess.CalledProcessError):
            raise CodexSetupError("Model catalog unchanged.") from None
    return summary


def _preserve_provider_key(key):
    """Save a host-configured key to native storage, refusing conflicts."""
    key = validate_key(key)
    if credential_path().exists() or credential_path().is_symlink():
        if not hmac.compare_digest(read_plaintext_key(), key):
            raise ValueError("A different 9Router key is already saved in the fallback file; no credential was changed.")
    store = credential_store()
    saved = store_operation(store, "get_password")
    if saved:
        if not hmac.compare_digest(validate_key(saved), key):
            raise ValueError("A different 9Router key is already saved; no credential was changed.")
        return
    save_key(key, allow_fallback=False)


def backup_codex_key():
    """Save the configured Codex key to native credential storage before revert."""
    config_path = codex_home() / "config.toml"
    if config_path.is_symlink():
        raise ValueError("Codex config.toml cannot be a symlink for this operation.")
    try:
        document = tomllib.loads(config_path.read_text(encoding="utf-8"))
        key = document["model_providers"][CODEX_PROVIDER]["experimental_bearer_token"]
        key = validate_key(key)
    except (OSError, UnicodeError, KeyError, TypeError, ValueError):
        raise ValueError("Could not find a valid 9Router key in Codex config; no credential was changed.") from None
    _preserve_provider_key(key)


def codex_catalog_matches(value, catalog_path):
    if not isinstance(value, str):
        return False
    try:
        return Path(value).expanduser().resolve() == catalog_path
    except (OSError, ValueError, RuntimeError):
        return False


def remaining_codex_references(document, catalog_path):
    references = []

    def walk(value, prefix=""):
        if isinstance(value, dict):
            for name, item in value.items():
                path = f"{prefix}.{name}" if prefix else name
                if ((name in ("model", "model_provider") and item == CODEX_PROVIDER)
                        or (name == "model_catalog_json" and codex_catalog_matches(item, catalog_path))):
                    references.append(path)
                walk(item, path)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f"{prefix}[{index}]")

    walk(document)
    return references


def revert_codex():
    """Remove setup-owned configuration while retaining the plugin credential."""
    config_path = codex_home() / "config.toml"
    if config_path.is_symlink():
        raise ValueError("Codex config.toml cannot be a symlink for this operation.")
    if not config_path.exists():
        return False, []
    if tomlkit is None:
        raise ValueError("Run gateway.py install-runtime to install the Codex TOML parser.")
    try:
        existing = config_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise ValueError("Could not read Codex config.toml; it was left unchanged.") from None
    document = parse_codex_config(existing)
    providers = document.get("model_providers", {})
    active = document.get("model_provider") == CODEX_PROVIDER
    catalog_path = codex_home() / "models_9router_jala.json"
    catalog = document.get("model_catalog_json")
    owned_catalog = codex_catalog_matches(catalog, catalog_path)
    if CODEX_PROVIDER not in providers and not active and not owned_catalog:
        return False, remaining_codex_references(document, catalog_path)
    backup_codex_key()
    if active:
        for name, value in CODEX_SETUP_VALUES.items():
            if document.get(name) == value:
                del document[name]
    if owned_catalog:
        del document["model_catalog_json"]
    del document["model_providers"][CODEX_PROVIDER]
    reverted = tomlkit.dumps(document)
    tomlkit.parse(reverted)
    try:
        atomic_private_write(config_path, reverted)
    except (OSError, ValueError, subprocess.CalledProcessError):
        raise CodexSetupError("Plugin credential preserved. Codex configuration unchanged; revert was not completed. Fix local permissions and retry revert-codex.") from None
    return True, remaining_codex_references(document, catalog_path)


def _strip_jsonc(text):
    """Remove comments and trailing commas outside strings (JSONC subset)."""
    output = []
    index = 0
    while index < len(text):
        char = text[index]
        if char == '"':
            end = index + 1
            while end < len(text):
                if text[end] == "\\":
                    end += 2
                    continue
                if text[end] == '"':
                    break
                end += 1
            output.append(text[index:end + 1])
            index = end + 1
        elif text[index:index + 2] == "//":
            newline = text.find("\n", index)
            index = len(text) if newline < 0 else newline
        elif text[index:index + 2] == "/*":
            close = text.find("*/", index + 2)
            if close < 0:
                raise ValueError("Unterminated block comment in JSON configuration.")
            index = close + 2
        elif char == ",":
            ahead = index + 1
            while ahead < len(text) and text[ahead] in " \t\r\n":
                ahead += 1
            if ahead < len(text) and text[ahead] in "}]":
                index += 1  # Trailing comma: drop it.
            else:
                output.append(char)
                index += 1
        else:
            output.append(char)
            index += 1
    return "".join(output)


def parse_json_config(existing, label):
    """Parse an opencode.json(c)/settings.json document tolerantly.

    Comments and trailing commas are accepted on input; the merged
    result is written back as plain JSON, so comments are not preserved
    although every setting is.
    """
    if not existing.strip():
        return {}
    try:
        document = json.loads(_strip_jsonc(existing))
    except ValueError:
        raise ValueError(f"{label} is not valid JSON; it was left unchanged.") from None
    if not isinstance(document, dict):
        raise ValueError(f"The {label} must contain a JSON object; it was left unchanged.")
    return document


def _read_host_config(path, label):
    if path.is_symlink():
        raise ValueError(f"{label} cannot be a symlink for this operation.")
    try:
        return path.read_text(encoding="utf-8") if path.exists() else ""
    except (OSError, UnicodeError):
        raise ValueError(f"Could not read {label}; no settings were changed.") from None


def _write_host_config(path, text, label):
    try:
        atomic_private_write(path, text)
    except (OSError, ValueError, subprocess.CalledProcessError):
        raise ProviderSetupError(f"Plugin credential preserved. {label} unchanged; the change was not completed. Fix local permissions and retry.") from None


def _remaining_references(document, matches):
    references = []

    def walk(value, prefix=""):
        if matches(value):
            references.append(prefix)
        if isinstance(value, dict):
            for name, item in value.items():
                walk(item, f"{prefix}.{name}" if prefix else name)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f"{prefix}[{index}]")

    walk(document)
    return references


# --- OpenCode provider setup -------------------------------------------------

def opencode_config_directory():
    configured = os.environ.get("OPENCODE_CONFIG_DIR")
    if configured:
        root = Path(configured).expanduser()
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        root = (Path(xdg).expanduser() / "opencode") if xdg else Path.home() / ".config" / "opencode"
    if root.is_symlink():
        raise ValueError("The OpenCode config directory cannot be a symlink for this operation.")
    return root.resolve()


def opencode_config_path():
    directory = opencode_config_directory()
    for name in ("opencode.jsonc", "opencode.json"):
        candidate = directory / name
        if candidate.exists():
            return candidate
    return directory / "opencode.jsonc"


def fetch_gateway_models(key):
    """Fetch the live chat catalog (used to validate requested --model adds)."""
    try:
        data, content_type = send("/v1/models", key)
        result = json.loads(data)
    except (ValueError, OSError):
        raise ProviderSetupError("Could not fetch the JALA model catalog; configuration unchanged.") from None
    if content_type != "application/json" or not isinstance(result, dict) or not isinstance(result.get("data"), list):
        raise ProviderSetupError("Gateway did not return a model list; configuration unchanged.")
    return [entry for entry in result["data"]
            if isinstance(entry, dict) and isinstance(entry.get("id"), str) and entry["id"]]


def _validated_extra_models(add_models, catalog_entries):
    """Return catalog entries for requested model IDs, or raise sanitized."""
    if not add_models:
        return []
    by_id = {entry["id"]: entry for entry in catalog_entries}
    unknown = [model_id for model_id in dict.fromkeys(add_models) if model_id not in by_id]
    if unknown:
        raise ProviderSetupError(
            "Model(s) not found in the JALA gateway catalog: " + ", ".join(unknown) + "; configuration unchanged.")
    return [by_id[model_id] for model_id in dict.fromkeys(add_models)]


def _opencode_model_entry(entry):
    """Map one catalog entry to an OpenCode model entry (extras only).

    Only documented V2 fields are emitted, from catalog values the
    gateway actually reported; unknown values are omitted so OpenCode's
    documented fallbacks apply instead of invented ones.
    """
    model_id = entry["id"]
    mapped = {"name": model_id, "modelID": model_id}
    capabilities = entry.get("capabilities") if isinstance(entry.get("capabilities"), dict) else {}
    oc_capabilities = {}
    if isinstance(capabilities.get("tools"), bool):
        oc_capabilities["tools"] = capabilities["tools"]
    inputs = ["text"]
    if capabilities.get("vision") is True:
        inputs.append("image")
    oc_capabilities["input"] = inputs
    oc_capabilities["output"] = ["text"]
    if capabilities.get("reasoning") is True:
        oc_capabilities["reasoning"] = {"supported": True}
    mapped["capabilities"] = oc_capabilities
    context = entry.get("context_length") or capabilities.get("contextWindow")
    output = entry.get("max_completion_tokens") or capabilities.get("maxOutput")
    limit = {}
    if isinstance(context, int) and not isinstance(context, bool) and context > 0:
        limit["context"] = context
    if isinstance(output, int) and not isinstance(output, bool) and output > 0:
        limit["output"] = output
    if limit:
        mapped["limit"] = limit
    return model_id, mapped


def merge_opencode_config(existing, key, extra_entries=None):
    document = parse_json_config(existing, "OpenCode config")
    providers = document.get("providers")
    if providers is not None and not isinstance(providers, dict):
        raise ValueError("OpenCode config has an incompatible providers entry; it was left unchanged.")
    provider = providers.get(OPENCODE_PROVIDER) if providers is not None else None
    if provider is not None and not isinstance(provider, dict):
        raise ValueError("OpenCode config has an incompatible 9Router provider entry; it was left unchanged.")
    settings = provider.get("settings") if provider is not None else None
    if settings is not None and not isinstance(settings, dict):
        raise ValueError("OpenCode config has incompatible 9Router provider settings; it was left unchanged.")
    models = provider.get("models") if provider is not None else None
    if models is not None and not isinstance(models, dict):
        raise ValueError("OpenCode config has incompatible 9Router models; it was left unchanged.")
    try:
        document["model"] = OPENCODE_MODEL
        if providers is None:
            providers = {}
            document["providers"] = providers
        if provider is None:
            provider = {}
            providers[OPENCODE_PROVIDER] = provider
        provider["name"] = "9Router JALA"
        provider["package"] = "@opencode/ai/providers/openai-compatible"
        if settings is None:
            settings = {}
            provider["settings"] = settings
        settings["baseURL"] = GATEWAY + "/v1"
        settings["apiKey"] = key
        if models is None:
            models = {}
            provider["models"] = models
        # Only the default combo model is added by default (matching the
        # single-model Codex catalog), plus any explicitly requested
        # --model aliases. Models already under the provider, e.g.
        # hand-added by the user, are preserved untouched.
        existing_entry = models.get(OPENCODE_PROVIDER)
        if existing_entry is not None and not isinstance(existing_entry, dict):
            raise ValueError("incompatible model entry")
        models[OPENCODE_PROVIDER] = {**(existing_entry or {}),
                                      "name": "9Router JALA", "modelID": OPENCODE_PROVIDER}
        for entry in extra_entries or []:
            model_id, mapped = _opencode_model_entry(entry)
            if model_id == OPENCODE_PROVIDER:
                continue
            existing_entry = models.get(model_id)
            if existing_entry is not None and not isinstance(existing_entry, dict):
                raise ValueError("incompatible model entry")
            models[model_id] = {**(existing_entry or {}), **mapped}
        merged = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
        json.loads(merged)
    except ValueError:
        raise ValueError("Could not safely merge the 9Router settings into the OpenCode config; it was left unchanged.") from None
    return merged


def prepare_opencode_config(key, extra_entries=None):
    path = opencode_config_path()
    existing = _read_host_config(path, "OpenCode config")
    return path, merge_opencode_config(existing, key, extra_entries)


def validate_opencode_config():
    prepare_opencode_config("configuration-preflight-placeholder")


def configure_opencode(key, add_models=()):
    # Validate requested models against the live catalog before writing.
    extras = _validated_extra_models(add_models, fetch_gateway_models(key)) if add_models else []
    path, merged = prepare_opencode_config(key, extras)
    _write_host_config(path, merged, "OpenCode configuration")
    return path


def _literal_opencode_key(document):
    providers = document.get("providers")
    if not isinstance(providers, dict):
        return None
    provider = providers.get(OPENCODE_PROVIDER)
    if not isinstance(provider, dict) or not isinstance(provider.get("settings"), dict):
        return None
    key = provider["settings"].get("apiKey")
    if not isinstance(key, str) or key.startswith("{env:"):
        return None
    return validate_key(key)


def backup_opencode_key():
    """Save the configured OpenCode key to native credential storage before revert."""
    path = opencode_config_path()
    try:
        key = _literal_opencode_key(parse_json_config(_read_host_config(path, "OpenCode config"), "OpenCode config"))
    except ValueError:
        key = None
    if not key:
        raise ValueError("Could not find a valid 9Router key in OpenCode config; no credential was changed.")
    _preserve_provider_key(key)


def remaining_opencode_references(document):
    return _remaining_references(
        document,
        lambda value: value == OPENCODE_MODEL or value == GATEWAY + "/v1")


def revert_opencode():
    """Remove setup-owned OpenCode configuration while retaining the plugin credential."""
    path = opencode_config_path()
    if path.is_symlink():
        raise ValueError("OpenCode config cannot be a symlink for this operation.")
    if not path.exists():
        return False, []
    document = parse_json_config(_read_host_config(path, "OpenCode config"), "OpenCode config")
    providers = document.get("providers")
    if providers is not None and not isinstance(providers, dict):
        raise ValueError("OpenCode config has an incompatible providers entry; it was left unchanged.")
    owned = (isinstance(providers, dict) and OPENCODE_PROVIDER in providers) or document.get("model") == OPENCODE_MODEL
    if not owned:
        return False, remaining_opencode_references(document)
    if _literal_opencode_key(document):
        backup_opencode_key()
    if isinstance(providers, dict):
        providers.pop(OPENCODE_PROVIDER, None)
        if not providers:
            del document["providers"]
    if document.get("model") == OPENCODE_MODEL:
        del document["model"]
    reverted = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    json.loads(reverted)
    _write_host_config(path, reverted, "OpenCode configuration")
    return True, remaining_opencode_references(document)


# --- Claude Code provider setup ----------------------------------------------

def claude_config_directory():
    configured = os.environ.get("CLAUDE_CONFIG_DIR")
    root = Path(configured).expanduser() if configured else Path.home() / ".claude"
    if root.is_symlink():
        raise ValueError("The Claude config directory cannot be a symlink for this operation.")
    return root.resolve()


def claude_settings_path():
    return claude_config_directory() / "settings.json"


def merge_claude_settings(existing, key, add_model_ids=()):
    document = parse_json_config(existing, "Claude settings")
    env = document.get("env")
    if env is not None and not isinstance(env, dict):
        raise ValueError("Claude settings has an incompatible env entry; it was left unchanged.")
    available = document.get("availableModels")
    if available is not None and (not isinstance(available, list)
                                  or any(not isinstance(item, str) for item in available)):
        raise ValueError("Claude settings has an incompatible availableModels entry; it was left unchanged.")
    picker = document.get("modelPicker")
    if picker is not None and not isinstance(picker, dict):
        raise ValueError("Claude settings has an incompatible modelPicker entry; it was left unchanged.")
    picker_options = picker.get("options") if picker is not None else None
    if picker_options is not None and (not isinstance(picker_options, list)
                                       or any(not isinstance(row, dict) or not isinstance(row.get("model"), str)
                                              for row in picker_options)):
        raise ValueError("Claude settings has incompatible modelPicker options; it was left unchanged.")
    try:
        if env is None:
            env = {}
            document["env"] = env
        env["ANTHROPIC_BASE_URL"] = GATEWAY
        env["ANTHROPIC_AUTH_TOKEN"] = key
        for name in CLAUDE_DEFAULT_MODEL_ENV:
            env[name] = CLAUDE_MODEL
        document["model"] = CLAUDE_MODEL
        # Only the default combo model, plus any explicitly requested
        # --model aliases, are allowlisted/picker-listed (matching the
        # single-model Codex catalog and OpenCode setup); existing
        # entries and picker rows are preserved.
        model_ids = [CLAUDE_MODEL]
        for model_id in add_model_ids or ():
            if model_id not in model_ids:
                model_ids.append(model_id)
        merged_available = list(available or [])
        for model_id in model_ids:
            if model_id not in merged_available:
                merged_available.append(model_id)
        document["availableModels"] = merged_available
        if picker is None:
            picker = {}
            document["modelPicker"] = picker
        options = list(picker.get("options") or [])
        listed = {row["model"] for row in options}
        for model_id in model_ids:
            if model_id not in listed:
                options.append({"model": model_id,
                                "label": "9Router JALA" if model_id == CLAUDE_MODEL else model_id})
        picker["options"] = options
        merged = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
        json.loads(merged)
    except ValueError:
        raise ValueError("Could not safely merge the 9Router settings into Claude settings; it was left unchanged.") from None
    return merged


def prepare_claude_settings(key, add_model_ids=()):
    path = claude_settings_path()
    existing = _read_host_config(path, "Claude settings")
    return path, merge_claude_settings(existing, key, add_model_ids)


def validate_claude_settings():
    prepare_claude_settings("configuration-preflight-placeholder")


def configure_claude(key, add_models=()):
    extras = _validated_extra_models(add_models, fetch_gateway_models(key)) if add_models else []
    path, merged = prepare_claude_settings(key, [entry["id"] for entry in extras])
    _write_host_config(path, merged, "Claude configuration")
    return path


def _literal_claude_key(document):
    env = document.get("env")
    if not isinstance(env, dict):
        return None
    key = env.get("ANTHROPIC_AUTH_TOKEN")
    if not isinstance(key, str):
        return None
    return validate_key(key)


def backup_claude_key():
    """Save the configured Claude key to native credential storage before revert."""
    path = claude_settings_path()
    try:
        key = _literal_claude_key(parse_json_config(_read_host_config(path, "Claude settings"), "Claude settings"))
    except ValueError:
        key = None
    if not key:
        raise ValueError("Could not find a valid 9Router key in Claude settings; no credential was changed.")
    _preserve_provider_key(key)


def _claude_env_owned(env):
    owned = {}
    if env.get("ANTHROPIC_BASE_URL") == GATEWAY:
        owned["ANTHROPIC_BASE_URL"] = GATEWAY
    for name in CLAUDE_DEFAULT_MODEL_ENV:
        if env.get(name) == CLAUDE_MODEL:
            owned[name] = CLAUDE_MODEL
    return owned


def remaining_claude_references(document):
    return _remaining_references(
        document,
        lambda value: value == CLAUDE_MODEL or value == GATEWAY)


def revert_claude():
    """Remove setup-owned Claude settings while retaining the plugin credential."""
    path = claude_settings_path()
    if path.is_symlink():
        raise ValueError("Claude settings cannot be a symlink for this operation.")
    if not path.exists():
        return False, []
    document = parse_json_config(_read_host_config(path, "Claude settings"), "Claude settings")
    env = document.get("env")
    if env is not None and not isinstance(env, dict):
        raise ValueError("Claude settings has an incompatible env entry; it was left unchanged.")
    env = env if isinstance(env, dict) else {}
    owned = _claude_env_owned(env)
    owned_model = document.get("model") == CLAUDE_MODEL
    if not owned and not owned_model:
        return False, remaining_claude_references(document)
    literal_token = _literal_claude_key(document)
    if "ANTHROPIC_BASE_URL" in owned and literal_token:
        backup_claude_key()
    for name in owned:
        del env[name]
    if "ANTHROPIC_BASE_URL" in owned:
        env.pop("ANTHROPIC_AUTH_TOKEN", None)
    if env:
        document["env"] = env
    else:
        document.pop("env", None)
    if owned_model:
        del document["model"]
    # Remove the combo and any requested --model extras setup added to
    # the allowlist/picker, identified by a live catalog fetch (extras
    # have no sidecar record). If the fetch is unavailable, remove only
    # the combo and report the picker keys as remaining references
    # rather than guessing which other entries are ours.
    references = []
    fetch_key = literal_token
    if fetch_key is None:
        try:
            fetch_key = load_key()
        except Exception:
            fetch_key = None
    catalog_ids = None
    if fetch_key:
        try:
            catalog_ids = {CLAUDE_MODEL} | {entry["id"] for entry in fetch_gateway_models(fetch_key)}
        except (ProviderSetupError, ValueError, OSError):
            catalog_ids = None
    remove_ids = catalog_ids if catalog_ids is not None else {CLAUDE_MODEL}
    if isinstance(document.get("availableModels"), list):
        remaining = [item for item in document["availableModels"] if item not in remove_ids]
        if remaining:
            document["availableModels"] = remaining
        else:
            del document["availableModels"]
    picker = document.get("modelPicker")
    if isinstance(picker, dict) and isinstance(picker.get("options"), list):
        remaining = [row for row in picker["options"]
                     if not (isinstance(row, dict) and row.get("model") in remove_ids)]
        if remaining:
            picker["options"] = remaining
        else:
            del document["modelPicker"]
    if catalog_ids is None:
        for key_name in ("availableModels", "modelPicker"):
            if key_name in document:
                references.append(key_name)
    reverted = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    json.loads(reverted)
    _write_host_config(path, reverted, "Claude configuration")
    references += [item for item in remaining_claude_references(document) if item not in references]
    return True, references


HOST_VALIDATORS = {
    "codex": validate_codex_config,
    "opencode": validate_opencode_config,
    "claude": validate_claude_settings,
}
HOST_CONFIGURERS = {
    "codex": configure_codex,
    "opencode": configure_opencode,
    "claude": configure_claude,
}
HOST_REVERTERS = {
    "codex": revert_codex,
    "opencode": revert_opencode,
    "claude": revert_claude,
}
HOST_BACKUPS = {
    "codex": backup_codex_key,
    "opencode": backup_opencode_key,
    "claude": backup_claude_key,
}


def validate_key(key):
    if not isinstance(key, str) or not key or not key.isascii() or any(char.isspace() or ord(char) < 32 for char in key):
        raise ValueError("API key must be nonempty and contain no whitespace.")
    return key


def read_plaintext_key():
    path = credential_path()
    if path.is_symlink() or not path.is_file() or (os.name == "posix" and path.stat().st_mode & 0o077):
        raise ValueError("Plaintext key must be a regular private file (chmod 600 on macOS/Linux).")
    return validate_key(path.read_text().strip())


def save_plaintext_key(key):
    path = credential_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.parent.is_symlink():
        raise ValueError("Credential directory cannot be a symlink.")
    if os.name == "posix":
        path.parent.chmod(0o700)
    atomic_private_write(path, key + "\n")


def load_key():
    key = os.environ.get("NINEROUTER_KEY")
    if key:
        return validate_key(key)
    # A fallback file can contain a newer key than an inaccessible native store.
    if credential_path().exists():
        return read_plaintext_key()
    key = store_operation(credential_store(), "get_password")
    if key:
        return validate_key(key)
    raise ValueError("API key missing. Run gateway.py setup-web.")


def save_key(key, allow_fallback=True):
    key = validate_key(key)
    try:
        store = credential_store()
        store_operation(store, "set_password", key)
        saved = store_operation(store, "get_password")
        if not isinstance(saved, str) or not saved.isascii() or not hmac.compare_digest(saved, key):
            raise ValueError("Could not confirm credential storage. Legacy key was not removed.")
    except ValueError:
        if not allow_fallback:
            raise
        save_plaintext_key(key)
        return
    # Remove an obsolete plaintext copy only after a verified native-store write.
    credential_path().unlink(missing_ok=True)


def migrate_key():
    path = credential_path()
    if not path.exists():
        raise ValueError("No legacy plaintext key to migrate.")
    if path.is_symlink() or not path.is_file() or (os.name == "posix" and path.stat().st_mode & 0o077):
        raise ValueError("Legacy key must be a regular private file (chmod 600 on macOS/Linux).")
    existing = store_operation(credential_store(), "get_password")
    if existing:
        raise ValueError("A key is already saved in the OS store. Use setup-web to replace it and remove the legacy file.")
    save_key(read_plaintext_key(), allow_fallback=False)
    print("Legacy key moved to the OS credential store; plaintext file removed.")


def forget_key():
    try:
        store = credential_store()
        if store_operation(store, "get_password") is not None:
            store_operation(store, "delete_password")
    except ValueError:
        raise ValueError("Could not remove the native credential. Restore access to the OS store and run forget again.") from None
    finally:
        credential_path().unlink(missing_ok=True)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward a user's Bearer key to another URL.
        return None


def safe_error_details(error, key):
    """Expose only bounded diagnostic fields from JSON, never raw responses."""
    try:
        raw = error.read(16385)
        if len(raw) > 16384:
            return ""
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return ""
        details = payload.get("error", payload)
        if not isinstance(details, dict):
            return ""
        secrets_to_hide = {key, urllib.parse.quote(key, safe="")}

        def collect(value):
            if isinstance(value, dict):
                for name, item in value.items():
                    if re.search(r"authorization|api.?key|token|secret|password|cookie|b64|base64", name, re.I):
                        if isinstance(item, str) and item:
                            secrets_to_hide.add(item)
                    collect(item)
            elif isinstance(value, list):
                for item in value:
                    collect(item)

        collect(payload)

        def sanitize(value):
            for secret in sorted(secrets_to_hide, key=len, reverse=True):
                if secret:
                    value = value.replace(secret, "[redacted]")
            value = re.sub(r"(?i)\bBearer\s+[^\s,;\"']+", "Bearer [redacted]", value)
            value = re.sub(r"(?i)\bsk-[A-Za-z0-9_-]+", "[redacted]", value)
            value = re.sub(r"(?i)(\b(?:authorization|api[_-]?key|access[_-]?token|refresh[_-]?token|secret|password|cookie)\b[\"']?\s*[:=]\s*)(?:\"[^\"]*\"|'[^']*'|[^\s,;]+)", r"\1[redacted]", value)
            value = re.sub(r"[A-Za-z0-9_+/=-]{80,}", "[redacted data]", value)
            return " ".join(value.split())[:400]

        fields = []
        for name in ("message", "code", "type", "param"):
            value = details.get(name)
            if isinstance(value, (str, int)) and not isinstance(value, bool):
                fields.append(f"{name}: {sanitize(str(value))}")
        return "; ".join(fields)
    except (ValueError, OSError, RecursionError):
        return ""


def send(path, key, body=None, audio=None):
    parsed = urllib.parse.urlsplit(path)
    if (parsed.scheme or parsed.netloc or parsed.fragment
            or not parsed.path.startswith("/v1/")
            or "\\" in path or any(p in (".", "..") for p in parsed.path.split("/"))):
        raise ValueError("Request path must be a gateway-relative /v1/ endpoint.")
    headers = {"Authorization": "Bearer " + validate_key(key)}
    data = None
    if audio is not None:
        if parsed.path != "/v1/audio/transcriptions" or not body or not body.get("model"):
            raise ValueError("Audio upload requires /v1/audio/transcriptions and a JSON body with model.")
        boundary = uuid.uuid4().hex
        chunks = []
        for field, value in body.items():
            if field not in {"model", "language", "prompt", "response_format", "temperature"}:
                raise ValueError("Unsupported transcription field.")
            chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"\r\n\r\n{value}\r\n'.encode())
        mime = mimetypes.guess_type(audio.name)[0] or "application/octet-stream"
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="audio{audio.suffix.lower()}"\r\nContent-Type: {mime}\r\n\r\n'.encode())
        chunks.extend([audio.read_bytes(), f'\r\n--{boundary}--\r\n'.encode()])
        data = b"".join(chunks)
        headers["Content-Type"] = "multipart/form-data; boundary=" + boundary
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(GATEWAY + path, data=data, headers=headers)
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=120) as response:
            return response.read(), response.headers.get_content_type()
    except urllib.error.HTTPError as error:
        if error.code == 401:
            raise ValueError("Gateway rejected the API key (401). Run setup to replace it.") from None
        details = safe_error_details(error, key)
        message = f"Gateway returned HTTP {error.code}; request was not retried."
        if details:
            message += " " + details
        if error.code in (400, 422):
            message += " Correct the rejected inputs before retrying."
        raise ValueError(message) from None
    except (urllib.error.URLError, TimeoutError):
        raise ValueError("Gateway connection failed or timed out; request was not retried.") from None


def prepare_skill_request(skill, body, model=None):
    config = json.loads((Path(__file__).parents[1] / "models.json").read_text())
    item = config["skills"].get(skill)
    if not item or not item["default_model"]:
        raise ValueError("This skill has no configured model for the configured JALA connections.")
    if not isinstance(body, dict):
        raise ValueError("Request body must be a JSON object.")
    if model and body.get("model") and model != body["model"]:
        raise ValueError("The --model option conflicts with the request body model.")
    selected = model or body.get("model") or item["default_model"]
    if selected not in item["models"]:
        raise ValueError("Model is not in the configured allowed list for this skill.")
    prepared = {**body, "model": selected}
    if skill == "9router-chat":
        prepared.setdefault("stream", False)
    elif skill == "9router-image":
        # Verified JALA request shape. Optional size/format are forwarded only
        # when provided; their role in a previous 400 was not established.
        prepared.setdefault("n", 1)
    return item["catalog"], item["endpoint"], prepared


def run_skill(skill, body, key, model=None, audio=None):
    catalog, endpoint, prepared = prepare_skill_request(skill, body, model)
    data, content_type = send(catalog, key)
    result = json.loads(data)
    if content_type != "application/json" or not isinstance(result, dict) or not isinstance(result.get("data"), list):
        raise ValueError("Gateway returned an invalid model catalog; generation was not submitted.")
    ids = {item.get("id") for item in result["data"] if isinstance(item, dict)}
    if prepared["model"] not in ids:
        raise ValueError("Selected model is no longer listed by the gateway; generation was not submitted.")
    if skill == "9router-stt" and audio is None:
        raise ValueError("Transcription requires --audio-file.")
    if skill == "9router-tts":
        voice = prepared.pop("voice", "alloy")
        if not isinstance(voice, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", voice):
            raise ValueError("Voice must be a name such as alloy.")
        prepared["model"] += "/" + voice
    elif skill in {"9router-web-search", "9router-web-fetch"}:
        prepared["model"] = "exa"
    return send(endpoint, key, prepared, audio)


def setup():
    if not sys.stdin.isatty():
        raise ValueError("Run setup in your own interactive terminal; do not paste the key into chat.")
    key = validate_key(getpass.getpass("JALA 9Router API key (hidden): ").strip())
    verify_and_save(key)
    print("API key verified and saved locally. Ready to use JALA 9Router.")


def verify_and_save(key, configure=False, add_models=()):
    """Verify and save the key, then optionally configure a host provider.

    ``configure`` accepts ``False`` (credential only), ``True``/``"codex"``
    (legacy meaning), or ``"opencode"``/``"claude"``. ``add_models`` are
    extra gateway model IDs to include (OpenCode/Claude only).
    """
    key = validate_key(key)
    host = _setup_host(configure)
    if add_models and host == "codex":
        raise ValueError("Adding models with --model is supported for OpenCode and Claude Code setup only.")
    if host:
        HOST_VALIDATORS[host]()
    data, content_type = send("/v1/models", key)
    result = json.loads(data)
    if content_type != "application/json" or not isinstance(result, dict) or not isinstance(result.get("data"), list):
        raise ValueError("Gateway did not return a model list; key was not saved.")
    error_type = CodexSetupError if host == "codex" else ProviderSetupError
    try:
        save_key(key)
    except (OSError, ValueError, subprocess.CalledProcessError):
        if host == "codex":
            raise CodexSetupError("Credential verified, but local credential storage could not be confirmed. Model catalog unchanged. Codex configuration unchanged. Restore access to local credential storage before retrying setup.") from None
        if host:
            raise ProviderSetupError(f"Credential verified, but local credential storage could not be confirmed. {HOST_DISPLAY[host]} configuration unchanged. Restore access to local credential storage before retrying setup.") from None
        raise
    if host:
        try:
            if host in ("opencode", "claude"):
                HOST_CONFIGURERS[host](key, add_models)
            else:
                HOST_CONFIGURERS[host](key)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            if host == "codex":
                details = str(error) if isinstance(error, CodexSetupError) else "Model catalog unchanged. Codex configuration unchanged."
            else:
                details = str(error) if isinstance(error, ProviderSetupError) else f"{HOST_DISPLAY[host]} configuration unchanged."
            retry_command = f"setup-{host} --reuse-saved-key"
            raise error_type("Credential verified and saved. " + details + " Retry setup with " + retry_command + " after fixing local configuration or permissions.") from None
    return None


def setup_server(configure=False, add_models=()):
    host = _setup_host(configure)
    if add_models and host == "codex":
        raise ValueError("Adding models with --model is supported for OpenCode and Claude Code setup only.")
    if host:
        HOST_VALIDATORS[host]()
    token = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(24)
    endpoint = f"/api/setup-{host}" if host else "/api/setup"
    html = (Path(__file__).parents[1] / "assets" / "setup.html").read_text()
    html = html.replace("__NONCE__", nonce).replace("__CONFIGURE__", json.dumps(host) if host else "false")
    html = html.encode()

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(5)
            super().setup()

        def log_message(self, format, *args):
            pass

        def reply(self, status, body, content_type="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(body)

        def allowed_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.allowed_host() or self.path != "/":
                self.reply(404, b'{"error":"Not found."}')
                return
            self.reply(200, html, "text/html; charset=utf-8")

        def do_POST(self):
            origin = f"http://127.0.0.1:{self.server.server_port}"
            supplied = self.headers.get("X-Setup-Token", "")
            if (not self.allowed_host() or self.path != endpoint
                    or self.headers.get("Origin") != origin
                    or not hmac.compare_digest(supplied.encode(), token.encode())):
                self.reply(403, b'{"error":"Invalid setup session. Launch setup-web again."}')
                return
            if self.headers.get("Content-Type") != "application/json":
                self.reply(415, b'{"error":"Expected JSON."}')
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 8192:
                    raise ValueError("Invalid request size.")
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict) or not isinstance(payload.get("key"), str):
                    raise ValueError("Enter a valid API key.")
                verify_and_save(payload["key"].strip(), configure=host or False, add_models=add_models)
            except ProviderSetupError as error:
                self.reply(400, json.dumps({"error": str(error)}).encode())
                return
            except (ValueError, OSError, subprocess.CalledProcessError):
                self.reply(400, b'{"error":"Could not verify and save the key. Check your API key, gateway connection, and local file permissions."}')
                return
            self.reply(200, b'{"ok":true}')
            self.server.completed = True

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.timeout = 1
    server.completed = False
    server.configure_codex = host == "codex"
    server.setup_host = host
    server.setup_endpoint = endpoint
    server.setup_url = f"http://127.0.0.1:{server.server_port}/#token={token}"
    return server


SETUP_APPLY_HINTS = {
    "codex": "restart Codex to apply it",
    "opencode": "OpenCode reloads configuration automatically; select " + OPENCODE_MODEL + " if it is not already active",
    "claude": "start a new Claude Code session to apply it",
}
REVERT_APPLY_HINTS = {
    "codex": "restart Codex and sign in if prompted",
    "opencode": "OpenCode reloads configuration automatically",
    "claude": "start a new Claude Code session and sign in if prompted",
}


def setup_web(open_browser=True, configure=False, add_models=()):
    host = _setup_host(configure)
    with setup_server(configure=host or False, add_models=add_models) as server:
        print("Open this local API-key form: " + server.setup_url, flush=True)
        print("Session closes after saving or after 15 minutes. Ctrl+C cancels.", flush=True)
        if open_browser:
            webbrowser.open(server.setup_url)
        deadline = time.monotonic() + 900
        while not server.completed and time.monotonic() < deadline:
            server.handle_request()
        if server.completed and host:
            print("API key verified and saved. " + HOST_DISPLAY[host] + " configuration updated; " + SETUP_APPLY_HINTS[host] + ".")
        else:
            print("API key verified and saved." if server.completed else "Setup session expired.")


def _detected_host(requested="auto"):
    if requested and requested != "auto":
        return requested
    host = detect_host()
    if not host:
        raise ValueError("Could not detect the current harness from the environment. Specify --host codex, --host opencode, or --host claude, or use the host-specific setup command (for example, Setup OpenCode).")
    return host


def run_host_setup(host, reuse_saved_key=False, no_open=False, add_models=()):
    if add_models and host == "codex":
        raise ValueError("Adding models with --model is supported for OpenCode and Claude Code setup only.")
    if reuse_saved_key:
        verify_and_save(load_key(), configure=host, add_models=add_models)
        print("Saved API key verified. " + HOST_DISPLAY[host] + " configuration updated; " + SETUP_APPLY_HINTS[host] + ".")
    else:
        setup_web(not no_open, configure=host, add_models=add_models)


def run_host_revert(host):
    changed, references = HOST_REVERTERS[host]()
    display = HOST_DISPLAY[host]
    if changed:
        print(f"{display} provider setup reverted; {REVERT_APPLY_HINTS[host]}. Saved plugin key retained.")
    else:
        print(f"{display} provider setup already reverted; no settings or credentials changed.")
    if references:
        print("Remaining configuration references or unsupported settings (unchanged; update explicitly): " + json.dumps(references))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("setup", help="Enter, verify, and save an API key in a hidden prompt")
    web = commands.add_parser("setup-web", help="Open a local HTML form to verify and save your API key")
    web.add_argument("--no-open", action="store_true", help="Print the local URL without opening a browser")
    codex = commands.add_parser("setup-codex", help="Configure Codex to use the JALA 9Router provider")
    codex.add_argument("--no-open", action="store_true", help="Print the local URL without opening a browser")
    codex.add_argument("--reuse-saved-key", action="store_true", help="Verify and reuse the locally saved key without opening the form")
    commands.add_parser("backup-codex-key", help="Save the Codex provider key to the OS credential store before reverting setup")
    commands.add_parser("revert-codex", help="Remove JALA 9Router Codex settings, preserving the saved plugin key")
    commands.add_parser("update-codex-catalog", help="Update the installed Codex model catalog from the bundled plugin catalog, preserving installed-only models")
    for host in ("opencode", "claude"):
        setup_host_parser = commands.add_parser(f"setup-{host}", help=f"Configure {HOST_DISPLAY[host]} to use the JALA 9Router provider")
        setup_host_parser.add_argument("--no-open", action="store_true", help="Print the local URL without opening a browser")
        setup_host_parser.add_argument("--reuse-saved-key", action="store_true", help="Verify and reuse the locally saved key without opening the form")
        setup_host_parser.add_argument("--model", dest="add_models", action="append", default=[], metavar="GATEWAY_MODEL_ID",
                                       help="Also add this gateway model alias (repeatable); validated against the live catalog")
        commands.add_parser(f"backup-{host}-key", help=f"Save the {HOST_DISPLAY[host]} provider key to the OS credential store before reverting setup")
        commands.add_parser(f"revert-{host}", help=f"Remove JALA 9Router {HOST_DISPLAY[host]} settings, preserving the saved plugin key")
    detected_setup = commands.add_parser("setup-detected", help="Configure the detected harness (Codex, OpenCode, or Claude Code) to use the JALA 9Router provider")
    detected_setup.add_argument("--host", choices=["auto", *PROVIDER_HOSTS], default="auto", help="Host to configure (default: detect from the environment)")
    detected_setup.add_argument("--no-open", action="store_true", help="Print the local URL without opening a browser")
    detected_setup.add_argument("--reuse-saved-key", action="store_true", help="Verify and reuse the locally saved key without opening the form")
    detected_setup.add_argument("--model", dest="add_models", action="append", default=[], metavar="GATEWAY_MODEL_ID",
                                help="Also add this gateway model alias (repeatable; OpenCode/Claude only)")
    detected_revert = commands.add_parser("revert-detected", help="Remove JALA 9Router settings from the detected harness, preserving the saved plugin key")
    detected_revert.add_argument("--host", choices=["auto", *PROVIDER_HOSTS], default="auto", help="Host to revert (default: detect from the environment)")
    commands.add_parser("status", help="Report whether a key is configured without displaying it")
    commands.add_parser("forget", help="Remove the locally saved key (does not revoke it)")
    commands.add_parser("migrate", help="Move a legacy plaintext key to the OS credential store")
    commands.add_parser("install-runtime", help="Install credential helper dependencies in a private Python environment")
    request = commands.add_parser("request", help="Make an authenticated GET or JSON POST")
    request.add_argument("path", help="Relative endpoint, for example /v1/models")
    request.add_argument("--body", type=Path, help="JSON request file; makes this a POST")
    request.add_argument("--output", type=Path, help="Save the response to a new file")
    request.add_argument("--audio-file", type=Path, help="Transcription audio; --body supplies model and options")
    run = commands.add_parser("run", help="Execute a skill with its configured model and endpoint")
    run.add_argument("skill", choices=["9router-chat", "9router-image", "9router-tts", "9router-stt", "9router-embeddings", "9router-web-search", "9router-web-fetch"])
    run.add_argument("--body", type=Path, required=True, help="Task input as JSON; model is optional")
    run.add_argument("--model", help="Override the default with an allowed model")
    run.add_argument("--output", type=Path, help="Save the response to a new file")
    run.add_argument("--audio-file", type=Path, help="Audio input for transcription")
    args = parser.parse_args()
    _command_host = {
        "setup-codex": "codex", "revert-codex": "codex", "backup-codex-key": "codex", "update-codex-catalog": "codex",
        "setup-opencode": "opencode", "revert-opencode": "opencode", "backup-opencode-key": "opencode",
        "setup-claude": "claude", "revert-claude": "claude", "backup-claude-key": "claude",
    }.get(args.command)
    if _command_host is None and args.command in ("setup-detected", "revert-detected"):
        try:
            _command_host = _detected_host(args.host)
        except ValueError:
            _command_host = None
    if args.command != "install-runtime" and (sys.platform in ("darwin", "win32") or sys.platform.startswith("linux")):
        # Preserve the simple setup command across plugin upgrades and host interpreters.
        import importlib.util
        missing_runtime_modules = ["keyring"]
        if _command_host == "codex":
            missing_runtime_modules.append("tomlkit")
        if sys.version_info < (3, 11):
            missing_runtime_modules.append("tomli")
        if any(importlib.util.find_spec(module) is None for module in missing_runtime_modules):
            python = runtime_python()
            if python.is_file() and os.path.abspath(python) != os.path.abspath(sys.executable):
                os.execv(str(python), [str(python), str(Path(__file__).absolute()), *sys.argv[1:]])
    try:
        if _command_host == "codex" and args.command != "backup-codex-key" and tomlkit is None:
            raise ValueError("Run gateway.py install-runtime to install the Codex TOML parser.")
        if args.command == "install-runtime":
            install_runtime()
        elif args.command == "setup":
            setup()
        elif args.command == "setup-web":
            setup_web(not args.no_open)
        elif args.command == "setup-codex":
            run_host_setup("codex", args.reuse_saved_key, args.no_open)
        elif args.command == "backup-codex-key":
            backup_codex_key()
            print("Codex API key saved in the OS credential store for later setup.")
        elif args.command == "revert-codex":
            run_host_revert("codex")
        elif args.command == "update-codex-catalog":
            result = update_codex_catalog()
            if result["changed"]:
                print("Codex model catalog updated: " + result["catalog_path"])
            else:
                print("Codex model catalog already up to date: " + result["catalog_path"])
            if result["added_models"]:
                print("Added models: " + json.dumps(result["added_models"]))
            if result["updated_models"]:
                print("Updated models: " + json.dumps(result["updated_models"]))
            if result["preserved_models"]:
                print("Preserved installed-only models: " + json.dumps(result["preserved_models"]))
            if result["changed"]:
                print("Restart Codex to reload the model catalog.")
        elif args.command in ("setup-opencode", "setup-claude"):
            run_host_setup(args.command.split("-", 1)[1], args.reuse_saved_key, args.no_open, args.add_models)
        elif args.command in ("backup-opencode-key", "backup-claude-key"):
            host = args.command.split("-", 1)[1].rsplit("-key", 1)[0]
            HOST_BACKUPS[host]()
            print(f"{HOST_DISPLAY[host]} API key saved in the OS credential store for later setup.")
        elif args.command in ("revert-opencode", "revert-claude"):
            run_host_revert(args.command.split("-", 1)[1])
        elif args.command == "setup-detected":
            run_host_setup(_detected_host(args.host), args.reuse_saved_key, args.no_open, args.add_models)
        elif args.command == "revert-detected":
            run_host_revert(_detected_host(args.host))
        elif args.command == "status":
            load_key()
            print("API key configured. Gateway: " + GATEWAY)
        elif args.command == "forget":
            forget_key()
            print("Saved key removed. Any NINEROUTER_KEY environment override remains active.")
        elif args.command == "migrate":
            migrate_key()
        else:
            body = json.loads(args.body.read_text()) if args.body else None
            if args.body and not isinstance(body, dict):
                raise ValueError("Request body must be a JSON object.")
            if not args.output and ((args.command == "run" and args.skill == "9router-tts")
                    or (args.command == "request" and urllib.parse.urlsplit(args.path).path == "/v1/audio/speech"
                        and urllib.parse.parse_qs(urllib.parse.urlsplit(args.path).query).get("response_format") != ["json"])):
                raise ValueError("Speech audio requires --output.")
            if args.command == "run" and args.skill == "9router-stt" and not args.audio_file:
                raise ValueError("Transcription requires --audio-file.")
            # Reserve the output before any paid request; fail early on permissions,
            # missing directories, or an existing file. Remove it on request failure.
            output = args.output.open("xb") if args.output else None
            try:
                if args.command == "run":
                    data, content_type = run_skill(args.skill, body, load_key(), args.model, args.audio_file)
                else:
                    data, content_type = send(args.path, load_key(), body, args.audio_file)
                if output:
                    output.write(data)
                    output.close()
                    print("Response saved: " + str(args.output))
                elif content_type == "application/json" or content_type.startswith("text/"):
                    sys.stdout.write(data.decode("utf-8") + "\n")
                else:
                    raise ValueError("Binary response requires --output.")
            except BaseException:
                if output:
                    output.close()
                    args.output.unlink(missing_ok=True)
                raise
    except subprocess.CalledProcessError:
        print("Dependency installation failed; no credentials were saved.", file=sys.stderr)
        return 1
    except (ValueError, OSError) as error:
        # Avoid printing OS exception filenames or JSON document contents.
        message = str(error) if isinstance(error, ValueError) and not isinstance(error, json.JSONDecodeError) else "Local file or JSON operation failed."
        print(message, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("Cancelled.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
