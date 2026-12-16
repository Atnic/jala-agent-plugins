"""Browser-session handoff and native storage; never execute captured shell text."""
import hmac
import json
import os
import re
import shutil
import subprocess
import sys
import venv
from contextlib import contextmanager
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import unquote, urlsplit

DEFAULT_SITE = "https://prod-apsoutheast-a.online.tableau.com/#/site/dwiwahyu-dc8998a770/home"
SERVICE = "tech.jala.tableu-site-plugin"
ACCOUNT = "connection"
MAX_IMPORT = 65536


class ApiError(ValueError):
    def __init__(self, message, kind="invalid_input", status=None, codes=None, uncertain=False):
        super().__init__(message)
        self.kind, self.status = kind, status
        self.codes, self.uncertain = codes or [], uncertain

    def as_dict(self):
        return {"error": str(self), "kind": self.kind, "status": self.status,
                "codes": self.codes, "outcome_uncertain": self.uncertain}


def state_dir():
    return Path.home() / ".config/tableu-site-plugin"


def runtime_python():
    root = state_dir() / "runtime"
    return root / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def install_runtime():
    python = runtime_python()
    venv.EnvBuilder(with_pip=True).create(python.parents[1])
    subprocess.run([str(python), "-m", "pip", "install", "-r",
                    str(Path(__file__).with_name("requirements.txt"))], check=True)
    return {"installed": True, "python": str(python)}


def credential_store():
    try:
        if sys.platform == "darwin":
            from keyring.backends.macOS import Keyring
            return Keyring()
        if sys.platform == "win32":
            from keyring.backends.Windows import WinVaultKeyring
            store = WinVaultKeyring()
            store.persist = "local machine"
        elif sys.platform.startswith("linux"):
            from keyring.backends.SecretService import Keyring
            store = Keyring()
        else:
            raise ApiError("This OS has no supported native secret store.", "secret_store")
        _ = store.priority
        return store
    except ImportError:
        raise ApiError("Run install-runtime, then use the returned Python.", "runtime_missing") from None
    except ApiError:
        raise
    except Exception:
        raise ApiError("Unlock or configure the native secret store.", "secret_store") from None


def store_operation(method, *args):
    try:
        return getattr(credential_store(), method)(SERVICE, ACCOUNT, *args)
    except ApiError:
        raise
    except Exception:
        raise ApiError("Cannot access the native secret store.", "secret_store") from None


def text(value, label, limit=16384):
    if (not isinstance(value, str) or not value or len(value) > limit
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise ApiError("Invalid " + label + ".")
    return value


def site_name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,4096}", value):
        raise ApiError("Provide --site with the actual Tableau site content URL, e.g. dwiwahyu-dc8998a770.",
                       "site_required")
    return value


def site_location(url):
    parsed = urlsplit(text(url, "Tableau Cloud site URL", 4096))
    if (parsed.scheme != "https" or not re.fullmatch(r"[a-z0-9-]+\.online\.tableau\.com", parsed.netloc)
            or parsed.path not in ("", "/") or parsed.query):
        raise ApiError("Use the HTTPS Tableau Cloud site URL, including #/site/<content-url>.")
    match = re.fullmatch(r"/site/([A-Za-z0-9_-]+)(?:/[^?#]*)?", parsed.fragment)
    if not match:
        raise ApiError("Site URL must identify #/site/<content-url>.")
    return "https://" + parsed.netloc, match.group(1)


def cookie_pair(cookie, xsrf):
    text(cookie, "cookie header", 32768)
    text(xsrf, "XSRF header")
    parsed = SimpleCookie()
    try:
        parsed.load(cookie)
    except Exception:
        raise ApiError("Cannot parse the captured cookies.") from None
    names = ("workgroup_session_id", "XSRF-TOKEN")
    if any(name not in parsed for name in names):
        raise ApiError("Capture both workgroup_session_id and XSRF-TOKEN cookies.")
    for name in names:
        text(parsed[name].value, "session cookie")
    if not hmac.compare_digest(unquote(parsed["XSRF-TOKEN"].value).encode(), xsrf.encode()):
        raise ApiError("The XSRF cookie and header do not match. Capture a fresh request.")
    return "; ".join(name + "=" + parsed[name].coded_value for name in names)


def validate_connection(value):
    expected = {"origin", "site_content_url", "site_luid", "site_id", "cookie", "xsrf_token"}
    if not isinstance(value, dict) or set(value) != expected:
        raise ApiError("Invalid saved connection; repeat browser setup.", "setup_required")
    for key in expected:
        text(value[key], key, 32768)
    origin, content = site_location(value["origin"] + "/#/site/" + value["site_content_url"])
    if origin != value["origin"] or content != value["site_content_url"]:
        raise ApiError("Invalid site binding.")
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", text(value["site_luid"], "site LUID", 36)):
        raise ApiError("Invalid site LUID.")
    if not text(value["site_id"], "site numeric ID", 32).isdigit():
        raise ApiError("Invalid site numeric ID.")
    cookie_pair(value["cookie"], value["xsrf_token"])
    return value


def decode_sites(raw):
    """Read the original single-site value or the versioned multi-site native value."""
    if raw is None:
        return {}
    try:
        value = json.loads(raw)
        if isinstance(value, dict) and "schema_version" not in value:
            connection = validate_connection(value)
            return {connection["site_content_url"]: connection}
        if (not isinstance(value, dict) or set(value) != {"schema_version", "sites"}
                or type(value["schema_version"]) is not int or value["schema_version"] != 2
                or not isinstance(value["sites"], dict)):
            raise ValueError()
        for name, connection in value["sites"].items():
            if site_name(name) != validate_connection(connection)["site_content_url"]:
                raise ValueError()
        return value["sites"]
    except (ValueError, TypeError, KeyError):
        raise ApiError("Invalid saved site registry; existing credentials were preserved.", "secret_store") from None


def load_connection(site):
    name = site_name(site)
    sites = decode_sites(store_operation("get_password"))
    if name not in sites:
        raise ApiError("No saved session for the selected site. Run tableu-site-setup for its actual site URL.",
                       "setup_required")
    return sites[name]


def list_sites():
    sites = decode_sites(store_operation("get_password"))
    return {"sites": [public_connection(sites[name]) for name in sorted(sites)],
            "note": "Saved site metadata only; use --site <content-url> status --verify to check its session."}


@contextmanager
def site_store_lock():
    """Serialize native-store read/modify/write across this plugin's local processes."""
    directory = state_dir()
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    if directory.is_symlink():
        raise ApiError("The local site-state directory must not be a symlink.", "secret_store")
    path = directory / "sites.lock"
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags, 0o600), "r+b") as stream:
        try:
            if sys.platform == "win32":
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
            raise ApiError("Another local site update is in progress. Retry after it finishes.", "site_store_busy") from None
        try:
            yield
        finally:
            if sys.platform == "win32":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            # Closing the handle releases the advisory lock, including on process exit.


def replace_sites(sites, old):
    """Commit a locked native-store update, verifying read-back and restoring on failure."""
    serialized = json.dumps({"schema_version": 2, "sites": sites}, sort_keys=True) if sites else None
    try:
        if serialized is None:
            store_operation("delete_password")
        else:
            store_operation("set_password", serialized)
        actual = store_operation("get_password")
        matches = actual is None if serialized is None else (
            isinstance(actual, str) and hmac.compare_digest(actual.encode(), serialized.encode()))
        if not matches:
            raise ApiError("Could not verify the saved site registry.", "secret_store")
    except ApiError:
        try:
            if old is not None:
                store_operation("set_password", old)
            else:
                store_operation("delete_password")
            restored = store_operation("get_password")
            matches = restored is None if old is None else (
                isinstance(restored, str) and hmac.compare_digest(restored.encode(), old.encode()))
            if not matches:
                raise ApiError("Native rollback read-back failed.", "secret_store")
        except ApiError:
            raise ApiError("Native site update and rollback could not be verified; inspect saved sites before retrying.",
                           "secret_store", uncertain=True) from None
        raise


def save_connection(connection):
    connection = validate_connection(connection)
    name = connection["site_content_url"]
    with site_store_lock():
        old = store_operation("get_password")
        sites = decode_sites(old)
        if name in sites and sites[name]["origin"] != connection["origin"]:
            raise ApiError("This site content URL is already saved on a different pod. Remove that saved site before replacing it.",
                           "site_mismatch")
        sites[name] = connection
        replace_sites(sites, old)


def forget(site):
    name = site_name(site)
    with site_store_lock():
        old = store_operation("get_password")
        sites = decode_sites(old)
        if name not in sites:
            raise ApiError("The selected site has no saved session; nothing was removed.", "setup_required")
        del sites[name]
        replace_sites(sites, old)
    return {"forgotten": True, "site_content_url": name,
            "note": "Only this site's local session was removed; Tableau sessions are not revoked."}


def public_connection(connection):
    return {k: connection[k] for k in ("origin", "site_content_url", "site_luid", "site_id")}


def decode_ansi(value):
    simple = {"n": "\n", "r": "\r", "t": "\t", "a": "\a", "b": "\b", "f": "\f", "v": "\v"}
    def replace(match):
        code = match.group(0)[1:]
        if code[0] in "uUx":
            return chr(int(code[1:], 16))
        if code[0] in "01234567":
            return chr(int(code, 8))
        return simple.get(code, code)
    return re.sub(r"\\(?:u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|x[0-9a-fA-F]{1,2}|[0-7]{1,3}|.)", replace, value)


def shell_words(source):
    """Data-only lexer for Chrome's POSIX cURL export, including Bash $'…'."""
    if len(source) > MAX_IMPORT:
        raise ApiError("Captured request is too large.")
    words, word, started, i = [], [], False, 0
    while i < len(source):
        char = source[i]
        if char.isspace():
            if started:
                words.append("".join(word)); word, started = [], False
            i += 1; continue
        if char == "\\":
            if i + 1 >= len(source):
                raise ApiError("Incomplete cURL escape.")
            if source[i + 1] != "\n":
                word.append(source[i + 1]); started = True
            i += 2; continue
        ansi = source.startswith("$'", i)
        if char in "'\"" or ansi:
            quote = "'" if ansi else char
            i += 2 if ansi else 1
            part = []
            while i < len(source) and source[i] != quote:
                if source[i] == "\\" and (ansi or quote == '"'):
                    if i + 1 >= len(source):
                        raise ApiError("Incomplete quoted escape.")
                    part.extend(source[i:i + 2]); i += 2
                else:
                    part.append(source[i]); i += 1
            if i >= len(source):
                raise ApiError("Unclosed cURL quote.")
            chunk = "".join(part)
            if ansi:
                chunk = decode_ansi(chunk)
            elif quote == '"':
                chunk = re.sub(r'\\([\\"$`\n])', lambda m: "" if m[1] == "\n" else m[1], chunk)
            word.append(chunk); started = True; i += 1; continue
        if char in ";|&<>`" or source.startswith("$(", i):
            raise ApiError("Use one copied cURL request, not a shell program.")
        word.append(char); started = True; i += 1
    if started:
        words.append("".join(word))
    return words


def parse_curl(source, site_url=DEFAULT_SITE):
    words = shell_words(source)
    if not words or words[0] != "curl":
        raise ApiError("Expected one Chrome Copy as cURL request.")
    url, headers, body, method, i = None, {}, None, None, 1
    valued = {"--url", "-H", "--header", "-b", "--cookie", "-X", "--request", "--data-raw", "--data"}
    while i < len(words):
        flag = words[i]
        if flag in valued:
            if i + 1 >= len(words):
                raise ApiError("Incomplete cURL option.")
            value = words[i + 1]; i += 2
            if flag == "--url":
                if url is not None:
                    raise ApiError("Capture a single request URL.")
                url = value
            elif flag in ("-H", "--header"):
                name, sep, val = value.partition(":")
                if not sep or name.lower() in headers:
                    raise ApiError("Malformed or duplicate captured header.")
                headers[name.lower()] = val.strip()
            elif flag in ("-b", "--cookie"):
                if "cookie" in headers or value.startswith("@"):
                    raise ApiError("Capture cookie values, not a cookie file.")
                headers["cookie"] = value
            elif flag in ("-X", "--request"):
                method = value.upper()
            else:
                if body is not None:
                    raise ApiError("Capture one JSON request body.")
                body = value
        elif flag in ("--compressed", "--globoff"):
            i += 1
        elif flag.startswith("https://") and url is None:
            url = flag; i += 1
        else:
            raise ApiError("Unsupported cURL option; use Chrome's POSIX cURL export.")
    try:
        payload = json.loads(body or "null")
    except ValueError:
        raise ApiError("Capture the getSessionInfo JSON request.") from None
    if ((method or ("POST" if body else "GET")) != "POST"
            or not isinstance(payload, dict) or payload.get("method") != "getSessionInfo"
            or payload.get("params") not in ({}, None)):
        raise ApiError("Capture the read-only getSessionInfo request.")
    return {"request_url": url, "cookie": headers.get("cookie"),
            "xsrf_token": headers.get("x-xsrf-token"), "site_url": site_url}


def read_clipboard():
    """Read and promptly clear a native DevTools handoff; never print its content."""
    if sys.platform == "darwin":
        read, clear = ["pbpaste"], ["pbcopy"]
    elif sys.platform == "win32":
        read = ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"]
        clear = ["powershell", "-NoProfile", "-Command", "Set-Clipboard -Value ''"]
    elif shutil.which("wl-paste") and shutil.which("wl-copy"):
        read, clear = ["wl-paste", "--no-newline"], ["wl-copy", "--clear"]
    elif shutil.which("xclip"):
        read, clear = ["xclip", "-selection", "clipboard", "-o"], ["xclip", "-selection", "clipboard"]
    else:
        raise ApiError("No supported clipboard bridge; pass the capture through private stdin.", "capture_unavailable")
    try:
        try:
            value = subprocess.check_output(read, text=True, timeout=10)
        finally:
            subprocess.run(clear, input="", text=True, check=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        raise ApiError("Could not read and clear the clipboard. Clear it manually; use private stdin.", "capture_unavailable") from None
    if len(value) > MAX_IMPORT:
        raise ApiError("Capture only one getSessionInfo request.")
    return value
