"""Site-bound HTTP transport and the verified read surface."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from http.cookies import SimpleCookie
from pathlib import Path

from tableu_auth import (ApiError, DEFAULT_SITE, cookie_pair, public_connection,
                         save_connection, site_location, site_name, text, validate_connection)

MAX_RESPONSE = 64 * 1024 * 1024
REGISTRY = Path(__file__).parents[1] / "references/verified-reads.json"


def read_registry():
    """One contract source for offline discovery and read-route enforcement."""
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def read_contracts(match="", method=None, start=0, limit=10):
    """Discover a bounded page of verified contracts without a session or HTTP."""
    if type(start) is not int or start < 0 or type(limit) is not int or not 1 <= limit <= 50:
        raise ApiError("Contract page needs a nonnegative start and limit from 1 to 50.")
    registry = read_registry()
    routes = [route for route in registry["routes"]
              if match.casefold() in route["path"].casefold() and (not method or method == route["method"])]
    # A requested RPC should precede similarly named routes, e.g. Jobs vs JobStatistics.
    needle = match.casefold().rstrip("/")
    routes.sort(key=lambda route: not (route["path"].casefold() == needle
                or route["path"].rsplit("/", 1)[-1].casefold() == needle.rsplit("/", 1)[-1]))
    return {"snapshot": registry["snapshot"], "note": registry["note"],
            "inventory_updated_at": registry["inventory_updated_at"], "timestamp_note": registry["timestamp_note"],
            "example_note": registry["example_note"], "total_count": len(routes), "start": start,
            "next_start": start + limit if start + limit < len(routes) else None,
            "routes": routes[start:start + limit]}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def scoped_path(connection, path):
    text(path, "request path", 32768)
    parsed = urllib.parse.urlsplit(path)
    if parsed.scheme or parsed.netloc or parsed.fragment or not path.startswith("/") or path.startswith("//"):
        raise ApiError("Use an absolute path on the saved origin, not a URL.")
    decoded = parsed.path
    for _ in range(8):
        previous, decoded = decoded, urllib.parse.unquote(decoded)
        if decoded == previous:
            break
    else:
        raise ApiError("Excessively encoded path.")
    if ("\\" in decoded or decoded.startswith("//")
            or any(x in (".", "..") for x in decoded.split("/"))
            or any(ord(c) < 32 or ord(c) == 127 for c in decoded)):
        raise ApiError("Path traversal or control characters are not allowed.")
    match = re.match(r"/api/(?:[0-9.]+|exp)/sites/([^/]+)", decoded)
    if match and match[1] != connection["site_luid"]:
        raise ApiError("This route addresses a different site.", "site_mismatch")
    match = re.match(r"/t/([^/]+)/", decoded)
    if match and match[1] != connection["site_content_url"]:
        raise ApiError("This download addresses a different site.", "site_mismatch")
    for key, value in urllib.parse.parse_qsl(parsed.query):
        if key.lower() in ("siteluid", "site_luid") and value != connection["site_luid"]:
            raise ApiError("Query addresses a different site.", "site_mismatch")
    return path


def check_body_site(connection, value):
    if isinstance(value, list):
        for item in value:
            check_body_site(connection, item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in ("siteluid", "site_luid") and str(item) != connection["site_luid"]:
                raise ApiError("Payload addresses a different site.", "site_mismatch")
            if key.lower() in ("siteid", "site_id") and str(item) not in (connection["site_id"], connection["site_luid"]):
                raise ApiError("Payload addresses a different site.", "site_mismatch")
            check_body_site(connection, item)
        if value.get("field") == "siteId":
            values = value.get("values", [value.get("value")])
            if any(str(x) != connection["site_id"] for x in values):
                raise ApiError("Filter addresses a different site.", "site_mismatch")


def error_codes(value):
    codes = []
    if not isinstance(value, dict):
        return codes
    for container in (value, value.get("result", {})):
        if not isinstance(container, dict):
            continue
        errors = container.get("errors", [])
        if isinstance(container.get("error"), dict):
            errors = [container["error"]] + (errors if isinstance(errors, list) else [])
        if isinstance(errors, list):
            for item in errors:
                if isinstance(item, dict):
                    code = item.get("code", item.get("errorCode", "unspecified"))
                    codes.append(code)
    return codes


class Client:
    def __init__(self, connection, opener=None):
        self.connection = connection
        self.opener = opener or urllib.request.build_opener(NoRedirect())

    def request(self, method, path, body=None, binary=False, content_type="application/json"):
        scoped_path(self.connection, path)
        check_body_site(self.connection, body)
        if method not in ("GET", "POST") or method == "GET" and body is not None:
            raise ApiError("Only GET without a body or explicit POST contracts are supported.")
        headers = {"Cookie": self.connection["cookie"], "X-XSRF-TOKEN": self.connection["xsrf_token"],
                   "Accept": "application/json", "Cache-Control": "no-cache"}
        data = None
        if method == "POST":
            headers["Content-Type"] = content_type
            headers["Origin"] = self.connection["origin"]
            headers["Referer"] = self.connection["origin"] + "/"
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(self.connection["origin"] + path, data=data, headers=headers, method=method)
        try:
            with self.opener.open(req, timeout=45) as response:
                status, content_type = response.status, response.headers.get("Content-Type", "")
                raw = response.read(MAX_RESPONSE + 1)
        except urllib.error.HTTPError as error:
            if error.code in (401, 302, 303, 307, 308):
                raise ApiError("Session rejected or redirected. Repeat browser setup; request not retried.",
                               "session_expired", error.code, uncertain=method == "POST") from None
            codes = []
            try:
                codes = error_codes(json.loads(error.read(65536)))
            except (ValueError, OSError):
                pass
            raise ApiError("Tableau HTTP %s; check route, entitlement and permissions. Request not retried." % error.code,
                           "http_error", error.code, codes) from None
        except (urllib.error.URLError, OSError, TimeoutError):
            raise ApiError("Connection failed. Verify server state before repeating an action; no retry was sent.",
                           "transport_error", uncertain=method == "POST") from None
        if len(raw) > MAX_RESPONSE:
            raise ApiError("Response exceeds 64 MiB; reduce the page/sample size.", "response_limit",
                           status, uncertain=method == "POST")
        if binary:
            return raw, content_type
        if "json" not in content_type.lower():
            if "html" in content_type.lower():
                raise ApiError("Expected JSON but received a page. Check login and route.", "unexpected_response", status,
                               uncertain=method == "POST")
            return {"status": status, "content_type": content_type, "bytes": len(raw)}
        try:
            value = json.loads(raw) if raw else None
        except (ValueError, UnicodeError):
            raise ApiError("Unexpected JSON response; request was not retried.", "unexpected_response", status,
                           uncertain=method == "POST") from None
        codes = error_codes(value)
        if codes:
            raise ApiError("Tableau returned an application error inside its response.", "application_error", status, codes)
        return value

    def rpc(self, name, params):
        value = self.request("POST", "/vizportal/api/web/v1/" + name, {"method": name, "params": params})
        if not isinstance(value, dict) or "result" not in value:
            raise ApiError("Missing RPC result envelope.", "unexpected_response")
        return value["result"]

    def verify_site(self):
        result = self.rpc("getSessionInfo", {})
        site = result.get("site", {})
        if (site.get("urlName") != self.connection["site_content_url"]
                or site.get("luid") != self.connection["site_luid"]
                or str(site.get("id")) != self.connection["site_id"]):
            raise ApiError("The active session belongs to another site; capture the intended site again.", "site_mismatch")
        return result

    def read(self, method, path, body=None):
        path = path.replace("{siteLuid}", self.connection["site_luid"])
        scoped_path(self.connection, path)
        pathname = urllib.parse.urlsplit(path).path
        registry = read_registry()
        matches = []
        for route in registry["routes"]:
            pattern = "".join("[^/?]+" if re.fullmatch(r"\{[^}]+\}", part) else re.escape(part)
                              for part in re.split(r"(\{[^}]+\})", route["path"]))
            if route["method"] == method and re.fullmatch(pattern, pathname):
                matches.append(route)
        if not matches:
            raise ApiError("Route is outside the verified read registry. Use a dedicated command or verify it first.", "unsupported_route")
        if pathname.startswith("/vizportal/api/web/v1/"):
            name = pathname.rsplit("/", 1)[1]
            if not isinstance(body, dict) or set(body) != {"method", "params"} or body["method"] != name:
                raise ApiError("RPC body must contain matching method and params.")
        if pathname in ("/api/metadata/graphql", "/api/exp/metadata/graphql"):
            validate_graphql(body)
        content_type = matches[0].get("request_content_type", "application/json")
        return self.request(method, path, body, content_type=content_type)


def validate_graphql(body):
    if (not isinstance(body, dict) or set(body) - {"query", "variables", "operationName"}
            or not isinstance(body.get("query"), str)):
        raise ApiError("Expected a GraphQL query object.")
    try:
        from graphql import parse
        from graphql.language import OperationDefinitionNode, OperationType
    except ImportError:
        raise ApiError("Install the persistent runtime for GraphQL parsing.", "runtime_missing") from None
    try:
        ast = parse(body["query"])
    except Exception:
        raise ApiError("Invalid GraphQL document.") from None
    operations = [node for node in ast.definitions if isinstance(node, OperationDefinitionNode)]
    if not operations or any(node.operation != OperationType.QUERY for node in operations):
        raise ApiError("Only GraphQL queries are supported; mutations and subscriptions are excluded.")


def import_session(value, selected_site):
    selected_site = site_name(selected_site)
    fields = {"request_url", "cookie", "xsrf_token", "site_url"}
    if not isinstance(value, dict) or set(value) - fields or not fields - {"site_url"} <= set(value):
        raise ApiError("Expected request_url, cookie, xsrf_token and optional site_url on private stdin.")
    origin, content_url = site_location(value.get("site_url", DEFAULT_SITE))
    if content_url != selected_site:
        raise ApiError("--site must match the actual content URL in the selected site URL; no verification or save sent.",
                       "site_mismatch")
    url = urllib.parse.urlsplit(text(value["request_url"], "request URL", 4096))
    if (url.scheme + "://" + url.netloc != origin or url.path != "/vizportal/api/web/v1/getSessionInfo"
            or url.query or url.fragment):
        raise ApiError("Capture getSessionInfo on the intended Tableau Cloud site.")
    connection = {"origin": origin, "site_content_url": content_url,
                  "cookie": cookie_pair(value["cookie"], value["xsrf_token"]), "xsrf_token": value["xsrf_token"]}
    result = Client(connection).rpc("getSessionInfo", {})
    site = result.get("site", {})
    if site.get("urlName") != content_url:
        raise ApiError("Captured session belongs to another site; existing saved session was preserved.", "site_mismatch")
    connection.update(site_luid=site.get("luid"), site_id=str(site.get("id")))
    save_connection(validate_connection(connection))
    return {"saved": True, "storage": "native", **public_connection(connection)}


def safe_output(value, connection=None):
    """Redact auth values even when an upstream error or response echoes them."""
    if isinstance(value, dict):
        return {key: ("<redacted>" if re.search(
            r"password|secret|credential|authorization|cookie|keychain|api.?key|private.?key|encryption(?:.?data)?.?key|access.?token|refresh.?token|auth.?token|xsrf|csrf|session.?(?:token|id|key)",
            key, re.I) else safe_output(item, connection)) for key, item in value.items()}
    if isinstance(value, list):
        return [safe_output(item, connection) for item in value]
    if isinstance(value, str) and connection:
        for name in ("cookie", "xsrf_token"):
            value = value.replace(connection[name], "<redacted>")
        for item in connection["cookie"].split("; "):
            value = value.replace(item.partition("=")[2], "<redacted>")
        cookies = SimpleCookie()
        cookies.load(connection["cookie"])
        for item in cookies.values():
            value = value.replace(item.value, "<redacted>")
    return value
