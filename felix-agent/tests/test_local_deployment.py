"""Local Felix deployment contracts: pinning, hardening, lifecycle, migration, and redaction."""

import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import local_deployment
from local_deployment import (
    COMPOSE_FILENAME,
    METADATA_FILENAME,
    LocalDeployment,
    ReleaseResolver,
    compose_contract_shape,
    create_backup,
    env_var_value,
    read_backup,
    render_compose,
)
from runtime import FelixError
import manage

DIGEST_080 = "sha256:" + "c" * 64
DIGEST_090 = "sha256:" + "a" * 64
DIGEST_091 = "sha256:" + "b" * 64
DIGEST_AMD64 = "sha256:" + "1" * 64
DIGEST_ARM64 = "sha256:" + "2" * 64
IMAGE_090 = "frdinawan/felix-agent:0.9.0@" + DIGEST_090
IMAGE_091 = "frdinawan/felix-agent:0.9.1@" + DIGEST_091
SECRET = "felix_secret_value_for_tests_only"


class FakeResolver:
    def __init__(self):
        self.calls = []
        self.error = None
        self.releases = {
            "0.8.0": {"version": "0.8.0", "digest": DIGEST_080,
                      "image": "frdinawan/felix-agent:0.8.0@" + DIGEST_080,
                      "platforms": {"linux/amd64": DIGEST_AMD64, "linux/arm64": DIGEST_ARM64},
                      "release_url": "https://github.com/frdteknikelektro/felix-agent/releases/tag/v0.8.0"},
            "0.9.0": {"version": "0.9.0", "digest": DIGEST_090, "image": IMAGE_090,
                      "platforms": {"linux/amd64": DIGEST_AMD64, "linux/arm64": DIGEST_ARM64},
                      "release_url": "https://github.com/frdteknikelektro/felix-agent/releases/tag/v0.9.0"},
            "0.9.1": {"version": "0.9.1", "digest": DIGEST_091, "image": IMAGE_091,
                      "platforms": {"linux/amd64": DIGEST_AMD64, "linux/arm64": DIGEST_ARM64},
                      "release_url": "https://github.com/frdteknikelektro/felix-agent/releases/tag/v0.9.1"},
        }

    def resolve(self, *, version=None, digest=None):
        self.calls.append((version, digest))
        if self.error is not None:
            raise self.error
        if digest is not None and version is None:
            return {"version": None, "digest": digest,
                    "image": "frdinawan/felix-agent@" + digest,
                    "platforms": {"linux/amd64": DIGEST_AMD64, "linux/arm64": DIGEST_ARM64},
                    "release_url": None}
        selected = version or "0.9.0"
        release = dict(self.releases[selected])
        if digest is not None:
            if digest != release["digest"]:
                raise FelixError("Selected digest does not match the published Felix release.")
            release["digest"] = digest
        return release


class FakeRunner:
    def __init__(self, *, projects=None, services=None, fail=False, stderr=""):
        self.projects = list(projects or [])
        self.services = set(services) if services is not None else {"felix"}
        self.fail = fail
        self.stderr = stderr
        self.calls = []
        self.containers = {}
        self.current_image = {}
        self.fail_actions = set()
        self.fail_stderr = {}

    def _result(self, returncode=0, stdout="", stderr=""):
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    def _effective_image(self, path, env):
        value = env.get("FELIX_IMAGE") if env else None
        if value:
            return value
        env_file = Path(path) / ".env"
        file_value = env_var_value(env_file, "FELIX_IMAGE")
        if file_value:
            return file_value
        compose = Path(path) / COMPOSE_FILENAME
        return local_deployment.compose_default_image(compose.read_text(encoding="utf-8"))

    def run(self, argv, *, cwd=None, env=None, check=True, timeout=120):
        self.calls.append(list(argv))
        if argv[0] == "docker" and argv[1] == "ps":
            return self._result(stdout="\n".join(self.projects) + ("\n" if self.projects else ""))
        if argv[0] == "docker" and argv[1] == "inspect":
            container = argv[-1]
            if container not in self.containers:
                return self._result(1, stderr="no such container")
            return self._result(stdout=self.current_image.get(self.containers[container], ""))
        if argv[:2] != ["docker", "compose"]:
            return self._result(1, stderr="unexpected command")
        project = Path(argv[argv.index("--project-directory") + 1])
        file_index = argv.index("-f")
        args = argv[file_index + 2:]
        if args[:1] == ["--profile"]:
            args = args[2:]
        action = args[0]
        if action in self.fail_actions or self.fail:
            return self._result(1, stderr=self.fail_stderr.get(action, self.stderr or "command failed"))
        if action == "pull":
            return self._result()
        if action == "stop":
            self.services = set()
            return self._result()
        if action == "up":
            self.services = {"felix"}
            self.current_image[project] = self._effective_image(project, env)
            container = "container-" + str(abs(hash(str(project))))
            self.containers[container] = project
            return self._result()
        if action == "ps":
            if "--services" in args:
                if "felix" in self.services:
                    return self._result(stdout="felix\n")
                return self._result(stdout="")
            if "-q" in args:
                if "felix" not in self.services:
                    return self._result(stdout="")
                for container, path in self.containers.items():
                    if path == project:
                        return self._result(stdout=container + "\n")
                return self._result(stdout="container-new\n")
        if action == "port":
            if "felix" in self.services:
                return self._result(stdout="127.0.0.1:51234\n")
            return self._result(1, stderr="no port")
        return self._result()


class LocalDeploymentCase(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.state_home = self.root / "state"
        self.runner = FakeRunner()
        self.resolver = FakeResolver()
        self.deployment = self.make_deployment()

    def make_deployment(self, **kwargs):
        options = {
            "home": self.home,
            "runner": self.runner,
            "resolver": self.resolver,
            "backup_root": self.root / "backups",
            "env": {},
            "state_home": self.state_home,
            "probe": lambda port: True,
            "health_timeout": 0,
            "sleep": lambda _seconds: None,
        }
        options.update(kwargs)
        return LocalDeployment(**options)

    def make_starter(self, path=None, image="frdinawan/felix-agent:0.8.0", env=True):
        path = Path(path or self.deployment.path)
        path.mkdir(parents=True, exist_ok=True)
        template = local_deployment.COMPOSE_TEMPLATE_PATH.read_text(encoding="utf-8")
        # The starter has its own header; the semantic Compose contract is the same.
        compose = "".join(line for line in template.splitlines(keepends=True)
                          if not line.startswith("# Plugin-managed"))
        compose = compose.replace(local_deployment.IMAGE_PLACEHOLDER, image)
        (path / COMPOSE_FILENAME).write_text(compose, encoding="utf-8")
        (path / "workspace").mkdir(exist_ok=True)
        (path / "workspace" / "note.txt").write_text("workspace data", encoding="utf-8")
        if env:
            (path / ".env").write_text(
                "OWNER_UI_SECRET=" + SECRET + "\nFELIX_PORT=53318\n", encoding="utf-8")
            os.chmod(path / ".env", 0o600)
        return path


class ComposeTemplateTests(unittest.TestCase):
    def test_template_is_plugin_owned_hardened_and_unpinned_placeholder(self):
        template = local_deployment.COMPOSE_TEMPLATE_PATH.read_text(encoding="utf-8")
        self.assertIn("${FELIX_IMAGE:-__FELIX_IMAGE__}", template)
        self.assertIn("cap_drop:\n    - ALL", template)
        self.assertIn("no-new-privileges:true", template)
        self.assertIn("read_only: true", template)
        self.assertIn("/tmp:rw,noexec,nosuid", template)
        self.assertIn("127.0.0.1:${FELIX_SETUP_PORT:-0}:53317", template)
        self.assertIn("127.0.0.1:${FELIX_PORT:-0}:3000", template)
        self.assertIn("./workspace:/home/agent", template)
        self.assertIn("host.docker.internal:host-gateway", template)
        self.assertIn("file: .env", template)
        self.assertNotIn("container_name:", template)
        self.assertIn("felix-net", template)

        rendered = render_compose(IMAGE_090)
        self.assertNotIn(local_deployment.IMAGE_PLACEHOLDER, rendered)
        self.assertIn("image: ${FELIX_IMAGE:-" + IMAGE_090 + "}", rendered)
        self.assertTrue(local_deployment.compose_default_image(rendered).endswith(DIGEST_090))

    def test_compose_contract_matches_starter_shape_after_normalization(self):
        starter = render_compose("frdinawan/felix-agent:0.8.0")
        starter = "".join(line for line in starter.splitlines(keepends=True)
                          if not line.startswith("# Plugin-managed"))
        self.assertEqual(compose_contract_shape(starter),
                         compose_contract_shape(render_compose(IMAGE_090)))

    def test_optional_docker_compose_config_accepts_rendered_template(self):
        if not shutil.which("docker"):
            self.skipTest("Docker is not installed")
        check = subprocess.run(["docker", "compose", "version"], capture_output=True, text=True)
        if check.returncode != 0:
            self.skipTest("docker compose is unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / COMPOSE_FILENAME).write_text(render_compose(IMAGE_090), encoding="utf-8")
            (root / ".env").write_text("# empty contract fixture\n", encoding="utf-8")
            result = subprocess.run(
                ["docker", "compose", "--project-directory", str(root), "-f", str(root / COMPOSE_FILENAME),
                 "--profile", "setup", "config", "--format", "json"],
                capture_output=True, text=True, env={**os.environ, "UID": "4242", "GID": "4343"},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            config = json.loads(result.stdout)
            self.assertEqual(set(config["services"]), {"setup", "setup-ui", "felix"})
            for name, service in config["services"].items():
                self.assertEqual(service["read_only"], True)
                self.assertIn("ALL", service["cap_drop"])
                self.assertIn("no-new-privileges:true", service["security_opt"])
                self.assertNotIn("container_name", service)
                self.assertTrue(any(str(volume.get("target")) == "/home/agent"
                                    for volume in service.get("volumes", [])))
            self.assertEqual(config["services"]["felix"]["ports"][0]["host_ip"], "127.0.0.1")
            self.assertEqual(config["services"]["setup-ui"]["ports"][0]["host_ip"], "127.0.0.1")


class ReleaseResolverTests(unittest.TestCase):
    def release_payload(self, version="0.9.0", digest=DIGEST_090):
        return {
            "tag_name": "v" + version,
            "draft": False,
            "prerelease": False,
            "assets": [{
                "name": "candidate-manifest.json",
                "browser_download_url": "https://github.com/frdteknikelektro/felix-agent/releases/download/v"
                                        + version + "/candidate-manifest.json",
            }],
        }

    def candidate_manifest(self, version="0.9.0", digest=DIGEST_090):
        return {
            "version": version,
            "digest": digest,
            "image": "frdinawan/felix-agent",
            "platforms": {"linux/amd64": DIGEST_AMD64, "linux/arm64": DIGEST_ARM64},
        }

    def index_payload(self, amd64=DIGEST_AMD64, arm64=DIGEST_ARM64):
        return {
            "schemaVersion": 2,
            "mediaType": "application/vnd.oci.image.index.v1+json",
            "manifests": [
                {"digest": amd64, "platform": {"os": "linux", "architecture": "amd64"}},
                {"digest": arm64, "platform": {"os": "linux", "architecture": "arm64"}},
            ],
        }

    def build_http(self, *, version="0.9.0", release_status=200, manifest_version=None,
                   registry_digest=None, index=None, prerelease=False, header_digest=None):
        index_data = self.index_payload() if index is None else index
        index_bytes = json.dumps(index_data).encode("utf-8")
        actual_registry_digest = "sha256:" + __import__("hashlib").sha256(index_bytes).hexdigest()
        header = header_digest if header_digest is not None else actual_registry_digest
        release = self.release_payload(version, actual_registry_digest)
        release["prerelease"] = prerelease
        manifest = self.candidate_manifest(manifest_version or version, actual_registry_digest)
        hub_tags = {
            "results": [{
                "name": version,
                "digest": actual_registry_digest,
                "images": [
                    {"architecture": entry["platform"]["architecture"], "digest": entry["digest"]}
                    for entry in index_data.get("manifests", [])
                ],
            }],
            "next": None,
        }
        responses = {
            "https://hub.docker.com/v2/repositories/frdinawan/felix-agent/tags?page_size=100&ordering=last_updated":
                (200, {}, json.dumps(hub_tags).encode()),
            "https://api.github.com/repos/frdteknikelektro/felix-agent/releases/latest":
                (release_status, {}, json.dumps(release).encode()),
            "https://api.github.com/repos/frdteknikelektro/felix-agent/releases/tags/v" + version:
                (200, {}, json.dumps(release).encode()),
            "https://github.com/frdteknikelektro/felix-agent/releases/download/v" + version
            + "/candidate-manifest.json": (200, {}, json.dumps(manifest).encode()),
            "https://auth.docker.io/token?service=registry.docker.io&scope=repository:frdinawan/felix-agent:pull":
                (200, {}, json.dumps({"token": "registry-token"}).encode()),
            "https://registry-1.docker.io/v2/frdinawan/felix-agent/manifests/" + actual_registry_digest:
                (200, {"Docker-Content-Digest": header}, index_bytes),
            "https://registry-1.docker.io/v2/frdinawan/felix-agent/manifests/" + version:
                (200, {"Docker-Content-Digest": header}, index_bytes),
        }

        class FakeHttp:
            def __init__(self):
                self.calls = []
                self.digest = actual_registry_digest
                self.registry_digest = registry_digest

            def request(self, url, headers=None, method="GET"):
                self.calls.append((url, headers or {}))
                if url in responses:
                    return responses[url]
                if url.startswith("https://registry-1.docker.io/v2/frdinawan/felix-agent/manifests/"):
                    reference = url.rsplit("/", 1)[-1]
                    if reference in {actual_registry_digest, version}:
                        return 200, {"Docker-Content-Digest": header}, index_bytes
                return 404, {}, b'{"error":"not found"}'
        return FakeHttp()

    def test_latest_release_is_pinned_and_registry_tag_verified(self):
        http = self.build_http()
        resolved = ReleaseResolver(http=http).resolve()
        self.assertEqual(resolved["version"], "0.9.0")
        self.assertEqual(resolved["digest"], http.digest)
        self.assertEqual(resolved["image"], "frdinawan/felix-agent:0.9.0@" + http.digest)
        registry_calls = [url for url, _ in http.calls if url.startswith("https://registry-1.docker.io")]
        self.assertEqual(registry_calls, [
            "https://registry-1.docker.io/v2/frdinawan/felix-agent/manifests/0.9.0"
        ])
        auth_headers = [headers.get("Authorization") for url, headers in http.calls
                        if url.startswith("https://registry-1.docker.io")]
        self.assertEqual(auth_headers, ["Bearer registry-token"])

    def test_explicit_version_and_digest_must_match_published_release(self):
        http = self.build_http()
        resolver = ReleaseResolver(http=http)
        with self.assertRaisesRegex(FelixError, "does not match the published"):
            resolver.resolve(version="0.9.0", digest=DIGEST_091)
        resolver = ReleaseResolver(http=self.build_http())
        with self.assertRaisesRegex(FelixError, "was not found"):
            resolver.resolve(version="0.8.9")

    def test_registry_mismatch_or_missing_arch_fails_closed(self):
        bad_index = self.index_payload(amd64="sha256:" + "9" * 64)
        with self.assertRaisesRegex(FelixError, "platform digest"):
            ReleaseResolver(http=self.build_http(index=bad_index)).resolve(version="0.9.0")
        missing = self.index_payload()
        missing["manifests"] = missing["manifests"][:1]
        with self.assertRaisesRegex(FelixError, "missing a supported architecture"):
            ReleaseResolver(http=self.build_http(index=missing)).resolve(version="0.9.0")
        mismatched = self.build_http(header_digest="sha256:" + "c" * 64)
        with self.assertRaisesRegex(FelixError, "Registry digest does not match"):
            ReleaseResolver(http=mismatched).resolve(version="0.9.0")

    def test_prerelease_release_is_refused(self):
        with self.assertRaisesRegex(FelixError, "prerelease"):
            ReleaseResolver(http=self.build_http(prerelease=True)).resolve(version="0.9.0")

    def test_private_github_release_falls_back_to_public_docker_hub_tags(self):
        index = self.index_payload()
        index_bytes = json.dumps(index).encode("utf-8")
        digest = "sha256:" + __import__("hashlib").sha256(index_bytes).hexdigest()
        actual_index = index
        hub = {
            "results": [{
                "name": "0.9.0",
                "digest": digest,
                "images": [
                    {"architecture": "amd64", "digest": actual_index["manifests"][0]["digest"]},
                    {"architecture": "arm64", "digest": actual_index["manifests"][1]["digest"]},
                ],
            }, {
                "name": "latest",
                "digest": digest,
                "images": [],
            }, {
                "name": "0.10.0-rc.1",
                "digest": digest,
                "images": [],
            }],
            "next": None,
        }
        responses = {
            "https://api.github.com/repos/frdteknikelektro/felix-agent/releases/latest":
                (404, {}, b'{"message":"Not Found"}'),
            "https://hub.docker.com/v2/repositories/frdinawan/felix-agent/tags?page_size=100&ordering=last_updated":
                (200, {}, json.dumps(hub).encode()),
            "https://auth.docker.io/token?service=registry.docker.io&scope=repository:frdinawan/felix-agent:pull":
                (200, {}, json.dumps({"token": "registry-token"}).encode()),
            "https://registry-1.docker.io/v2/frdinawan/felix-agent/manifests/0.9.0":
                (200, {"Docker-Content-Digest": digest}, index_bytes),
        }

        class FallbackHttp:
            def request(self, url, headers=None, method="GET"):
                return responses.get(url, (404, {}, b'{"message":"Not Found"}'))
        resolved = ReleaseResolver(http=FallbackHttp()).resolve()
        self.assertEqual(resolved["version"], "0.9.0")
        self.assertEqual(resolved["digest"], digest)
        self.assertEqual(resolved["image"], "frdinawan/felix-agent:0.9.0@" + digest)

    def test_digest_only_uses_registry_and_returns_pinned_reference(self):
        index = self.index_payload()
        digest = "sha256:" + __import__("hashlib").sha256(json.dumps(index).encode()).hexdigest()
        http = self.build_http(index=index)
        resolved = ReleaseResolver(http=http).resolve(digest=digest)
        self.assertIsNone(resolved["version"])
        self.assertEqual(resolved["image"], "frdinawan/felix-agent@" + digest)
        self.assertFalse(any("github.com" in url for url, _ in http.calls))
        self.assertTrue(any(url.endswith("/manifests/" + digest) for url, _ in http.calls))



class SetupAndConflictTests(LocalDeploymentCase):
    def test_resolution_failure_does_not_mutate_installation(self):
        self.resolver.error = FelixError("release metadata unavailable")
        with self.assertRaisesRegex(FelixError, "metadata unavailable"):
            self.deployment.setup()
        self.assertFalse(self.deployment.path.exists())
        self.assertFalse(any(call[:2] == ["docker", "compose"] for call in self.runner.calls))

    def test_setup_creates_one_plugin_owned_deployment_without_git(self):
        result = self.deployment.setup()
        self.assertTrue(result["created"])
        self.assertEqual(result["felix_version"], "0.9.0")
        self.assertEqual(result["digest"], DIGEST_090)
        self.assertEqual(result["image"], IMAGE_090)
        self.assertTrue((self.deployment.path / COMPOSE_FILENAME).is_file())
        self.assertTrue((self.deployment.path / "workspace").is_dir())
        metadata = json.loads((self.deployment.path / METADATA_FILENAME).read_text())
        self.assertEqual(metadata["image"], IMAGE_090)
        self.assertEqual(metadata["template_version"], 1)
        self.assertEqual(metadata["digest"], DIGEST_090)
        compose = (self.deployment.path / COMPOSE_FILENAME).read_text()
        self.assertIn("${FELIX_IMAGE:-" + IMAGE_090 + "}", compose)
        self.assertNotIn(":latest", compose)
        pull_calls = [call for call in self.runner.calls if call[-2:] == ["setup", "pull"]]
        self.assertEqual(len(pull_calls), 1)
        self.assertFalse(any(Path(call[0]).name == "git" if call else False for call in self.runner.calls))

    def test_second_local_deployment_or_running_other_project_is_refused(self):
        self.deployment.setup()
        with self.assertRaisesRegex(FelixError, "already exists"):
            self.deployment.setup()
        other_home = self.root / "other-home"
        other_home.mkdir()
        OtherDeployment = self.make_deployment(home=other_home)
        self.runner.projects = ["/tmp/another-felix"]
        with self.assertRaisesRegex(FelixError, "only one local deployment"):
            OtherDeployment.setup()
        self.assertFalse(OtherDeployment.path.exists())

    def test_unconfigured_starter_is_adopted_but_configured_starter_requires_upgrade(self):
        starter = self.make_starter(env=False)
        (starter / "workspace" / "kept.txt").write_text("kept", encoding="utf-8")
        result = self.deployment.setup()
        self.assertTrue(result["adopted"])
        self.assertTrue((starter / "workspace" / "kept.txt").is_file())
        self.assertIn(IMAGE_090, (starter / COMPOSE_FILENAME).read_text())
        self.assertEqual(json.loads((starter / METADATA_FILENAME).read_text())["image"], IMAGE_090)

        other_home = self.root / "configured-home"
        other_home.mkdir()
        other = self.make_deployment(home=other_home)
        self.make_starter(other.path, env=True)
        with self.assertRaisesRegex(FelixError, "Use local upgrade"):
            other.setup()
        self.assertNotIn("felix-agent-deployment", "\n".join(p.name for p in other.path.iterdir()))

    def test_modified_starter_requires_explicit_drift_approval(self):
        starter = self.make_starter(env=False)
        compose = starter / COMPOSE_FILENAME
        compose.write_text(compose.read_text() + "# custom local change\n", encoding="utf-8")
        # A comment-only change is not contract drift.
        self.assertEqual(self.deployment.inspect()["state"], "starter")
        compose.write_text(compose.read_text().replace("- ./workspace:/home/agent", "- /tmp/custom:/home/agent"),
                           encoding="utf-8")
        with self.assertRaises(FelixError) as caught:
            self.deployment.setup()
        self.assertTrue(caught.exception.details["requires_approval"])
        self.assertIn("/tmp/custom", caught.exception.details["diff"])
        self.deployment.setup(accept_drift=True)
        self.assertEqual(self.deployment.inspect()["state"], "plugin")

    def test_start_verifies_health_and_expected_image_after_setup(self):
        self.deployment.setup()
        (self.deployment.path / ".env").write_text("OWNER_UI_SECRET=" + SECRET + "\n", encoding="utf-8")
        result = self.deployment.start()
        self.assertEqual(result["health"]["status"], "ok")
        self.assertEqual(result["running_image"], IMAGE_090)
        self.assertNotIn(SECRET, json.dumps(result))
        with self.assertRaisesRegex(FelixError, "Finish Felix Setup"):
            self.deployment.path.joinpath(".env").unlink()
            self.deployment.start()

    def test_status_is_secret_free_and_reports_override_and_health(self):
        self.deployment.setup()
        (self.deployment.path / ".env").write_text("OWNER_UI_SECRET=" + SECRET + "\n", encoding="utf-8")
        self.runner.services = {"felix"}
        self.runner.current_image[self.deployment.path] = IMAGE_090
        status = self.deployment.status()
        self.assertEqual(status["state"], "plugin")
        self.assertEqual(status["felix_version"], "0.9.0")
        self.assertEqual(status["digest"], DIGEST_090)
        self.assertEqual(status["health"], "ok")
        self.assertEqual(status["port"], 51234)
        self.assertEqual(status["override"], None)
        self.assertNotIn(SECRET, json.dumps(status))

        self.deployment.env["FELIX_IMAGE"] = "frdinawan/felix-agent:0.9.0"
        status = self.deployment.status()
        self.assertEqual(status["override"]["source"], "environment")
        self.assertFalse(status["override"]["pinned"])
        self.assertEqual(status["effective_image"], "frdinawan/felix-agent:0.9.0")


class UpgradeAndRollbackTests(LocalDeploymentCase):
    def configured_starter(self):
        starter = self.make_starter(env=True)
        return starter

    def test_upgrade_adopts_starter_creates_backup_and_verifies_pinned_image(self):
        starter = self.configured_starter()
        old_env_mode = stat.S_IMODE((starter / ".env").stat().st_mode)
        result = self.deployment.upgrade()
        self.assertTrue(result["adopted"])
        self.assertEqual(result["from"]["version"], "0.8.0")
        self.assertEqual(result["to"]["version"], "0.9.0")
        self.assertEqual(result["to"]["digest"], DIGEST_090)
        self.assertEqual(result["health"]["status"], "ok")
        self.assertEqual(result["running_image"], IMAGE_090)
        self.assertTrue(Path(result["backup"]).is_file())
        env_bytes, metadata = read_backup(result["backup"])
        self.assertIn(SECRET.encode(), env_bytes)
        self.assertEqual(metadata["image"], "frdinawan/felix-agent:0.8.0")
        self.assertIn(IMAGE_090, (starter / COMPOSE_FILENAME).read_text())
        self.assertEqual(json.loads((starter / METADATA_FILENAME).read_text())["image"], IMAGE_090)
        self.assertEqual((starter / ".env").read_text(),
                         "OWNER_UI_SECRET=" + SECRET + "\nFELIX_PORT=53318\n")
        self.assertEqual(stat.S_IMODE((starter / ".env").stat().st_mode), old_env_mode)
        self.assertEqual((starter / "workspace" / "note.txt").read_text(), "workspace data")
        with zipfile.ZipFile(result["backup"]) as archive:
            self.assertEqual(set(archive.namelist()), {".env", METADATA_FILENAME, "SHA256SUMS"})
            self.assertNotIn("workspace/note.txt", archive.namelist())

    def test_upgrade_failure_restores_previous_files_and_reports_backup(self):
        self.deployment.setup()
        old_compose = (self.deployment.path / COMPOSE_FILENAME).read_bytes()
        old_metadata = (self.deployment.path / METADATA_FILENAME).read_bytes()
        (self.deployment.path / ".env").write_text("OWNER_UI_SECRET=" + SECRET + "\n", encoding="utf-8")
        self.runner.services = {"felix"}
        self.runner.current_image[self.deployment.path] = IMAGE_090
        failing = self.make_deployment(probe=lambda port: False, health_timeout=0)
        with self.assertRaises(FelixError) as caught:
            failing.upgrade(version="0.9.1")
        self.assertTrue(caught.exception.details["rollback_restored"])
        self.assertEqual((self.deployment.path / COMPOSE_FILENAME).read_bytes(), old_compose)
        self.assertEqual((self.deployment.path / METADATA_FILENAME).read_bytes(), old_metadata)
        self.assertEqual((self.deployment.path / ".env").read_text(),
                         "OWNER_UI_SECRET=" + SECRET + "\n")
        self.assertTrue(Path(caught.exception.details["backup"]).is_file())
        self.assertNotIn(SECRET, json.dumps(caught.exception.details))

    def test_overrides_are_reported_and_cleared_only_by_explicit_upgrade_target(self):
        self.deployment.setup()
        env_path = self.deployment.path / ".env"
        env_path.write_text("OWNER_UI_SECRET=" + SECRET + "\nFELIX_IMAGE=frdinawan/felix-agent:0.9.0\n",
                            encoding="utf-8")
        os.chmod(env_path, 0o600)
        with self.assertRaisesRegex(FelixError, "takes precedence"):
            self.deployment.upgrade()
        result = self.deployment.upgrade(version="0.9.1")
        self.assertTrue(result["override_cleared"])
        self.assertEqual(result["from"]["override"]["source"], ".env")
        self.assertEqual(env_path.read_text(), "OWNER_UI_SECRET=" + SECRET + "\n")
        self.assertEqual(stat.S_IMODE(env_path.stat().st_mode), 0o600)

        self.deployment.env["FELIX_IMAGE"] = "frdinawan/felix-agent:latest"
        with self.assertRaisesRegex(FelixError, "set in the environment"):
            self.deployment.upgrade(version="0.9.1")
        self.assertIn("override", self.deployment.status())

    def test_explicit_rollback_restores_latest_verified_backup(self):
        self.deployment.setup()
        (self.deployment.path / ".env").write_text("OWNER_UI_SECRET=" + SECRET + "\n", encoding="utf-8")
        os.chmod(self.deployment.path / ".env", 0o600)
        self.runner.current_image[self.deployment.path] = IMAGE_090
        self.deployment.upgrade(version="0.9.1")
        self.assertEqual(json.loads((self.deployment.path / METADATA_FILENAME).read_text())["image"], IMAGE_091)
        result = self.deployment.rollback()
        self.assertEqual(result["restored"]["version"], "0.9.0")
        self.assertEqual(result["restored"]["digest"], DIGEST_090)
        self.assertEqual(json.loads((self.deployment.path / METADATA_FILENAME).read_text())["image"], IMAGE_090)
        self.assertIn(IMAGE_090, (self.deployment.path / COMPOSE_FILENAME).read_text())
        backup = self.deployment.backup()
        self.assertTrue(backup["verified"])
        self.assertTrue(Path(backup["backup"]).is_file())

    def test_upgrade_drift_is_refused_without_touching_files(self):
        self.deployment.setup()
        self.resolver.calls.clear()
        (self.deployment.path / ".env").write_text("OWNER_UI_SECRET=" + SECRET + "\n", encoding="utf-8")
        compose = self.deployment.path / COMPOSE_FILENAME
        before = compose.read_text()
        compose.write_text(before.replace("/tmp:rw,noexec,nosuid", "/tmp:rw"), encoding="utf-8")
        with self.assertRaises(FelixError) as caught:
            self.deployment.upgrade(version="0.9.1")
        self.assertTrue(caught.exception.details["requires_approval"])
        self.assertIn("/tmp:rw", caught.exception.details["diff"])
        self.assertIn("/tmp:rw", compose.read_text())
        self.assertEqual(self.resolver.calls, [])
        self.deployment.upgrade(version="0.9.1", accept_drift=True)
        self.assertEqual(json.loads((self.deployment.path / METADATA_FILENAME).read_text())["image"], IMAGE_091)

    def test_docker_failure_output_redacts_env_secrets_and_setup_links(self):
        self.deployment.setup()
        (self.deployment.path / ".env").write_text("OWNER_UI_SECRET=" + SECRET + "\n", encoding="utf-8")
        self.runner.fail_actions = {"pull"}
        self.runner.fail_stderr = {
            "pull": "auth failed for " + SECRET + " http://127.0.0.1:53317/#session=one-time-secret"
        }
        with self.assertRaises(FelixError) as caught:
            self.deployment.upgrade(version="0.9.1")
        rendered = json.dumps(caught.exception.details) + str(caught.exception)
        self.assertNotIn(SECRET, rendered)
        self.assertNotIn("one-time-secret", rendered)
        self.assertIn("[REDACTED]", rendered)


class MigrationTests(LocalDeploymentCase):
    def test_migrate_moves_single_deployment_to_standard_path_and_preserves_source(self):
        source = self.root / "legacy" / "felix"
        self.make_starter(source, env=True)
        (source / "workspace" / "custom.bin").write_bytes(b"\x00\xff")
        self.runner.projects = [str(source)]
        self.runner.current_image[source] = "frdinawan/felix-agent:0.8.0"
        result = self.deployment.migrate(source)
        self.assertTrue(result["source_preserved"])
        self.assertTrue(result["source_was_running"])
        self.assertTrue((source / ".env").is_file())
        self.assertTrue((source / "workspace" / "custom.bin").is_file())
        self.assertTrue((self.deployment.path / ".env").is_file())
        self.assertEqual((self.deployment.path / "workspace" / "custom.bin").read_bytes(), b"\x00\xff")
        image_080 = "frdinawan/felix-agent:0.8.0@" + DIGEST_080
        self.assertIn(image_080, (self.deployment.path / COMPOSE_FILENAME).read_text())
        self.assertEqual(json.loads((self.deployment.path / METADATA_FILENAME).read_text())["image"], image_080)
        self.assertTrue(Path(result["backup"]).is_file())
        self.assertFalse((self.deployment.path / ".git").exists())
        self.assertEqual(self.resolver.calls, [("0.8.0", None)])

    def test_migrate_refuses_existing_target_and_drift_without_approval(self):
        source = self.root / "legacy" / "felix"
        self.make_starter(source, env=True)
        self.deployment.path.mkdir(parents=True)
        (self.deployment.path / "occupied").write_text("x", encoding="utf-8")
        with self.assertRaisesRegex(FelixError, "not empty"):
            self.deployment.migrate(source)
        (self.deployment.path / "occupied").unlink()
        self.deployment.path.rmdir()
        compose = source / COMPOSE_FILENAME
        compose.write_text(compose.read_text().replace("read_only: true", "read_only: false"), encoding="utf-8")
        with self.assertRaises(FelixError) as caught:
            self.deployment.migrate(source)
        self.assertTrue(caught.exception.details["requires_approval"])
        self.assertFalse(self.deployment.path.exists())
        self.deployment.migrate(source, accept_drift=True)
        self.assertTrue((self.deployment.path / METADATA_FILENAME).is_file())

    def test_failed_migration_cleans_destination_and_restarts_source(self):
        source = self.root / "legacy" / "felix"
        self.make_starter(source, env=True)
        self.runner.current_image[source] = "frdinawan/felix-agent:0.8.0"
        failing = self.make_deployment(probe=lambda port: False, health_timeout=0)
        with self.assertRaises(FelixError) as caught:
            failing.migrate(source)
        self.assertFalse(self.deployment.path.exists())
        self.assertTrue(caught.exception.details["source_preserved"])
        self.assertTrue(caught.exception.details["source_restarted"])
        self.assertTrue((source / "workspace" / "note.txt").is_file())


class ManageCliTests(LocalDeploymentCase):
    def test_parser_accepts_local_commands_and_no_connection_is_required(self):
        setup = manage.parser().parse_args(["local", "setup", "--version", "0.9.0", "--accept-drift"])
        self.assertEqual((setup.command, setup.action, setup.version, setup.accept_drift),
                         ("local", "setup", "0.9.0", True))
        migrate = manage.parser().parse_args(["local", "migrate", "--from", "/tmp/old"])
        self.assertEqual((migrate.action, migrate.source), ("migrate", "/tmp/old"))
        with patch("local_deployment.LocalDeployment") as deployment_class, patch("sys.stdout", io.StringIO()) as output:
            deployment_class.return_value.status.return_value = {"state": "absent"}
            self.assertEqual(manage.main(["local", "status"]), 0)
            self.assertEqual(json.loads(output.getvalue()), {"state": "absent"})

    def test_cli_routes_all_local_actions_to_deployment(self):
        with patch("local_deployment.LocalDeployment") as deployment_class, patch("sys.stdout", io.StringIO()):
            instance = deployment_class.return_value
            instance.setup.return_value = {"ok": "setup"}
            self.assertEqual(manage.main(["local", "setup", "--digest", DIGEST_090, "--accept-drift"]), 0)
            instance.setup.assert_called_once_with(version=None, digest=DIGEST_090, accept_drift=True)
            instance.upgrade.return_value = {"ok": "upgrade"}
            self.assertEqual(manage.main(["local", "upgrade", "--version", "0.9.1"]), 0)
            instance.upgrade.assert_called_once_with(version="0.9.1", digest=None, accept_drift=False)
            instance.start.return_value = {"ok": "start"}
            self.assertEqual(manage.main(["local", "start"]), 0)
            instance.backup.return_value = {"ok": "backup"}
            self.assertEqual(manage.main(["local", "backup"]), 0)
            instance.rollback.return_value = {"ok": "rollback"}
            self.assertEqual(manage.main(["local", "rollback"]), 0)
            instance.migrate.return_value = {"ok": "migrate"}
            self.assertEqual(manage.main(["local", "migrate", "--from", "/tmp/old"]), 0)
            instance.migrate.assert_called_once()


if __name__ == "__main__":
    unittest.main()
