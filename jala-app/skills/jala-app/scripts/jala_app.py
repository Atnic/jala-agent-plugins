#!/usr/bin/env python3
"""Device sign-in and direct production JALA REST access."""
import argparse
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4


API_ORIGIN = "https://app.jala.tech"
SERVICE = "JALA App plugin"
LIMIT = 32 * 1024 * 1024
API_PATH = re.compile(r"/api/(?:[A-Za-z0-9_,-]+/)*[A-Za-z0-9_,-]+")


class Failure(Exception):
    def __init__(self, code, **details):
        self.result = {"error": code, **details}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def https_origin(value):
    try:
        url = urlsplit(value)
        if (url.scheme == "https" and url.hostname and not url.username
                and not url.password and url.path in ("", "/")
                and not url.query and not url.fragment):
            return f"https://{url.netloc}"
    except ValueError:
        pass
    raise Failure("invalid_auth_origin")


class Keychain:
    def __init__(self, profile):
        self.profile = profile
        try:
            if sys.platform == "darwin":
                from keyring.backends.macOS import Keyring
            elif sys.platform == "win32":
                from keyring.backends.Windows import WinVaultKeyring as Keyring
            elif sys.platform.startswith("linux"):
                from keyring.backends.SecretService import Keyring
            else:
                raise RuntimeError
            self.backend = Keyring()
            if self.backend.priority <= 0:
                raise RuntimeError
        except Exception:
            raise Failure("os_keychain_unavailable") from None

    def read(self):
        try:
            value = self.backend.get_password(SERVICE, self.profile)
            return json.loads(value) if value else {}
        except Exception:
            raise Failure("os_keychain_read_failed") from None

    def write(self, value):
        try:
            self.backend.set_password(SERVICE, self.profile, json.dumps(value))
        except Exception:
            raise Failure("os_keychain_write_failed") from None

    def clear(self):
        try:
            if self.backend.get_password(SERVICE, self.profile) is not None:
                self.backend.delete_password(SERVICE, self.profile)
        except Exception:
            raise Failure("os_keychain_delete_failed") from None


def http(method, url, *, headers=None, data=None):
    req = Request(url, data=data, method=method, headers={
        "Accept": "application/json", "User-Agent": "JALA-App-Plugin/0.1.0",
        **(headers or {}),
    })
    try:
        with build_opener(NoRedirect()).open(req, timeout=30) as response:
            return response.status, decode(response.read(LIMIT + 1))
    except HTTPError as error:
        with error:
            try:
                return error.code, decode(error.read(LIMIT + 1))
            except Failure:
                return error.code, None
    except (OSError, URLError, ValueError):
        raise Failure("transport_error") from None


def decode(raw):
    if len(raw) > LIMIT:
        raise Failure("response_too_large")
    try:
        return json.loads(raw) if raw else None
    except (ValueError, UnicodeError):
        raise Failure("invalid_json_response") from None


def positive_int(data, key):
    value = data.get(key)
    if type(value) is not int or value < 1:
        raise Failure("invalid_sign_in_response")
    return value


def required_string(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise Failure("invalid_sign_in_response")
    return value


class Client:
    def __init__(self, store, auth_origin, transport=http, now=time.time):
        self.store = store
        self.auth_origin = https_origin(auth_origin)
        self.transport = transport
        self.now = now

    def broker(self, operation, payload):
        status, body = self.transport(
            "POST", f"{self.auth_origin}/{operation}", data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        if isinstance(body, dict) and status in (400, 401, 403, 429):
            code = body.get("error")
            if code in ("authorization_pending", "slow_down", "access_denied", "expired_token", "invalid_grant"):
                return {"error": code}
        if status != 200 or not isinstance(body, dict):
            raise Failure("sign_in_service_error", http_status=status)
        return body

    def state(self):
        state = self.store.read()
        if state and state.get("origin") != self.auth_origin:
            raise Failure("auth_origin_changed")
        return state

    def start(self):
        state = self.state()
        result = self.broker("start", {})
        verification_url = required_string(result, "verification_uri")
        url = urlsplit(verification_url)
        if (url.scheme != "https" or url.netloc != urlsplit(API_ORIGIN).netloc
                or url.path != "/oauth/device" or url.query or url.fragment
                or any(c.isspace() for c in verification_url)):
            raise Failure("invalid_verification_url")
        user_code = required_string(result, "user_code")
        if not re.fullmatch(r"[A-Za-z0-9-]{4,32}", user_code):
            raise Failure("invalid_sign_in_response")
        interval = positive_int(result, "interval")
        if interval < 5:
            interval = 5
        expires_in = positive_int(result, "expires_in")
        now = self.now()
        state.update(origin=self.auth_origin, pending={
            "device_code": required_string(result, "device_code"),
            "expires_at": now + expires_in, "interval": interval, "next_poll": now + interval,
        })
        self.store.write(state)
        return {"status": "authorization_pending", "verification_uri": verification_url,
                "user_code": user_code, "interval": interval, "expires_in": expires_in}

    def save_tokens(self, state, result):
        tokens = {
            "access_token": required_string(result, "access_token"),
            "refresh_token": required_string(result, "refresh_token"),
            "expires_at": self.now() + positive_int(result, "expires_in"),
        }
        if required_string(result, "token_type").lower() != "bearer":
            raise Failure("invalid_sign_in_response")
        state.update(origin=self.auth_origin, tokens=tokens)
        self.store.write(state)
        return tokens

    def poll(self):
        state = self.state()
        pending = state.get("pending")
        if not pending:
            raise Failure("no_pending_sign_in")
        now = self.now()
        if now >= pending["expires_at"]:
            state.pop("pending")
            self.store.write(state)
            raise Failure("expired_token")
        if now < pending["next_poll"]:
            return {"status": "authorization_pending", "retry_after": max(1, int(pending["next_poll"] - now + .999))}
        pending["next_poll"] = now + pending["interval"]
        self.store.write(state)
        result = self.broker("poll", {"device_code": pending["device_code"]})
        code = result.get("error")
        if code == "slow_down":
            pending["interval"] += 5
            pending["next_poll"] = self.now() + pending["interval"]
            self.store.write(state)
        if code in ("authorization_pending", "slow_down"):
            return {"status": code, "retry_after": pending["interval"]}
        if code in ("access_denied", "expired_token"):
            state.pop("pending")
            self.store.write(state)
            raise Failure(code)
        state.pop("pending")
        self.save_tokens(state, result)
        return {"status": "connected"}

    def token(self, force=False):
        state = self.state()
        tokens = state.get("tokens")
        if not tokens:
            raise Failure("sign_in_required")
        if force or tokens["expires_at"] <= self.now() + 30:
            result = self.broker("refresh", {"refresh_token": tokens["refresh_token"]})
            if result.get("error") == "invalid_grant":
                state.pop("tokens")
                self.store.write(state)
                raise Failure("sign_in_required")
            tokens = self.save_tokens(state, result)
        return tokens["access_token"]

    def request(self, method, path, query=(), data=None, content_type=None):
        if not API_PATH.fullmatch(path):
            raise Failure("invalid_api_path")
        if any(key.lower() in ("access_token", "cache_key", "refresh_token", "client_secret") for key, _ in query):
            raise Failure("credentials_in_query")
        url = API_ORIGIN + path + ("?" + urlencode(query) if query else "")
        headers = {"Authorization": "Bearer " + self.token()}
        if content_type:
            headers["Content-Type"] = content_type
        try:
            status, response = self.transport(method, url, headers=headers, data=data)
        except Failure as error:
            if method != "GET":
                raise Failure("write_outcome_unknown") from None
            raise error
        if status == 401:
            if method != "GET":
                raise Failure("write_outcome_unknown", http_status=status)
            headers["Authorization"] = "Bearer " + self.token(force=True)
            status, response = self.transport(method, url, headers=headers, data=data)
        if 200 <= status < 300:
            return response
        if (status >= 500 or 300 <= status < 400) and method != "GET":
            raise Failure("write_outcome_unknown", http_status=status)
        raise Failure("jala_request_failed", http_status=status, response=response)


def pairs(values):
    result = []
    for value in values:
        key, separator, item = value.partition("=")
        if not key or not separator:
            raise Failure("expected_key_value")
        result.append((key, item))
    return result


def multipart(fields, files):
    boundary = uuid4().hex
    chunks = []
    for name, value in fields:
        if not re.fullmatch(r"[A-Za-z0-9_.\[\]-]+", name):
            raise Failure("invalid_multipart_field")
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n'.encode() + value.encode() + b"\r\n")
    for name, file in files:
        path = Path(file)
        if not re.fullmatch(r"[A-Za-z0-9_.\[\]-]+", name) or any(c in path.name for c in '\r\n"\\'):
            raise Failure("invalid_multipart_file")
        with path.open("rb") as stream:
            value = stream.read(LIMIT + 1)
        if len(value) > LIMIT or sum(map(len, chunks)) + len(value) > LIMIT:
            raise Failure("request_too_large")
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        chunks.append((f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{path.name}"\r\n'
                       f"Content-Type: {kind}\r\n\r\n").encode() + value + b"\r\n")
    return b"".join(chunks) + f"--{boundary}--\r\n".encode(), f"multipart/form-data; boundary={boundary}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="default")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("start", "poll", "status", "refresh", "disconnect"):
        commands.add_parser(name)
    request = commands.add_parser("request")
    request.add_argument("method", choices=("GET", "POST", "PUT", "PATCH", "DELETE"))
    request.add_argument("path")
    request.add_argument("--query", action="append", default=[])
    request.add_argument("--body-file", type=Path)
    request.add_argument("--field", action="append", default=[])
    request.add_argument("--file", action="append", default=[])
    args = parser.parse_args()
    try:
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", args.profile):
            raise Failure("invalid_profile")
        store = Keychain(args.profile)
        if args.command == "disconnect":
            store.clear()
            result = {"status": "disconnected"}
        else:
            client = Client(store, os.environ.get("JALA_APP_AUTH_URL", ""))
            if args.command == "start":
                result = client.start()
            elif args.command == "poll":
                result = client.poll()
            elif args.command == "status":
                result = client.request("GET", "/api/profile")
            elif args.command == "refresh":
                client.token(force=True)
                result = {"status": "connected"}
            else:
                data = content_type = None
                if args.body_file and (args.file or args.field):
                    raise Failure("choose_one_body_format")
                if args.body_file:
                    with args.body_file.open("rb") as stream:
                        data = stream.read(LIMIT + 1)
                    content_type = "application/json"
                    if not isinstance(decode(data), dict):
                        raise Failure("expected_json_object")
                elif args.file or args.field:
                    data, content_type = multipart(pairs(args.field), pairs(args.file))
                if args.method == "GET" and data is not None:
                    raise Failure("get_body_unsupported")
                result = client.request(args.method, args.path, pairs(args.query), data, content_type)
        print(json.dumps(result, ensure_ascii=False))
    except Failure as error:
        print(json.dumps(error.result, ensure_ascii=False), file=sys.stderr)
        return 1
    except (OSError, ValueError):
        print(json.dumps({"error": "local_io_or_invalid_input"}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
