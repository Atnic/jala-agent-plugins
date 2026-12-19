"""Plugin-owned local Felix deployment: one installation, pinned releases, safe lifecycle."""

from __future__ import annotations

import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import time
from typing import Any, Callable, Dict, List, Optional, Set
import urllib.error
import urllib.request
from urllib.parse import urlsplit
import zipfile

from runtime import FelixError, local_lock, state_dir

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
COMPOSE_TEMPLATE_PATH = PLUGIN_ROOT / "assets" / "docker-compose.yml"
COMPOSE_FILENAME = "docker-compose.yml"
METADATA_FILENAME = "felix-agent-deployment.json"
INSTALLATION_DIRNAME = "felix-agent"
SCHEMA_VERSION = 1
TEMPLATE_VERSION = 1
IMAGE_PLACEHOLDER = "__FELIX_IMAGE__"
DEFAULT_IMAGE_REPOSITORY = "frdinawan/felix-agent"
FELIX_REPOSITORY = "frdteknikelektro/felix-agent"
GITHUB_API = "https://api.github.com"
REGISTRY_AUTH = "https://auth.docker.io/token"
REGISTRY = "https://registry-1.docker.io"
MANIFEST_ACCEPT = (
    "application/vnd.oci.image.index.v1+json, "
    "application/vnd.docker.distribution.manifest.list.v2+json, "
    "application/vnd.oci.image.manifest.v1+json, "
    "application/vnd.docker.distribution.manifest.v2+json"
)
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
IMAGE_DEFAULT_RE = re.compile(r"\$\{FELIX_IMAGE:-([^}]+)\}")
IMAGE_REF_RE = re.compile(
    r"^(?P<repo>[^:@\s]+/[^:@\s]+)(?::(?P<tag>[A-Za-z0-9._-]+))?(?:@(?P<digest>sha256:[0-9a-f]{64}))?$"
)
RECOGNIZED_ENV_KEYS = {"FELIX_IMAGE", "FELIX_PORT", "FELIX_SETUP_PORT", "UID", "GID"}
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_HTTP_BYTES = 4 * 1024 * 1024
PLATFORMS = ("linux/amd64", "linux/arm64")


def atomic_write(path: Path, data: Any, mode: Optional[int] = None) -> None:
    path = Path(path)
    if isinstance(data, str):
        data = data.encode("utf-8")
    if mode is None:
        try:
            mode = stat.S_IMODE(path.stat().st_mode)
        except OSError:
            mode = 0o600
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".felix-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name != "nt":
            os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read_limited(path: Path) -> bytes:
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise FelixError("Local file exceeds the supported size.", path=str(path))
    return data


def env_var_value(env_path: Path, name: str) -> Optional[str]:
    env_path = Path(env_path)
    if not env_path.is_file() or env_path.is_symlink():
        return None
    try:
        text = read_limited(env_path).decode("utf-8")
    except (OSError, UnicodeError):
        return None
    pattern = re.compile(r"^\s*(?:export\s+)?" + re.escape(name) + r"\s*=\s*(.*?)\s*$")
    value = None
    for line in text.splitlines():
        match = pattern.match(line)
        if match:
            value = match.group(1)
    if value is None:
        return None
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        value = value[1:-1]
    return value or None


def env_key_names(env_path: Path) -> Set[str]:
    env_path = Path(env_path)
    if not env_path.is_file() or env_path.is_symlink():
        return set()
    try:
        text = read_limited(env_path).decode("utf-8")
    except (OSError, UnicodeError):
        return set()
    return {
        match.group(1)
        for match in re.finditer(r"(?m)^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", text)
    }


def strip_env_var(env_path: Path, name: str) -> bool:
    env_path = Path(env_path)
    text = env_path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    pattern = re.compile(r"^\s*(?:export\s+)?" + re.escape(name) + r"\s*=")
    kept = [line for line in lines if not pattern.match(line)]
    if len(kept) == len(lines):
        return False
    mode = stat.S_IMODE(env_path.stat().st_mode) if os.name != "nt" else 0o600
    atomic_write(env_path, "".join(kept), mode)
    return True


def render_compose(image: str) -> str:
    if not isinstance(image, str) or not image or re.search(r"[\s\x00-\x1f\x7f]", image):
        raise FelixError("Invalid Felix image reference.")
    template = COMPOSE_TEMPLATE_PATH.read_text(encoding="utf-8")
    if IMAGE_PLACEHOLDER not in template:
        raise FelixError("The plugin Compose template is missing its image placeholder.")
    return template.replace(IMAGE_PLACEHOLDER, image)


def normalize_compose(text: str) -> str:
    return IMAGE_DEFAULT_RE.sub("${FELIX_IMAGE:-__FELIX_IMAGE__}", text)


def compose_contract_shape(text: str) -> str:
    normalized = normalize_compose(text)
    return "\n".join(
        line.rstrip()
        for line in normalized.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    )


def compose_default_image(text: str) -> Optional[str]:
    match = IMAGE_DEFAULT_RE.search(text)
    if match and match.group(1) != IMAGE_PLACEHOLDER:
        return match.group(1)
    for line in text.splitlines():
        if line.strip().startswith("image:"):
            value = line.split("image:", 1)[1].strip().strip('"\'')
            if value and value != "${FELIX_IMAGE:-__FELIX_IMAGE__}" and "FELIX_IMAGE" not in value:
                return value
    return None


def parse_image_reference(image: Optional[str]) -> Dict[str, Optional[str]]:
    if not isinstance(image, str):
        return {"repository": None, "tag": None, "digest": None}
    match = IMAGE_REF_RE.match(image)
    if not match:
        return {"repository": None, "tag": None, "digest": None}
    return {
        "repository": match.group("repo"),
        "tag": match.group("tag"),
        "digest": match.group("digest"),
    }


def is_pinned_image(image: str) -> bool:
    return isinstance(image, str) and bool(re.search(r"@sha256:[0-9a-f]{64}$", image))


def validate_digest(value: Any, label: str = "digest") -> str:
    if not isinstance(value, str) or not DIGEST_RE.fullmatch(value):
        raise FelixError("Invalid Felix image digest; expected sha256 followed by 64 hex characters.", field=label)
    return value


def validate_version(value: Any) -> str:
    if not isinstance(value, str) or not VERSION_RE.fullmatch(value):
        raise FelixError("Felix version must have the form MAJOR.MINOR.PATCH.")
    return value


class HttpClient:
    """Small, bounded HTTP client for public release and registry metadata."""

    def __init__(self, timeout: float = 30, max_bytes: int = MAX_HTTP_BYTES):
        self.timeout = timeout
        self.max_bytes = max_bytes

    def request(self, url: str, headers: Optional[Dict[str, str]] = None, method: str = "GET"):
        request_headers = {"User-Agent": "jala-felix-agent-plugin"}
        if headers:
            request_headers.update(headers)
        request = urllib.request.Request(url, headers=request_headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read(self.max_bytes + 1)
                if len(body) > self.max_bytes:
                    raise FelixError("Felix release metadata response is too large.")
                return response.status, dict(response.headers), body
        except urllib.error.HTTPError as error:
            raise FelixError(
                "Felix release or registry service returned HTTP " + str(error.code) + ".",
                status=error.code,
                service=_service_label(url),
            ) from None
        except (urllib.error.URLError, OSError, TimeoutError):
            raise FelixError(
                "Could not reach Felix release or registry service. Check network access and retry.",
                service=_service_label(url),
            ) from None


def _service_label(url: str) -> str:
    parsed = urlsplit(url)
    return parsed.netloc


def _json_bytes(body: bytes, label: str) -> Any:
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeError, ValueError):
        raise FelixError("Felix release metadata is not valid JSON.", source=label) from None


def _header(headers: Dict[str, Any], name: str) -> Optional[str]:
    wanted = name.lower()
    for key, value in (headers or {}).items():
        if str(key).lower() == wanted:
            return str(value)
    return None


class ReleaseResolver:
    """Resolve a stable Felix release and verify its immutable multi-arch digest."""

    def __init__(self, http: Optional[HttpClient] = None, *, repository: str = FELIX_REPOSITORY,
                 image_repository: str = DEFAULT_IMAGE_REPOSITORY):
        self.http = http or HttpClient()
        self.repository = repository
        self.image_repository = image_repository

    def _get_json(self, url: str, headers: Optional[Dict[str, str]] = None, label: str = "Felix release metadata"):
        status, _response_headers, body = self.http.request(url, headers)
        if status != 200:
            raise FelixError("Felix release metadata request failed.", status=status)
        return _json_bytes(body, label)

    def _release(self, version: Optional[str]) -> Dict[str, Any]:
        if version is None:
            url = f"{GITHUB_API}/repos/{self.repository}/releases/latest"
        else:
            url = f"{GITHUB_API}/repos/{self.repository}/releases/tags/v{version}"
        headers = {"Accept": "application/vnd.github+json"}
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
        try:
            release = self._get_json(url, headers, "GitHub release")
        except FelixError as error:
            if error.details.get("status") == 404:
                if version is not None:
                    raise FelixError("Felix release " + version + " was not found.", version=version,
                                     status=404) from None
                raise FelixError("No published stable Felix release was found.", status=404) from None
            raise
        if not isinstance(release, dict):
            raise FelixError("Felix release metadata must be an object.")
        if release.get("draft") or release.get("prerelease"):
            raise FelixError("Refusing a draft or prerelease Felix release; select a stable release.")
        return release

    def _manifest(self, release: Dict[str, Any], expected_version: Optional[str]) -> Dict[str, Any]:
        assets = release.get("assets")
        if not isinstance(assets, list):
            raise FelixError("Felix release has no evidence assets.")
        asset = next((item for item in assets
                      if isinstance(item, dict) and item.get("name") == "candidate-manifest.json"), None)
        if asset is None or not isinstance(asset.get("browser_download_url"), str):
            raise FelixError("Felix release is missing candidate-manifest.json release evidence.")
        manifest = self._get_json(asset["browser_download_url"], {"Accept": "application/json"},
                                  "candidate manifest")
        if not isinstance(manifest, dict):
            raise FelixError("Felix candidate manifest must be an object.")
        version = manifest.get("version")
        try:
            validate_version(version)
        except FelixError:
            raise FelixError("Felix candidate manifest has an invalid version.") from None
        if expected_version is not None and version != expected_version:
            raise FelixError("Felix release tag and candidate manifest version do not match.",
                             expected=expected_version, actual=version)
        tag_name = release.get("tag_name")
        if tag_name is not None and tag_name != "v" + version:
            raise FelixError("Felix release tag does not match the candidate manifest.",
                             tag=tag_name, version=version)
        digest = validate_digest(manifest.get("digest"), "manifest.digest")
        if manifest.get("image") != self.image_repository:
            raise FelixError("Felix candidate manifest names an unexpected image repository.")
        platforms = manifest.get("platforms")
        if not isinstance(platforms, dict):
            raise FelixError("Felix candidate manifest has no platform digests.")
        normalized_platforms = {}
        for platform in PLATFORMS:
            normalized_platforms[platform] = validate_digest(platforms.get(platform), "platforms." + platform)
        return {
            "version": version,
            "digest": digest,
            "image": self.image_reference(version, digest),
            "platforms": normalized_platforms,
            "release_url": f"https://github.com/{self.repository}/releases/tag/v{version}",
        }

    def image_reference(self, version: Optional[str], digest: str) -> str:
        if version:
            return f"{self.image_repository}:{version}@{digest}"
        return f"{self.image_repository}@{digest}"

    def _registry_token(self) -> str:
        url = f"{REGISTRY_AUTH}?service=registry.docker.io&scope=repository:{self.image_repository}:pull"
        status, _headers, body = self.http.request(url, {"Accept": "application/json"})
        if status != 200:
            raise FelixError("Could not authenticate to the container registry for verification.", status=status)
        payload = _json_bytes(body, "registry token")
        token = payload.get("token") or payload.get("access_token") if isinstance(payload, dict) else None
        if not isinstance(token, str) or not token:
            raise FelixError("Container registry did not return a verification token.")
        return token

    def _verify_registry(self, digest: str, *, version: Optional[str],
                         expected_platforms: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        token = self._registry_token()
        reference = version if version is not None else digest
        url = f"{REGISTRY}/v2/{self.image_repository}/manifests/{reference}"
        status, headers, body = self.http.request(url, {
            "Authorization": "Bearer " + token,
            "Accept": MANIFEST_ACCEPT,
        })
        if status != 200:
            if version is not None:
                raise FelixError("Published Felix image tag could not be verified in the registry.",
                                 version=version)
            raise FelixError("Selected Felix image digest was not found in the registry.")
        computed = "sha256:" + hashlib.sha256(body).hexdigest()
        header_digest = _header(headers, "Docker-Content-Digest")
        if computed != digest or (header_digest is not None and header_digest.lower() != digest):
            raise FelixError("Registry digest does not match the published Felix release digest.",
                             expected=digest, actual=computed)
        manifest = _json_bytes(body, "registry manifest")
        if not isinstance(manifest, dict) or not isinstance(manifest.get("manifests"), list):
            raise FelixError("Felix release image is not a multi-architecture OCI image index.")
        platforms = {}
        for entry in manifest["manifests"]:
            if not isinstance(entry, dict):
                continue
            platform = entry.get("platform")
            if not isinstance(platform, dict):
                continue
            key = f"{platform.get('os')}/{platform.get('architecture')}"
            if key in PLATFORMS and isinstance(entry.get("digest"), str):
                platforms[key] = entry["digest"]
        if any(platform not in platforms for platform in PLATFORMS):
            raise FelixError("Felix release image is missing a supported architecture digest.")
        if expected_platforms is not None:
            for platform in PLATFORMS:
                if platforms.get(platform) != expected_platforms.get(platform):
                    raise FelixError("Registry platform digest does not match the published candidate manifest.",
                                     platform=platform)
        return platforms

    def _public_tags(self) -> List[Dict[str, Any]]:
        url = (f"https://hub.docker.com/v2/repositories/{self.image_repository}/tags"
               "?page_size=100&ordering=last_updated")
        tags = []
        for _page in range(5):
            payload = self._get_json(url, {"Accept": "application/json"}, "Docker Hub tags")
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                raise FelixError("Docker Hub returned invalid tag metadata.")
            for entry in payload["results"]:
                if not isinstance(entry, dict):
                    continue
                name = entry.get("name")
                if not isinstance(name, str) or not VERSION_RE.fullmatch(name):
                    continue
                digest = entry.get("digest")
                try:
                    validate_digest(digest)
                except FelixError:
                    continue
                platforms = {}
                for image in entry.get("images") or []:
                    if not isinstance(image, dict):
                        continue
                    architecture = image.get("architecture")
                    image_digest = image.get("digest")
                    if architecture in {"amd64", "arm64"} and isinstance(image_digest, str):
                        platforms["linux/" + architecture] = image_digest
                if all(platform in platforms for platform in PLATFORMS):
                    tags.append({"version": name, "digest": digest, "platforms": platforms})
            next_url = payload.get("next")
            if not isinstance(next_url, str) or not next_url:
                break
            url = next_url
        return tags

    def _resolve_from_docker_hub(self, version: Optional[str]) -> Dict[str, Any]:
        tags = self._public_tags()
        if version is not None:
            selected = next((item for item in tags if item["version"] == version), None)
            if selected is None:
                raise FelixError("Felix release " + version + " was not found.", version=version)
        else:
            if not tags:
                raise FelixError("No published stable Felix release was found.")
            selected = max(tags, key=lambda item: tuple(int(part) for part in item["version"].split(".")))
        version = selected["version"]
        digest = selected["digest"]
        platforms = selected["platforms"]
        for platform in PLATFORMS:
            validate_digest(platforms.get(platform), "platforms." + platform)
        self._verify_registry(digest, version=version, expected_platforms=platforms)
        return {
            "version": version,
            "digest": digest,
            "image": self.image_reference(version, digest),
            "platforms": {platform: platforms[platform] for platform in PLATFORMS},
            "release_url": f"https://github.com/{self.repository}/releases/tag/v{version}",
        }

    def resolve(self, *, version: Optional[str] = None, digest: Optional[str] = None) -> Dict[str, Any]:
        if version is not None:
            validate_version(version)
        if digest is not None:
            validate_digest(digest)
        if version is not None:
            try:
                release = self._release(version)
                result = self._manifest(release, version)
            except FelixError as error:
                if error.details.get("status") in {401, 403, 404}:
                    result = self._resolve_from_docker_hub(version)
                    if digest is not None and digest != result["digest"]:
                        raise FelixError("Selected digest does not match the published Felix release.",
                                         version=version, digest=digest) from None
                    return result
                raise
            if digest is not None and digest != result["digest"]:
                raise FelixError("Selected digest does not match the published Felix release.",
                                 version=version, digest=digest)
            selected_digest = digest or result["digest"]
            self._verify_registry(selected_digest, version=version, expected_platforms=result["platforms"])
            result["digest"] = selected_digest
            result["image"] = self.image_reference(version, selected_digest)
            return result
        if digest is not None:
            platforms = self._verify_registry(digest, version=None)
            return {
                "version": None,
                "digest": digest,
                "image": self.image_reference(None, digest),
                "platforms": platforms,
                "release_url": None,
            }
        try:
            release = self._release(None)
            result = self._manifest(release, None)
        except FelixError as error:
            if error.details.get("status") in {401, 403, 404}:
                return self._resolve_from_docker_hub(None)
            raise
        self._verify_registry(result["digest"], version=result["version"], expected_platforms=result["platforms"])
        return result


def _metadata_from_image(image: str) -> Dict[str, Any]:
    parsed = parse_image_reference(image)
    tag = parsed.get("tag")
    digest = parsed.get("digest")
    return {
        "schema_version": SCHEMA_VERSION,
        "template_version": TEMPLATE_VERSION,
        "felix_version": tag if tag and VERSION_RE.fullmatch(tag) else None,
        "digest": digest,
        "image": image,
        "platforms": {},
        "recognized_overrides": [],
    }


def validate_metadata(value: Any) -> Dict[str, Any]:
    if not isinstance(value, dict):
        raise FelixError("Local deployment metadata must be an object.")
    if value.get("schema_version") != SCHEMA_VERSION:
        raise FelixError("Unsupported local deployment metadata schema version.")
    if value.get("template_version") != TEMPLATE_VERSION:
        raise FelixError("Local deployment metadata was written for another Compose template version.")
    image = value.get("image")
    if not isinstance(image, str) or not image or re.search(r"[\s\x00-\x1f\x7f]", image):
        raise FelixError("Local deployment metadata has an invalid image reference.")
    digest = value.get("digest")
    if digest is not None:
        validate_digest(digest, "metadata.digest")
    version = value.get("felix_version")
    if version is not None:
        validate_version(version)
    platforms = value.get("platforms", {})
    if not isinstance(platforms, dict):
        raise FelixError("Local deployment metadata has invalid platform digests.")
    for platform, platform_digest in platforms.items():
        if platform not in PLATFORMS:
            raise FelixError("Local deployment metadata lists an unsupported platform.")
        validate_digest(platform_digest, "metadata.platforms")
    overrides = value.get("recognized_overrides", [])
    if not isinstance(overrides, list) or not all(isinstance(item, str) for item in overrides):
        raise FelixError("Local deployment metadata has invalid override names.")
    return value


def metadata_for_path(path: Path) -> Dict[str, Any]:
    path = Path(path)
    metadata_path = path / METADATA_FILENAME
    if metadata_path.is_file() and not metadata_path.is_symlink():
        try:
            value = json.loads(read_limited(metadata_path).decode("utf-8"))
        except (OSError, UnicodeError, ValueError):
            raise FelixError("Local deployment metadata is invalid or damaged.") from None
        return validate_metadata(value)
    compose_path = path / COMPOSE_FILENAME
    if compose_path.is_file() and not compose_path.is_symlink():
        image = compose_default_image(read_limited(compose_path).decode("utf-8"))
        if image:
            return _metadata_from_image(image)
    raise FelixError("Deployment metadata is missing and the existing Compose image could not be read.")


def backup_path_for(installation: Path, backup_root: Optional[Path] = None) -> Path:
    root = Path(installation).expanduser().resolve()
    dest = Path(backup_root if backup_root is not None else Path.home() / ".felix-agent-backups").expanduser().resolve()
    if dest == root or root in dest.parents:
        raise FelixError("Backup directory must be outside the installation.")
    key = hashlib.sha256(os.fsencode(str(root))).hexdigest()[:16]
    return dest / ("felix-" + key + ".zip")


def create_backup(installation: Path, *, backup_root: Optional[Path] = None,
                  metadata: Optional[Dict[str, Any]] = None) -> Path:
    root = Path(installation).expanduser().resolve(strict=True)
    env = root / ".env"
    if not env.is_file() or env.is_symlink():
        raise FelixError("A regular .env file is required before backup.")
    if metadata is None:
        metadata = metadata_for_path(root)
    metadata = validate_metadata(metadata)
    metadata_bytes = (json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    target = backup_path_for(root, backup_root)
    dest = target.parent
    dest.mkdir(parents=True, exist_ok=True, mode=0o700)
    if os.name != "nt":
        os.chmod(dest, 0o700)
    env_bytes = read_limited(env)
    entries = {".env": env_bytes, METADATA_FILENAME: metadata_bytes}
    sums = ["%s  %s" % (hashlib.sha256(data).hexdigest(), name)
            for name, data in sorted(entries.items())]
    entries["SHA256SUMS"] = ("\n".join(sums) + "\n").encode("utf-8")
    fd, temporary = tempfile.mkstemp(prefix=".felix-", suffix=".tmp", dir=dest)
    os.close(fd)
    try:
        with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as archive:
            for name, data in entries.items():
                archive.writestr(name, data)
        with zipfile.ZipFile(temporary) as archive:
            if archive.testzip() is not None:
                raise FelixError("Backup archive failed its integrity check.")
            for name, data in entries.items():
                if archive.read(name) != data:
                    raise FelixError("Backup archive contents do not match the installation.")
        os.replace(temporary, target)
        return target
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read_backup(path: Path):
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise FelixError("Backup archive is missing.", backup=str(path))
    try:
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise FelixError("Backup archive failed its integrity check.", backup=str(path))
            names = set(archive.namelist())
            if ".env" not in names or METADATA_FILENAME not in names:
                raise FelixError("Backup archive does not contain the deployment .env and metadata.", backup=str(path))
            sums = archive.read("SHA256SUMS").decode("utf-8")
            expected = {}
            for line in sums.splitlines():
                digest, name = line.split("  ", 1)
                expected[name] = digest
            for name in (".env", METADATA_FILENAME):
                data = archive.read(name)
                if hashlib.sha256(data).hexdigest() != expected.get(name):
                    raise FelixError("Backup archive checksum mismatch.", backup=str(path))
            env_bytes = archive.read(".env")
            metadata = validate_metadata(json.loads(archive.read(METADATA_FILENAME).decode("utf-8")))
            return env_bytes, metadata
    except zipfile.BadZipFile:
        raise FelixError("Backup archive is not a valid zip file.", backup=str(path)) from None
    except (UnicodeError, ValueError, KeyError, OSError):
        raise FelixError("Backup archive is damaged or unreadable.", backup=str(path)) from None


class CommandRunner:
    """Async-free subprocess seam with redaction-friendly errors."""

    def run(self, argv: List[str], *, cwd: Optional[Path] = None, env: Optional[Dict[str, str]] = None,
            check: bool = True, timeout: float = 120):
        try:
            result = subprocess.run(
                argv, cwd=str(cwd) if cwd is not None else None, env=env,
                text=True, capture_output=True, timeout=timeout,
            )
        except FileNotFoundError:
            raise FelixError("Required command was not found: " + argv[0] + ". Install Docker with Compose v2.") from None
        except subprocess.TimeoutExpired:
            raise FelixError("Docker command timed out.", command=" ".join(argv[:4])) from None
        if check and result.returncode != 0:
            output = ((result.stderr or "") + "\n" + (result.stdout or "")).strip()
            raise FelixError("Docker command failed.", command=" ".join(argv[:4]),
                             exit_code=result.returncode, output=output[-2000:])
        return result


def _secret_redactor(values: List[str], text: str) -> str:
    result = text
    for value in sorted(set(values), key=len, reverse=True):
        if value and len(value) >= 3:
            result = result.replace(value, "[REDACTED]")
    result = re.sub(r"(#session=)[^\s\"'<>]+", r"\1[REDACTED]", result)
    return result


class LocalDeployment:
    """Manage the one plugin-owned local Felix installation at the standard path."""

    def __init__(self, *, home: Optional[Path] = None, runner=None, resolver=None,
                 backup_root: Optional[Path] = None, env: Optional[Dict[str, str]] = None,
                 state_home: Optional[Path] = None, probe: Optional[Callable[[int], bool]] = None,
                 health_timeout: float = 15.0, sleep: Optional[Callable[[float], None]] = None,
                 monotonic: Optional[Callable[[], float]] = None):
        self.home = Path(home).expanduser() if home is not None else Path.home()
        self.path = self.home / INSTALLATION_DIRNAME
        self.runner = runner or CommandRunner()
        self.resolver = resolver or ReleaseResolver()
        self.backup_root = Path(backup_root) if backup_root is not None else self.home / ".felix-agent-backups"
        self.env = dict(os.environ if env is None else env)
        self.state_home = Path(state_home) if state_home is not None else state_dir()
        self.probe = probe or self._default_probe
        self.health_timeout = health_timeout
        self.sleep = sleep or time.sleep
        self.monotonic = monotonic or time.monotonic

    def _lock(self):
        return local_lock(self.state_home, "local-deployment")

    def _docker_env(self) -> Dict[str, str]:
        env = dict(self.env)
        if os.name != "nt":
            env.setdefault("UID", str(os.getuid()))
            env.setdefault("GID", str(os.getgid()))
        return env

    def _run(self, argv: List[str], *, cwd: Optional[Path] = None, check: bool = True):
        try:
            result = self.runner.run(argv, cwd=cwd, env=self._docker_env(), check=check)
            if check and result.returncode != 0:
                output = ((result.stderr or "") + "\n" + (result.stdout or "")).strip()
                raise FelixError("Docker command failed.", command=" ".join(argv[:4]),
                                 exit_code=result.returncode, output=output[-2000:])
            return result
        except FelixError as error:
            if "output" in error.details:
                error.details["output"] = self._redact(str(error.details["output"]))
            raise

    def _redact(self, text: str) -> str:
        values = []
        env_path = self.path / ".env"
        if env_path.is_file() and not env_path.is_symlink():
            try:
                content = read_limited(env_path).decode("utf-8")
                for line in content.splitlines():
                    match = re.match(r"^\s*(?:export\s+)?[A-Za-z_][A-Za-z0-9_]*\s*=\s*(.*?)\s*$", line)
                    if match:
                        value = match.group(1)
                        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
                            value = value[1:-1]
                        if value:
                            values.append(value)
            except (OSError, UnicodeError):
                pass
        for key in ("FELIX_IMAGE",):
            value = self.env.get(key)
            if value:
                values.append(value)
        return _secret_redactor(values, text)

    def _compose_at(self, path: Path, *args: str, check: bool = True):
        compose = Path(path) / COMPOSE_FILENAME
        if not compose.is_file():
            raise FelixError("Local deployment Compose file is missing.", installation=str(path))
        argv = ["docker", "compose", "--project-directory", str(path), "-f", str(compose), *args]
        return self._run(argv, cwd=Path(path), check=check)

    def _compose(self, *args: str, check: bool = True):
        return self._compose_at(self.path, *args, check=check)

    @staticmethod
    def _default_probe(port: int) -> bool:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=2) as response:
                return response.status == 200
        except (urllib.error.URLError, OSError, TimeoutError):
            return False

    def _inspect_at(self, path: Path) -> Dict[str, Any]:
        path = Path(path)
        base = {"path": str(path), "exists": path.exists()}
        if not path.exists():
            return {**base, "state": "absent"}
        if path.is_symlink() or not path.is_dir():
            return {**base, "state": "conflict", "reason": "Installation path is not a regular directory."}
        metadata_path = path / METADATA_FILENAME
        if metadata_path.exists():
            if not metadata_path.is_file() or metadata_path.is_symlink():
                return {**base, "state": "invalid", "reason": "Deployment metadata is not a regular file."}
            try:
                metadata = validate_metadata(json.loads(read_limited(metadata_path).decode("utf-8")))
            except (OSError, UnicodeError, ValueError, FelixError) as error:
                return {**base, "state": "invalid", "reason": str(error)}
            compose_path = path / COMPOSE_FILENAME
            if not compose_path.is_file() or compose_path.is_symlink():
                return {**base, "state": "invalid", "reason": "Plugin deployment metadata exists without a regular docker-compose.yml."}
            actual = read_limited(compose_path).decode("utf-8")
            expected = COMPOSE_TEMPLATE_PATH.read_text(encoding="utf-8")
            if compose_contract_shape(actual) != compose_contract_shape(expected):
                diff = "\n".join(difflib.unified_diff(
                    compose_contract_shape(expected).splitlines(),
                    compose_contract_shape(actual).splitlines(),
                    fromfile="plugin-template", tofile=str(compose_path), lineterm="",
                ))
                return {**base, "state": "drifted", "ownership": "plugin", "metadata": metadata,
                        "image": metadata["image"], "version": metadata.get("felix_version"),
                        "digest": metadata.get("digest"), "diff": diff[:4000]}
            return {**base, "state": "plugin", "ownership": "plugin", "metadata": metadata,
                    "image": metadata["image"], "version": metadata.get("felix_version"),
                    "digest": metadata.get("digest")}
        compose_path = path / COMPOSE_FILENAME
        if compose_path.exists():
            if not compose_path.is_file() or compose_path.is_symlink():
                return {**base, "state": "conflict", "reason": "docker-compose.yml is not a regular file."}
            actual = read_limited(compose_path).decode("utf-8")
            expected = COMPOSE_TEMPLATE_PATH.read_text(encoding="utf-8")
            if compose_contract_shape(actual) == compose_contract_shape(expected):
                image = compose_default_image(actual)
                parsed = parse_image_reference(image)
                return {**base, "state": "starter", "ownership": "starter", "image": image,
                        "version": parsed.get("tag") if parsed.get("tag") and VERSION_RE.fullmatch(parsed["tag"]) else None,
                        "digest": parsed.get("digest")}
            diff = "\n".join(difflib.unified_diff(
                compose_contract_shape(expected).splitlines(),
                compose_contract_shape(actual).splitlines(),
                fromfile="plugin-template", tofile=str(compose_path), lineterm="",
            ))
            return {**base, "state": "drifted", "ownership": "starter",
                    "image": compose_default_image(actual), "diff": diff[:4000]}
        entries = [item.name for item in path.iterdir() if item.name != ".DS_Store"]
        if entries:
            return {**base, "state": "conflict", "reason": "Installation path exists with unrecognized files."}
        return {**base, "state": "absent"}

    def inspect(self, path: Optional[Path] = None) -> Dict[str, Any]:
        return self._inspect_at(self.path if path is None else Path(path))

    def _effective_override(self, path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
        path = self.path if path is None else Path(path)
        env_value = self.env.get("FELIX_IMAGE")
        source = "environment"
        if not env_value:
            env_value = env_var_value(path / ".env", "FELIX_IMAGE")
            source = ".env"
        if not env_value:
            return None
        env_value = env_value.strip()
        if not env_value or re.search(r"[\s\x00-\x1f\x7f]", env_value):
            raise FelixError("The FELIX_IMAGE override is not a valid image reference.", source=source)
        return {"source": source, "image": env_value, "pinned": is_pinned_image(env_value)}

    def _metadata_for_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        if state.get("metadata"):
            return state["metadata"]
        image = state.get("image") or compose_default_image(
            read_limited(Path(state["path"]) / COMPOSE_FILENAME).decode("utf-8")
        )
        if not image:
            raise FelixError("Could not determine the existing deployment image from its Compose file.")
        return _metadata_from_image(image)

    def _recognized_overrides(self, path: Path) -> List[str]:
        keys = env_key_names(path / ".env")
        for key in RECOGNIZED_ENV_KEYS:
            if self.env.get(key):
                keys.add(key)
        return sorted(keys & RECOGNIZED_ENV_KEYS)

    def _make_metadata(self, path: Path, release: Dict[str, Any]) -> Dict[str, Any]:
        return validate_metadata({
            "schema_version": SCHEMA_VERSION,
            "template_version": TEMPLATE_VERSION,
            "felix_version": release.get("version"),
            "digest": release.get("digest"),
            "image": release["image"],
            "platforms": release.get("platforms") or {},
            "recognized_overrides": self._recognized_overrides(path),
        })

    def _snapshot(self) -> Dict[str, Any]:
        snapshot = {"path_existed": self.path.exists()}
        for key, filename in (("compose", COMPOSE_FILENAME), ("metadata", METADATA_FILENAME), ("env", ".env")):
            path = self.path / filename
            if path.is_file() and not path.is_symlink():
                snapshot[key] = {
                    "exists": True,
                    "bytes": path.read_bytes(),
                    "mode": stat.S_IMODE(path.stat().st_mode) if os.name != "nt" else 0o600,
                }
            else:
                snapshot[key] = {"exists": False}
        return snapshot

    def _restore(self, snapshot: Dict[str, Any]) -> None:
        for key, filename in (("env", ".env"), ("compose", COMPOSE_FILENAME), ("metadata", METADATA_FILENAME)):
            info = snapshot[key]
            path = self.path / filename
            if info["exists"]:
                atomic_write(path, info["bytes"], info.get("mode", 0o600))
            else:
                path.unlink(missing_ok=True)
        if not snapshot.get("path_existed", True) and self.path.exists():
            shutil.rmtree(self.path, ignore_errors=True)

    def _conflicting_projects(self, exclude: Optional[Set[Path]] = None) -> List[str]:
        allowed = {self.path.expanduser().resolve()}
        if exclude:
            allowed.update(Path(item).expanduser().resolve() for item in exclude)
        try:
            result = self._run([
                "docker", "ps", "--filter", "status=running",
                "--filter", "label=com.docker.compose.service=felix",
                "--format", '{{.Label "com.docker.compose.project.working_dir"}}',
            ], check=False)
        except FelixError:
            raise
        if result.returncode != 0:
            raise FelixError("Docker is unavailable. Start Docker Desktop or Docker Engine with Compose v2 and retry.")
        conflicts = []
        for line in (result.stdout or "").splitlines():
            value = line.strip()
            if not value:
                continue
            try:
                resolved = Path(value).expanduser().resolve()
            except OSError:
                resolved = Path(value)
            if resolved not in allowed:
                conflicts.append(str(resolved))
        return sorted(set(conflicts))

    def _assert_no_conflicts(self, exclude: Optional[Set[Path]] = None) -> None:
        conflicts = self._conflicting_projects(exclude=exclude)
        if conflicts:
            raise FelixError(
                "Another local Felix deployment is already running. The plugin manages only one local deployment.",
                conflicting_projects=conflicts,
            )

    def _running_services_at(self, path: Optional[Path] = None) -> Set[str]:
        path = self.path if path is None else Path(path)
        result = self._compose_at(path, "ps", "--status", "running", "--services", check=False)
        if result.returncode != 0:
            raise FelixError("Could not inspect running Felix services.", installation=str(path))
        return {line.strip() for line in (result.stdout or "").splitlines() if line.strip()}

    def _port_at(self, path: Optional[Path] = None) -> Optional[int]:
        path = self.path if path is None else Path(path)
        result = self._compose_at(path, "port", "felix", "3000", check=False)
        if result.returncode != 0:
            return None
        for line in (result.stdout or "").splitlines():
            match = re.search(r":([0-9]{1,5})\s*$", line.strip())
            if match:
                return int(match.group(1))
        return None

    def _running_image_at(self, path: Optional[Path] = None) -> Optional[str]:
        path = self.path if path is None else Path(path)
        result = self._compose_at(path, "ps", "-q", "felix", check=False)
        if result.returncode != 0:
            return None
        container_id = next((line.strip() for line in (result.stdout or "").splitlines() if line.strip()), None)
        if not container_id:
            return None
        inspected = self._run(["docker", "inspect", "--format", "{{.Config.Image}}", container_id], check=False)
        if inspected.returncode != 0:
            return None
        value = (inspected.stdout or "").strip()
        return value or None

    def _wait_health_at(self, path: Optional[Path] = None) -> Dict[str, Any]:
        path = self.path if path is None else Path(path)
        port = self._port_at(path)
        if port is None:
            return {"status": "not_running", "port": None}
        deadline = self.monotonic() + max(0.0, float(self.health_timeout))
        while True:
            if self.probe(port):
                return {"status": "ok", "port": port}
            if self.monotonic() >= deadline:
                return {"status": "unreachable", "port": port}
            self.sleep(0.5)

    def status(self) -> Dict[str, Any]:
        state = self.inspect()
        if state.get("state") == "absent":
            return {"installation": str(self.path), "exists": False, "state": "absent"}
        result = {
            "installation": str(self.path),
            "exists": True,
            "state": state.get("state"),
            "ownership": state.get("ownership"),
            "workspace": str(self.path / "workspace"),
            "workspace_exists": (self.path / "workspace").is_dir(),
            "env_present": (self.path / ".env").is_file() and not (self.path / ".env").is_symlink(),
        }
        if state.get("metadata"):
            result.update({
                "template_version": state["metadata"].get("template_version"),
                "felix_version": state["metadata"].get("felix_version"),
                "digest": state["metadata"].get("digest"),
                "image": state["metadata"].get("image"),
                "recognized_overrides": state["metadata"].get("recognized_overrides", []),
            })
        elif state.get("state") in {"starter", "drifted"}:
            result.update({"felix_version": state.get("version"), "digest": state.get("digest"),
                           "image": state.get("image")})
        elif state.get("reason"):
            result["reason"] = state.get("reason")
        if state.get("state") == "drifted":
            result["diff"] = state.get("diff")
        try:
            override = self._effective_override()
        except FelixError as error:
            override = None
            result["override_error"] = str(error)
        if override:
            result["override"] = override
            result["effective_image"] = override["image"]
        else:
            result["override"] = None
            result["effective_image"] = result.get("image")
        if result.get("state") in {"plugin", "starter", "drifted"}:
            try:
                running = self._running_services_at()
                result["running_services"] = sorted(running)
                if "felix" in running:
                    port = self._port_at()
                    result["port"] = port
                    result["health"] = "ok" if port is not None and self.probe(port) else "unreachable"
                else:
                    result["port"] = None
                    result["health"] = "not_running"
            except FelixError as error:
                result["docker_error"] = str(error)
            try:
                conflicts = self._conflicting_projects()
                if conflicts:
                    result["conflicting_projects"] = conflicts
            except FelixError:
                pass
        return result

    def setup(self, *, version: Optional[str] = None, digest: Optional[str] = None,
              accept_drift: bool = False) -> Dict[str, Any]:
        with self._lock():
            self._assert_no_conflicts()
            state = self.inspect()
            kind = state.get("state")
            if kind == "plugin":
                raise FelixError("A local Felix deployment already exists at " + str(self.path) +
                                 ". Use local status or local upgrade.")
            if kind in {"conflict", "invalid"}:
                raise FelixError("Cannot create the local deployment because the standard path is in use.",
                                 installation=str(self.path), reason=state.get("reason"))
            if (self.path / ".env").exists() and kind in {"starter", "drifted"}:
                raise FelixError("An existing configured Felix deployment was found at " + str(self.path) +
                                 ". Use local upgrade instead of setup.")
            if kind == "drifted" and not accept_drift:
                raise FelixError("Existing files differ from the plugin Compose template. Review the differences; "
                                 "rerun with --accept-drift to adopt and replace the Compose file.",
                                 installation=str(self.path), diff=state.get("diff"), requires_approval=True)
            release = self.resolver.resolve(version=version, digest=digest)
            snapshot = self._snapshot()
            try:
                self.path.mkdir(parents=True, exist_ok=True)
                (self.path / "workspace").mkdir(exist_ok=True)
                atomic_write(self.path / COMPOSE_FILENAME, render_compose(release["image"]), 0o644)
                atomic_write(self.path / METADATA_FILENAME,
                             json.dumps(self._make_metadata(self.path, release), ensure_ascii=False,
                                        indent=2, sort_keys=True) + "\n", 0o600)
                self._compose("--profile", "setup", "pull")
            except FelixError as error:
                try:
                    self._compose("stop", check=False)
                except FelixError:
                    pass
                self._restore(snapshot)
                raise FelixError("Could not prepare the local Felix deployment: " + str(error),
                                 backup=None, restored=True, **error.details) from None
            return {
                "installation": str(self.path),
                "created": kind == "absent",
                "adopted": kind in {"starter", "drifted"},
                "ownership": "plugin",
                "felix_version": release.get("version"),
                "digest": release.get("digest"),
                "image": release["image"],
                "workspace": str(self.path / "workspace"),
                "override": self._effective_override(),
                "pull": "completed",
            }

    def _apply_and_verify(self, path: Path, release: Dict[str, Any],
                          override_file_clear: bool = False) -> Dict[str, Any]:
        if override_file_clear:
            strip_env_var(path / ".env", "FELIX_IMAGE")
        atomic_write(path / COMPOSE_FILENAME, render_compose(release["image"]), 0o644)
        metadata = self._make_metadata(path, release)
        atomic_write(path / METADATA_FILENAME,
                     json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n", 0o600)
        self._compose_at(path, "--profile", "setup", "pull")
        self._compose_at(path, "up", "-d", "--wait")
        health = self._wait_health_at(path)
        if health.get("status") != "ok":
            raise FelixError("Felix health check did not pass after deployment.", health=health)
        observed = self._running_image_at(path)
        expected = release.get("image")
        digest = release.get("digest")
        if not observed or not _image_matches(observed, expected, digest):
            raise FelixError("The running Felix image does not match the selected release digest.",
                             observed_image=observed, expected_digest=digest)
        return {"health": health, "running_image": observed, "metadata": metadata}

    def start(self) -> Dict[str, Any]:
        with self._lock():
            state = self.inspect()
            kind = state.get("state")
            if kind == "absent":
                raise FelixError("No local Felix deployment exists. Run local setup first.")
            if kind != "plugin":
                raise FelixError("The local deployment is not ready to start. Resolve the reported state first.",
                                 installation=str(self.path), state=kind, reason=state.get("reason"),
                                 diff=state.get("diff"))
            env_path = self.path / ".env"
            if not env_path.is_file() or env_path.is_symlink():
                raise FelixError("A regular .env file is required. Finish Felix Setup first.")
            self._assert_no_conflicts()
            metadata = state["metadata"]
            expected_image = metadata["image"]
            expected_digest = metadata.get("digest")
            override = self._effective_override()
            if override:
                expected_image = override["image"]
                parsed = parse_image_reference(override["image"])
                expected_digest = parsed.get("digest") if override["pinned"] else None
            self._compose("up", "-d", "--wait")
            health = self._wait_health_at(self.path)
            observed = self._running_image_at(self.path)
            if health.get("status") != "ok" or not observed or not _image_matches(observed, expected_image, expected_digest):
                try:
                    self._compose("stop", check=False)
                except FelixError:
                    pass
                raise FelixError("Felix did not become healthy with the expected image.",
                                 health=health, observed_image=observed, expected_digest=expected_digest)
            return {
                "installation": str(self.path),
                "felix_version": metadata.get("felix_version"),
                "digest": expected_digest,
                "image": expected_image,
                "health": health,
                "running_image": observed,
                "workspace": str(self.path / "workspace"),
            }

    def upgrade(self, *, version: Optional[str] = None, digest: Optional[str] = None,
                accept_drift: bool = False) -> Dict[str, Any]:
        with self._lock():
            state = self.inspect()
            kind = state.get("state")
            if kind == "absent":
                raise FelixError("No local Felix deployment exists. Run local setup first.")
            if kind in {"conflict", "invalid"}:
                raise FelixError("The local deployment state is not valid for upgrade.",
                                 installation=str(self.path), reason=state.get("reason"))
            if kind == "drifted" and not accept_drift:
                raise FelixError("Existing files differ from the plugin Compose template. Review the differences; "
                                 "rerun with --accept-drift to adopt and replace the Compose file.",
                                 installation=str(self.path), diff=state.get("diff"), requires_approval=True)
            self._assert_no_conflicts()
            override = self._effective_override()
            explicit = version is not None or digest is not None
            clear_override = False
            if override:
                if override["source"] == "environment":
                    raise FelixError("FELIX_IMAGE is set in the environment and overrides the plugin release. "
                                     "Unset it and rerun with an explicit --version or --digest.",
                                     override=override)
                if not explicit:
                    raise FelixError("An explicit FELIX_IMAGE in .env takes precedence over the plugin release. "
                                     "Select --version or --digest to replace it, or clear it first.",
                                     override=override)
                clear_override = True
            target = self.resolver.resolve(version=version, digest=digest)
            env_path = self.path / ".env"
            if not env_path.is_file() or env_path.is_symlink():
                raise FelixError("A regular .env file is required before upgrade. Finish Felix Setup first.")
            baseline = self._metadata_for_state(state)
            backup = create_backup(self.path, backup_root=self.backup_root, metadata=baseline)
            snapshot = self._snapshot()
            try:
                was_running = self._running_services_at()
            except FelixError:
                was_running = set()
            previous = {
                "version": baseline.get("felix_version"),
                "digest": baseline.get("digest"),
                "image": baseline.get("image"),
                "override": override,
            }
            try:
                self._compose("stop")
                applied = self._apply_and_verify(self.path, target, override_file_clear=clear_override)
                return {
                    "installation": str(self.path),
                    "adopted": kind in {"starter", "drifted"},
                    "backup": str(backup),
                    "from": previous,
                    "to": {"version": target.get("version"), "digest": target.get("digest"),
                           "image": target["image"]},
                    "health": applied["health"],
                    "running_image": applied["running_image"],
                    "override_cleared": clear_override,
                    "workspace_backed_up": False,
                    "note": "Workspace contents are not backed up. Back up workspace/ separately before upgrades.",
                }
            except Exception as error:
                restore_error = None
                try:
                    self._compose("stop", check=False)
                except FelixError:
                    pass
                try:
                    self._restore(snapshot)
                    restored = True
                except Exception as exc:
                    restored = False
                    restore_error = str(exc)
                restarted = False
                if restored and "felix" in was_running:
                    try:
                        self._compose("up", "-d", "--wait")
                        restarted = True
                    except FelixError as restart_error:
                        restore_error = str(restart_error)
                details = dict(getattr(error, "details", {}))
                if restore_error:
                    details["rollback_error"] = self._redact(restore_error)
                details.update({
                    "installation": str(self.path),
                    "backup": str(backup),
                    "rollback_restored": restored,
                    "previous_restarted": restarted,
                })
                message = str(error) if isinstance(error, FelixError) else "Local Felix upgrade failed."
                raise FelixError(message + " The previous deployment configuration was restored from backup.",
                                 **details) from None

    def backup(self) -> Dict[str, Any]:
        state = self.inspect()
        if state.get("state") == "absent":
            raise FelixError("No local Felix deployment exists to back up.")
        if state.get("state") in {"conflict", "invalid"}:
            raise FelixError("The local deployment state is invalid; backup was not created.",
                             reason=state.get("reason"))
        metadata = self._metadata_for_state(state)
        backup = create_backup(self.path, backup_root=self.backup_root, metadata=metadata)
        return {
            "installation": str(self.path),
            "backup": str(backup),
            "verified": True,
            "contents": [".env", METADATA_FILENAME],
            "workspace_backed_up": False,
        }

    def rollback(self) -> Dict[str, Any]:
        with self._lock():
            state = self.inspect()
            if state.get("state") in {"absent", "conflict", "invalid"}:
                raise FelixError("No valid local Felix deployment exists for rollback.")
            self._assert_no_conflicts()
            backup = backup_path_for(self.path, self.backup_root)
            if not backup.is_file():
                raise FelixError("No backup archive exists for the local deployment.", backup=str(backup))
            env_bytes, metadata = read_backup(backup)
            image = metadata["image"]
            release = {"version": metadata.get("felix_version"), "digest": metadata.get("digest"),
                       "image": image, "platforms": metadata.get("platforms", {})}
            snapshot = self._snapshot()
            try:
                was_running = self._running_services_at()
            except FelixError:
                was_running = set()
            try:
                self._compose("stop")
                atomic_write(self.path / ".env", env_bytes, 0o600)
                active_override = self._effective_override()
                effective = dict(release)
                if active_override:
                    effective["image"] = active_override["image"]
                    parsed_override = parse_image_reference(active_override["image"])
                    if parsed_override.get("digest"):
                        effective["digest"] = parsed_override["digest"]
                    elif not active_override["pinned"]:
                        effective["digest"] = None
                applied = self._apply_and_verify(self.path, effective)
                return {
                    "installation": str(self.path),
                    "backup": str(backup),
                    "restored": {"version": release["version"], "digest": release["digest"], "image": image},
                    "health": applied["health"],
                    "running_image": applied["running_image"],
                    "workspace_restored": False,
                }
            except Exception as error:
                restore_error = None
                try:
                    self._compose("stop", check=False)
                    self._restore(snapshot)
                    restored = True
                except Exception as exc:
                    restored = False
                    restore_error = str(exc)
                if restored and "felix" in was_running:
                    try:
                        self._compose("up", "-d", "--wait")
                    except FelixError as restart_error:
                        restore_error = str(restart_error)
                details = dict(getattr(error, "details", {}))
                if restore_error:
                    details["rollback_error"] = self._redact(restore_error)
                details.update({"installation": str(self.path), "backup": str(backup),
                                "rollback_restored": restored})
                message = str(error) if isinstance(error, FelixError) else "Local Felix rollback failed."
                raise FelixError(message + " The deployment before rollback was restored.", **details) from None

    def migrate(self, source: Path, *, version: Optional[str] = None, digest: Optional[str] = None,
                accept_drift: bool = False) -> Dict[str, Any]:
        source = Path(source).expanduser().resolve()
        target = self.path.expanduser().resolve()
        if source == target:
            raise FelixError("The source is already the standard local deployment path.")
        if not source.is_dir():
            raise FelixError("Source installation directory does not exist.", source=str(source))
        if target.exists() and any(target.iterdir()):
            raise FelixError("The standard local deployment path is not empty; refusing to overwrite it.",
                             installation=str(target))
        with self._lock():
            self._assert_no_conflicts(exclude={source})
            state = self.inspect(source)
            kind = state.get("state")
            if kind in {"absent", "conflict", "invalid"}:
                raise FelixError("Source directory is not a valid Felix deployment.",
                                 source=str(source), reason=state.get("reason"))
            if kind == "drifted" and not accept_drift:
                raise FelixError("Source files differ from the plugin Compose template. Review the differences; "
                                 "rerun with --accept-drift to adopt and replace the Compose file.",
                                 source=str(source), diff=state.get("diff"), requires_approval=True)
            if version is not None or digest is not None:
                release = self.resolver.resolve(version=version, digest=digest)
            elif kind == "plugin":
                metadata = state["metadata"]
                release = {"version": metadata.get("felix_version"), "digest": metadata.get("digest"),
                           "image": metadata["image"], "platforms": metadata.get("platforms", {})}
            else:
                image = state.get("image")
                parsed = parse_image_reference(image)
                if parsed.get("tag") and parsed.get("digest"):
                    release = self.resolver.resolve(version=parsed["tag"], digest=parsed["digest"])
                elif parsed.get("tag"):
                    release = self.resolver.resolve(version=parsed["tag"])
                elif parsed.get("digest"):
                    release = self.resolver.resolve(digest=parsed["digest"])
                else:
                    release = self.resolver.resolve()
            env_path = source / ".env"
            if not env_path.is_file() or env_path.is_symlink():
                raise FelixError("Source Felix deployment has no regular .env file; finish Setup before migrating.")
            baseline = self._metadata_for_state(state)
            try:
                was_running = self._running_services_at(source)
            except FelixError:
                was_running = set()
            self._compose_at(source, "stop")
            backup = create_backup(source, backup_root=self.backup_root, metadata=baseline)
            target_created = False
            try:
                if target.exists():
                    target.rmdir()
                target.mkdir(parents=True)
                target_created = True
                ignored = {".git", COMPOSE_FILENAME, METADATA_FILENAME, ".DS_Store"}
                for item in source.iterdir():
                    if item.name in ignored:
                        continue
                    destination = target / item.name
                    if item.is_dir() and not item.is_symlink():
                        shutil.copytree(item, destination, symlinks=True)
                    else:
                        shutil.copy2(item, destination, follow_symlinks=False)
                if (target / ".env").is_file():
                    os.chmod(target / ".env", 0o600)
                (target / "workspace").mkdir(exist_ok=True)
                applied = self._apply_and_verify(target, release)
                return {
                    "source": str(source),
                    "source_preserved": True,
                    "source_stopped": True,
                    "source_was_running": bool(was_running),
                    "installation": str(target),
                    "backup": str(backup),
                    "felix_version": release.get("version"),
                    "digest": release.get("digest"),
                    "image": release["image"],
                    "health": applied["health"],
                    "running_image": applied["running_image"],
                    "workspace_backed_up": False,
                    "note": "Docker Compose project and container names may change. Remove the original "
                            "installation only after verifying the destination.",
                }
            except Exception as error:
                restore_error = None
                try:
                    if target.exists():
                        self._compose_at(target, "stop", check=False)
                except FelixError:
                    pass
                if target_created and target.exists():
                    shutil.rmtree(target, ignore_errors=True)
                source_restarted = False
                if "felix" in was_running:
                    try:
                        self._compose_at(source, "up", "-d", "--wait")
                        source_restarted = True
                    except FelixError as restart_error:
                        restore_error = str(restart_error)
                details = dict(getattr(error, "details", {}))
                if restore_error:
                    details["source_restart_error"] = self._redact(restore_error)
                details.update({"source": str(source), "installation": str(target), "backup": str(backup),
                                "source_preserved": True, "source_restarted": source_restarted})
                message = str(error) if isinstance(error, FelixError) else "Local Felix migration failed."
                raise FelixError(message + " The original installation was preserved.", **details) from None


def _image_matches(observed: str, expected_image: Optional[str], expected_digest: Optional[str]) -> bool:
    observed = observed.strip()
    if expected_image and observed == expected_image:
        return True
    if expected_digest and observed.endswith("@" + expected_digest):
        return observed.startswith(DEFAULT_IMAGE_REPOSITORY)
    return False


def backup_installation(installation: Path, *, backup_root: Optional[Path] = None) -> Path:
    installation = Path(installation).expanduser().resolve(strict=True)
    state = LocalDeployment(home=installation.parent).inspect(installation)
    if state.get("state") in {"conflict", "invalid", "absent"}:
        raise FelixError("Installation is not a valid local Felix deployment.")
    metadata = state["metadata"] if state.get("state") == "plugin" else metadata_for_path(installation)
    return create_backup(installation, backup_root=backup_root, metadata=metadata)
