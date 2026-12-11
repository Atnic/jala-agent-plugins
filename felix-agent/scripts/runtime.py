"""Private local state and OS-native credentials for named Felix connections."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit, urlunsplit
import uuid
import venv

SERVICE = "tech.jala.felix-agent"


class FelixError(Exception):
    def __init__(self, message, **details):
        super().__init__(message)
        self.details = details


def state_dir():
    return Path(os.environ.get("FELIX_AGENT_HOME", Path.home() / ".local/share/jala-felix-agent"))


def private_dir(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.is_symlink():
        raise FelixError("Local state directory must not be a symbolic link.")
    if os.name != "nt":
        path.chmod(0o700)
    return path


def write_json(path, value):
    path = Path(path)
    private_dir(path.parent)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".pending-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def profile_name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", value):
        raise FelixError("Connection name must be 1–64 letters, digits, underscores, or hyphens.")
    return value


def detect_host(environ=None):
    """Detect the harness this helper was launched from, by environment.

    Claude Code sets ``CLAUDECODE=1`` (and ``CLAUDE_CODE_*``) for its
    subprocesses, OpenCode sets ``OPENCODE_SESSION_ID``, and Codex sets
    ``CODEX_THREAD_ID``. Returns ``None`` when no marker is present; the
    calling agent's own known harness takes precedence over this
    fallback (see the ``setup-detected`` command in manage.py).
    """
    env = os.environ if environ is None else environ
    if env.get("CLAUDECODE") or env.get("CLAUDE_CODE_ENTRYPOINT") or env.get("CLAUDE_CODE_SESSION_ID"):
        return "claude"
    if env.get("OPENCODE_SESSION_ID") or env.get("OPENCODE"):
        return "opencode"
    if env.get("CODEX_THREAD_ID") or env.get("CODEX_SESSION_ID") or env.get("CODEX_CI"):
        return "codex"
    return None


def normalize_url(value):
    try:
        if not isinstance(value, str) or re.search(r"[\s\\\x00-\x1f\x7f]", value):
            raise ValueError()
        parts = urlsplit(value)
        port = parts.port
        if (parts.scheme not in {"http", "https"} or not parts.hostname or parts.username is not None
                or parts.password is not None or parts.query or parts.fragment):
            raise ValueError()
        if not re.fullmatch(r"[A-Za-z0-9.:_-]+", parts.hostname):
            raise ValueError()
        if parts.scheme == "http":
            try:
                local = ipaddress.ip_address(parts.hostname).is_loopback
            except ValueError:
                local = parts.hostname.lower() == "localhost"
            if not local:
                raise FelixError("Use HTTPS for remote Felix connections; HTTP is supported only on loopback.")
        path = parts.path.rstrip("/")
        if not re.fullmatch(r"[A-Za-z0-9/_.-]*", path) or any(p in {".", ".."} for p in path.split("/")):
            raise ValueError()
        if not path.endswith("/v1"):
            path += "/v1"
        hostname = parts.hostname.lower()
        host = f"[{hostname}]" if ":" in hostname else hostname
        authority = host + (f":{port}" if port is not None else "")
        return urlunsplit((parts.scheme, authority, path, "", ""))
    except (ValueError, TypeError):
        raise FelixError("Provide a Felix HTTP(S) base URL without credentials, query, or fragment.") from None


@contextmanager
def local_lock(home, name):
    """OS-released advisory lock; coordinates this plugin's local processes only."""
    path = private_dir(Path(home) / "locks") / (hashlib.sha256(name.encode()).hexdigest() + ".lock")
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(fd, "r+b") as stream:
        try:
            if os.name == "nt":
                import msvcrt
                if stream.seek(0, 2) == 0:
                    stream.write(b"0")
                    stream.flush()
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise FelixError("Another local operation is using this connection/session. Retry after it finishes.") from None
        try:
            yield
        finally:
            if os.name == "nt":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            # Closing the file releases flock on Unix, including process termination.


def native_keyring():
    try:
        if sys.platform == "darwin":
            from keyring.backends.macOS import Keyring
            store = Keyring()
        elif sys.platform == "win32":
            from keyring.backends.Windows import WinVaultKeyring
            store = WinVaultKeyring()
            store.persist = "local machine"
        elif sys.platform.startswith("linux"):
            from keyring.backends.SecretService import Keyring
            store = Keyring()
        else:
            raise FelixError("This OS has no supported native credential store.")
        if store.priority <= 0:
            raise FelixError("The OS credential store is unavailable or locked.")
        return store
    except ImportError:
        raise FelixError("Credential runtime is missing. Run connections setup to install it.") from None
    except FelixError:
        raise
    except Exception:
        raise FelixError("The OS credential store is unavailable or locked. Unlock it and retry.") from None


class Connections:
    def __init__(self, home=None, secret_store=None):
        self.home = Path(home) if home is not None else state_dir()
        self._store = secret_store

    def secret(self, method, name, *args):
        try:
            store = self._store if self._store is not None else native_keyring()
            return getattr(store, method)(SERVICE, profile_name(name), *args)
        except FelixError:
            raise
        except Exception:
            raise FelixError("Cannot access the OS credential store. Unlock or allow access, then retry.") from None

    def path(self, name):
        return self.home / "connections" / (profile_name(name) + ".json")

    def save(self, name, url, key):
        profile_name(name)
        url = normalize_url(url)
        if not isinstance(key, str) or not re.fullmatch(r"[\x21-\x7e]{8,4096}", key):
            raise FelixError("Enter the Felix API key generated for an API Contact.")
        value = {"base_url": url, "api_key": key, "revision": str(uuid.uuid4())}
        encoded = json.dumps(value)
        # WinVault writes the JSON as UTF-16 into a 2,560-byte generic blob.
        if sys.platform == "win32" and len(encoded.encode("utf-16-le")) > 2560:
            raise FelixError("This URL and API key exceed Windows Credential Manager's size limit (2,560 bytes). Use a shorter instance URL or an Owner-issued key that fits.")
        with local_lock(self.home, "connections"):
            previous = self.secret("get_password", name)
            try:
                self.secret("set_password", name, encoded)
                if self.secret("get_password", name) != encoded:
                    raise FelixError("Could not verify the credential saved in the OS store.")
                public = {"name": name, "base_url": url, "revision": value["revision"],
                          "verified_at": datetime.now(timezone.utc).isoformat()}
                write_json(self.path(name), public)
            except Exception:
                if previous is not None:
                    self.secret("set_password", name, previous)
                elif self.secret("get_password", name) is not None:
                    self.secret("delete_password", name)
                raise
        return public

    def load(self, name):
        raw = self.secret("get_password", name)
        if raw is None:
            raise FelixError("Connection is not configured. Run connections setup with this name.")
        try:
            value = json.loads(raw)
            public = json.loads(self.path(name).read_text(encoding="utf-8"))
            if (not isinstance(value["api_key"], str) or not re.fullmatch(r"[\x21-\x7e]{8,4096}", value["api_key"])
                    or normalize_url(value["base_url"]) != value["base_url"]
                    or value["base_url"] != public["base_url"] or value["revision"] != public["revision"]):
                raise ValueError()
        except (OSError, ValueError, KeyError, TypeError):
            raise FelixError("Connection state is incomplete or invalid. Run connections setup again.") from None
        return value

    def list(self):
        result = []
        for path in sorted((self.home / "connections").glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                result.append({"name": profile_name(path.stem), "base_url": normalize_url(data["base_url"]),
                               "verified_at": data.get("verified_at"), "storage": "native"})
            except (OSError, ValueError, KeyError, TypeError, FelixError):
                result.append({"name": path.stem, "invalid": True})
        return result

    def forget(self, name):
        with local_lock(self.home, "connections"):
            if self.secret("get_password", name) is not None:
                self.secret("delete_password", name)
            self.path(name).unlink(missing_ok=True)
        return {"connection": name, "forgotten": True, "remote_key_revoked": False}


def credential_runtime():
    """Install only on explicit setup; ordinary commands reuse an existing runtime."""
    root = private_dir(state_dir()) / "runtime"
    python = root / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    with local_lock(state_dir(), "runtime"):
        if not python.exists():
            try:
                venv.EnvBuilder(with_pip=True).create(root)
            except (OSError, subprocess.SubprocessError):
                raise FelixError("Could not create the credential runtime. Check Python venv/ensurepip support.") from None
        result = subprocess.run([str(python), "-c", "import keyring, tomlkit"], capture_output=True)
        if result.returncode:
            installed = subprocess.run([str(python), "-m", "pip", "install", "--disable-pip-version-check",
                                        "-r", str(Path(__file__).with_name("requirements.txt"))], capture_output=True)
            if installed.returncode:
                raise FelixError("Could not install the credential runtime. Check Python venv/pip and network access.")
    return python
