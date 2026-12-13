#!/usr/bin/env python3
"""Generate OpenCode configuration and marketplace catalogs from manifests.

The Agent Plugins manifests (canonical root ``plugin.json`` plus any host
manifests) remain the single source of truth. This generator derives one
committed ``opencode.json`` per OpenCode-selected plugin, with
plugin-relative paths, so OpenCode support cannot silently drift from
the manifests.

Selected hosts are declared once, in the root manifest, under
``extensions.tech.jala.hosts`` (fixed by #29)::

    "extensions": {
      "tech.jala": {
        "hosts": {
          "codex": {"selected": true},
          "claude": {"selected": false, "reason": "why not Claude Code"},
          "opencode": {"selected": true}
        }
      }
    }

The default is all three Hosts: a missing namespace or host entry means
selected. Every exclusion must carry a non-empty reason, and a reason on
a selected host is malformed.

Usage:
    python3 scripts/generate_opencode_config.py [--check] [PLUGIN ...]
    python3 scripts/generate_opencode_config.py --repo-root DIR --check sample

With no plugin names (scan mode), plugin directories are discovered by
scanning the repository root for directories containing ``plugin.json``
(sorted by directory name; the manifest ``name`` must match the
directory), each plugin's declaration is read, and the generator emits
the per-plugin OpenCode configs for OpenCode-selected plugins, the root
convenience ``opencode.json`` aggregating them with ``./<plugin>/``
repo-root-relative paths, and both marketplace catalogs merged into
their existing files: membership from the declarations, Codex ``policy``
from a template constant and ``category`` from the root Codex interface,
existing entry text and entry order preserved. Scan mode also owns the
MCP dialect derivatives (#31), derived directly from the canonical
``<plugin>/.mcp.json`` (never through manifest-pointed files): portable
``mcp.json`` for every MCP plugin and ``.mcp.claude.json`` for every
Claude-selected MCP plugin. A brand-new Claude
entry's description falls back to the root interface ``shortDescription``
(or the root ``description`` when no short description exists); a missing
catalog file fails loud instead of being recreated, because the merge
would lose hand-written entry text.

With plugin names (a partial run), only those plugins' ``opencode.json``
files and MCP derivatives are generated or checked -- explicitly naming
an OpenCode-excluded plugin is refused -- and the root config and
catalogs, being full-set artifacts, are left alone.

``--check`` regenerates in memory and exits 1 if a generated artifact is
missing or stale, including a stale per-plugin ``opencode.json`` left
behind for a now OpenCode-excluded plugin. Failure output names the
canonical manifest to edit and the regeneration command to run.
"""
import argparse
import copy
import json
from pathlib import Path
import re
import sys

OPENCODE_SCHEMA = 'https://opencode.ai/config.json'
OUTPUT_FILENAME = 'opencode.json'
# Selected-host declaration namespace in each root plugin.json
# (extensions.<namespace>.hosts.<host>.selected, with a required reason
# for every excluded host). Fixed by #29 and shared with the validator;
# see the module docstring for the canonical shape.
HOSTS_NAMESPACE = 'tech.jala'
KNOWN_HOSTS = ('codex', 'claude', 'opencode')
REGEN_COMMAND = 'python3 scripts/generate_opencode_config.py'
# Startup budget emitted for every local MCP server (see
# _translate_mcp_server): 300s covers a first-launch download/install
# or a private runtime bootstrap.
LOCAL_STARTUP_TIMEOUT_MS = 300_000
# Marketplace catalogs merged (never normalized) by scan-mode runs.
# Codex entries all carry this policy; it is re-asserted on every
# generated entry so a hand edit to it shows up as drift.
CODEX_CATALOG_PATH = Path('.agents/plugins/marketplace.json')
CLAUDE_CATALOG_PATH = Path('.claude-plugin/marketplace.json')
CODEX_CATALOG_POLICY = {
    'installation': 'AVAILABLE',
    'authentication': 'ON_INSTALL',
}
# MCP dialect derivatives (#31): the hand-authored canonical
# ``.mcp.json`` (${PLUGIN_ROOT} dialect) is the only derivation
# source; the generator owns the portable ``mcp.json`` and, for
# Claude-selected MCP plugins, ``.mcp.claude.json``.
MCP_SCHEMA_URL = 'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json'
CANONICAL_MCP_FILENAME = '.mcp.json'
PORTABLE_MCP_FILENAME = 'mcp.json'
CLAUDE_MCP_FILENAME = '.mcp.claude.json'
PLUGIN_NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')


def _check_plugin_name(name):
    if not isinstance(name, str) or not PLUGIN_NAME.fullmatch(name):
        raise ValueError(f'invalid plugin name: {name!r}')


def _read_object(path):
    try:
        obj = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError(f'{path}: {exc}') from exc
    if not isinstance(obj, dict):
        raise ValueError(f'{path}: expected a JSON object')
    return obj


def load_manifests(plugin_dir):
    """Root manifest first, then Codex, then Claude, when present."""
    manifests = []
    root = plugin_dir / 'plugin.json'
    if not root.is_file():
        raise ValueError(f'{root}: missing portable manifest')
    manifests.append(_read_object(root))
    for relative in ('.codex-plugin/plugin.json', '.claude-plugin/plugin.json'):
        path = plugin_dir / relative
        if path.is_file():
            manifests.append(_read_object(path))
    return manifests


def _hint_suffix(manifest_path=None):
    if manifest_path is not None:
        return f' (edit {manifest_path}; run {REGEN_COMMAND})'
    return (f' (edit the canonical plugin.json manifest; '
            f'run {REGEN_COMMAND})')


def _with_hint(message, manifest_path=None):
    """Append the canonical-file edit + regeneration hint, once."""
    if REGEN_COMMAND in message:
        return message
    return f'{message}{_hint_suffix(manifest_path)}'


def _hosts_declaration(manifest, manifest_path):
    """Normalized ``{host: (selected, reason)}`` for a root manifest.

    Canonical shape (fixed by #29)::

        "extensions": {
          "tech.jala": {
            "hosts": {
              "codex": {"selected": true},
              "claude": {"selected": false, "reason": "..."},
              "opencode": {"selected": true}
            }
          }
        }

    A missing namespace, or a missing host inside it, means the host is
    selected (the default is all three Hosts). Every exclusion must
    carry a non-empty reason; a reason on a selected host is malformed.
    Returns entries for all known hosts, selected by default.
    """
    prefix = f'{manifest_path}: extensions.{HOSTS_NAMESPACE}'
    declaration = {host: (True, None) for host in KNOWN_HOSTS}
    extensions = manifest.get('extensions')
    if extensions is None:
        return declaration
    if not isinstance(extensions, dict):
        raise ValueError(f'{prefix}: extensions must be an object')
    if HOSTS_NAMESPACE not in extensions:
        return declaration
    namespace = extensions[HOSTS_NAMESPACE]
    if not isinstance(namespace, dict):
        raise ValueError(f'{prefix}: must be an object')
    unknown = sorted(set(namespace) - {'hosts'})
    if unknown:
        raise ValueError(
            f'{prefix}: unknown key(s): {", ".join(unknown)}')
    hosts = namespace.get('hosts', {})
    if not isinstance(hosts, dict):
        raise ValueError(f'{prefix}.hosts: must be an object')
    for host, entry in hosts.items():
        host_prefix = f'{prefix}.hosts.{host}'
        if host not in KNOWN_HOSTS:
            raise ValueError(
                f'{host_prefix}: unknown host '
                f'(known hosts: {", ".join(KNOWN_HOSTS)})')
        if not isinstance(entry, dict):
            raise ValueError(
                f'{host_prefix}: must be an object with a boolean '
                '"selected" field')
        unknown = sorted(set(entry) - {'selected', 'reason'})
        if unknown:
            raise ValueError(
                f'{host_prefix}: unknown key(s): {", ".join(unknown)}')
        if 'selected' not in entry:
            raise ValueError(f'{host_prefix}.selected: required boolean')
        selected = entry['selected']
        if not isinstance(selected, bool):
            raise ValueError(f'{host_prefix}.selected: must be a boolean')
        if selected:
            if 'reason' in entry:
                raise ValueError(
                    f'{host_prefix}.reason: a reason is only allowed '
                    'for an excluded host')
            declaration[host] = (True, None)
        else:
            reason = entry.get('reason')
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(
                    f'{host_prefix}.reason: an excluded host requires '
                    'a non-empty reason string')
            declaration[host] = (False, reason)
    return declaration


def _selected_hosts(manifest, manifest_path):
    try:
        declaration = _hosts_declaration(manifest, manifest_path)
    except ValueError as exc:
        raise ValueError(_with_hint(str(exc), manifest_path)) from exc
    return {host for host, (selected, _reason) in declaration.items()
            if selected}


def _selected_hosts_for_dir(plugin_dir):
    """Selected hosts declared by the plugin in ``plugin_dir``."""
    plugin_dir = Path(plugin_dir)
    manifest_path = plugin_dir / 'plugin.json'
    return _selected_hosts(_read_object(manifest_path), manifest_path)


def discover_plugins(repo_root):
    """Plugin directory names under ``repo_root``, sorted by directory name.

    A plugin directory is a top-level directory containing a root
    ``plugin.json``; its manifest ``name`` must match the directory
    name. Declaration shape is validated eagerly so a malformed
    declaration fails naming its canonical manifest.
    """
    repo_root = Path(repo_root)
    names = []
    for child in sorted(repo_root.iterdir(), key=lambda path: path.name):
        if not child.is_dir() or not (child / 'plugin.json').is_file():
            continue
        manifest_path = child / 'plugin.json'
        try:
            _check_plugin_name(child.name)
        except ValueError as exc:
            raise ValueError(_with_hint(
                f'{manifest_path}: {exc}', manifest_path)) from exc
        manifest = _read_object(manifest_path)
        if manifest.get('name') != child.name:
            raise ValueError(_with_hint(
                f'{manifest_path}: manifest name '
                f'{manifest.get("name")!r} does not match plugin '
                f'directory {child.name!r}', manifest_path))
        _selected_hosts(manifest, manifest_path)
        names.append(child.name)
    return names


def _scan_selections(repo_root):
    """``(discovered names, {name: selected hosts})`` in sorted order."""
    repo_root = Path(repo_root)
    discovered = discover_plugins(repo_root)
    selections = {}
    for name in discovered:
        manifest_path = repo_root / name / 'plugin.json'
        selections[name] = _selected_hosts(
            _read_object(manifest_path), manifest_path)
    return discovered, selections


def _contains_skills(directory):
    if not directory.is_dir():
        return False
    try:
        if any(path.is_file() for path in directory.glob('*.md')):
            return True
        return any((child / 'SKILL.md').is_file()
                   for child in directory.iterdir() if child.is_dir())
    except OSError:
        return False


def _entry_for(plugin_dir, target, prefix):
    try:
        relative = target.resolve().relative_to(plugin_dir.resolve())
    except ValueError:
        return None
    return prefix + relative.as_posix()


def _qualifying_entry(plugin_dir, raw, prefix):
    """Plugin-relative entry for a declared skills path, or None."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    value = raw.strip()
    # Only local relative declarations can be anchored to the plugin.
    if value.startswith(('http://', 'https://', '~/', '/')):
        return None
    target = (plugin_dir / value).resolve()
    if not _contains_skills(target):
        return None
    return _entry_for(plugin_dir, target, prefix)


def _skills_entries(plugin_dir, manifests, prefix='./'):
    """Skills sources: declared paths first, then the on-disk skills/ root."""
    entries = []
    for manifest in manifests:
        entry = _qualifying_entry(plugin_dir, manifest.get('skills'), prefix)
        if entry and entry not in entries:
            entries.append(entry)
    fallback = _qualifying_entry(plugin_dir, './skills', prefix)
    if fallback and fallback not in entries:
        entries.append(fallback)
    return entries


def _mcp_declaration(plugin_dir, manifests):
    """MCP declaration for OpenCode translation.

    The canonical ``.mcp.json`` wins first (#31 derivation-source
    hazard): a host manifest pointing at a generated dialect file
    (``.mcp.claude.json``, or the portable ``mcp.json``) must never
    hijack this lookup, because those dialects are derived from the
    canonical file, not the other way round. Manifest-pointed files
    other than the Claude derivative remain a fallback for plugins
    with no canonical file, then the portable ``mcp.json`` (legacy
    foreign-repo layout). The Claude derivative is never an
    OpenCode source.
    """
    candidates = ['.mcp.json']
    for manifest in manifests:
        declared = manifest.get('mcpServers')
        if isinstance(declared, str) and declared.strip():
            declared = declared.strip()
            if Path(declared).name == CLAUDE_MCP_FILENAME:
                continue
            candidates.append(declared)
    candidates.extend(('.mcp.json', 'mcp.json'))
    seen = set()
    for candidate in candidates:
        if candidate in seen or candidate.startswith(('http://', 'https://', '~/', '/')):
            continue
        seen.add(candidate)
        path = (plugin_dir / candidate).resolve()
        if path.is_relative_to(plugin_dir.resolve()) and path.is_file():
            return _read_object(path)
    return {}


def _translate_plugin_root(value, prefix):
    """Substitute the host ``${PLUGIN_ROOT}`` placeholder with ``prefix``.

    ``prefix`` is the path anchoring for the artifact being built: ``./``
    for a per-plugin config (so the placeholder becomes ``.`` and
    ``${PLUGIN_ROOT}/scripts/entrypoint.py`` becomes
    ``./scripts/entrypoint.py``), or a longer plugin-relative prefix for
    an aggregating config. OpenCode does not expand shell-style ``$VAR``
    placeholders, so any placeholder left over is untranslatable.
    """
    root = prefix.rstrip('/') or '/'
    return value.replace('${PLUGIN_ROOT}', root)


def _translate_mcp_server(name, declaration, prefix='./'):
    if not isinstance(declaration, dict):
        raise ValueError(f'mcp.servers.{name}: expected a JSON object')
    url = declaration.get('url')
    if isinstance(url, str) and url:
        # `http`/`streamable-http` both map to V2 remote. Emit no oauth or
        # headers: OAuth is OpenCode's default (sign in via /mcps) and no
        # source declaration in scope carries credentials.
        return {'type': 'remote', 'url': url}
    command = declaration.get('command')
    if isinstance(command, str) and command:
        args = declaration.get('args') or []
        if not isinstance(args, list) or \
                any(not isinstance(arg, str) for arg in args):
            raise ValueError(f'mcp.servers.{name}.args must be an array of strings')
        translated = [_translate_plugin_root(part, prefix)
                      for part in (command, *args)]
        entry = {'type': 'local', 'command': translated}
        cwd = declaration.get('cwd')
        if cwd is not None:
            if not isinstance(cwd, str) or not cwd:
                raise ValueError(f'mcp.servers.{name}.cwd must be a nonempty string')
            entry['cwd'] = _translate_plugin_root(cwd, prefix)
            # OpenCode resolves a relative command path against the
            # server's cwd, not against the directory holding the
            # config. A translated root-aggregation entry such as
            # command ./<plugin>/scripts/entrypoint.py
            # with cwd ./<plugin> would double the plugin
            # segment and not exist. Rebase any command part that
            # lives under cwd onto cwd-relative form
            # (./scripts/entrypoint.py); per-plugin entries carry
            # cwd '.' and need no rebasing.
            cwd_relative = entry['cwd']
            if cwd_relative.startswith('./'):
                cwd_relative = cwd_relative[2:]
            if cwd_relative and cwd_relative != '.':
                rebased = []
                for part in entry['command']:
                    relative = part[2:] if part.startswith('./') else None
                    if relative is not None and \
                            (relative == cwd_relative or
                             relative.startswith(cwd_relative + '/')):
                        remainder = relative[len(cwd_relative):].lstrip('/')
                        part = f'./{remainder}' if remainder else '.'
                    rebased.append(part)
                entry['command'] = rebased
        env = declaration.get('env')
        if env is not None:
            if not isinstance(env, dict) or any(
                    not isinstance(key, str) or not key or
                    not isinstance(value, str)
                    for key, value in env.items()):
                raise ValueError(
                    f'mcp.servers.{name}.env must be a '
                    'string-to-string object')
            entry['environment'] = {
                key: _translate_plugin_root(value, prefix)
                for key, value in env.items()}
        # Every local server gets the same generous startup budget: a
        # first launch may have to download/install the server (npx) or
        # bootstrap a private runtime (a pip install can take minutes),
        # far beyond OpenCode's 30s default.
        entry['timeout'] = {'startup': LOCAL_STARTUP_TIMEOUT_MS}
        if any('${' in part for part in entry['command']) or \
                '${' in entry.get('cwd', ''):
            raise ValueError(
                f'mcp.servers.{name}: untranslatable host placeholder '
                'in command or cwd')
        if any('${' in value
               for value in entry.get('environment', {}).values()):
            raise ValueError(
                f'mcp.servers.{name}: untranslatable host placeholder '
                'in environment')
        return entry
    raise ValueError(f'mcp.servers.{name}: expected a command or url')


def _mcp_servers(plugin_dir, manifests, prefix='./'):
    """Translate .mcp.json/mcp.json declarations to V2 mcp.servers entries."""
    declaration = _mcp_declaration(plugin_dir, manifests)
    servers = declaration.get('mcpServers')
    if servers is None:
        return {}
    if not isinstance(servers, dict):
        raise ValueError(f'{plugin_dir}: mcpServers must be an object')
    translated = {}
    for name, server in servers.items():
        try:
            translated[name] = _translate_mcp_server(name, server, prefix)
        except ValueError as exc:
            raise ValueError(f'{plugin_dir}: {exc}') from exc
    return translated


_PLACEHOLDER = re.compile(r'\$\{([^}]*)\}')


def _canonical_mcp_servers(plugin_dir):
    """``mcpServers`` from ``<plugin>/.mcp.json`` directly, or None.

    The source is pinned to the canonical file itself (#31): it is
    never resolved through manifest-pointed candidates, which could
    select the generated ``.mcp.claude.json`` or portable ``mcp.json``
    derivatives and silently derive dialects from dialects.
    """
    plugin_dir = Path(plugin_dir)
    path = plugin_dir / CANONICAL_MCP_FILENAME
    if not path.is_file():
        return None
    declaration = _read_object(path)
    unknown = sorted(set(declaration) - {'mcpServers', '$schema'})
    if unknown:
        raise ValueError(
            f'{path}: unknown top-level key(s): {", ".join(unknown)} '
            '(canonical MCP declaration may only carry mcpServers)')
    servers = declaration.get('mcpServers')
    if not isinstance(servers, dict) or not servers:
        raise ValueError(f'{path}: mcpServers must be a nonempty object')
    return servers


def _check_mcp_placeholders(value, prefix, field):
    """Only ``${PLUGIN_ROOT}`` may appear in canonical MCP strings."""
    tokens = _PLACEHOLDER.findall(value)
    if value.count('${') != len(tokens):
        raise ValueError(f'{prefix}: malformed placeholder in {field}')
    for token in tokens:
        if token != 'PLUGIN_ROOT':
            raise ValueError(
                f"{prefix}: unknown placeholder '${{{token}}}' in "
                f'{field} (canonical MCP dialect only allows '
                '${PLUGIN_ROOT})')


def _is_relative_path_arg(arg):
    """Whether an arg is a plugin-relative path rather than a flag,
    package spec, URL, absolute path, or placeholder-anchored path."""
    if arg.startswith('-') or '://' in arg:
        return False
    if arg in ('.', '..') or arg.startswith(('./', '../')):
        return True
    if '${' in arg or arg.startswith('/'):
        return False
    if '/' in arg:
        return True
    # Bare filename (server.py, entrypoint.mjs); package specs carry
    # an '@' version and flags start with '-'.
    return '@' not in arg and re.fullmatch(
        r'[A-Za-z0-9_.-]+\.[A-Za-z0-9]+', arg) is not None


def _validated_mcp_server(plugin_dir, name, server):
    """Classify a canonical server as 'local' or 'remote', failing
    loud (naming the plugin and server) on anything the generated
    dialects cannot represent: unknown server keys (oauth,
    headersHelper, headers, env_vars, bearer fields, ...), ws/other
    transports, placeholders in command/url, unknown placeholder
    names, and relative args combined with a non-default cwd.
    """
    prefix = f'{plugin_dir}: mcpServers.{name}'
    if not isinstance(name, str) or not name:
        raise ValueError(f'{plugin_dir}: mcpServers keys must be '
                         'nonempty strings')
    if not isinstance(server, dict):
        raise ValueError(f'{prefix}: expected a JSON object')
    server_type = server.get('type')
    if server_type is not None and server_type not in (
            'stdio', 'http', 'streamable-http'):
        raise ValueError(
            f'{prefix}: unsupported server type {server_type!r} (ws '
            'and other non-stdio/http transports cannot be '
            'represented in generated MCP dialects)')
    has_url = 'url' in server
    has_command = 'command' in server
    if has_url and has_command:
        raise ValueError(
            f'{prefix}: server carries both url and command')
    if has_url:
        unknown = sorted(set(server) - {'type', 'url'})
        if unknown:
            raise ValueError(
                f'{prefix}: server field(s) {", ".join(unknown)} '
                'cannot be represented in generated MCP dialects '
                '(supported remote fields: type, url)')
        if server_type == 'stdio':
            raise ValueError(
                f'{prefix}: type "stdio" with a url is not a remote '
                'MCP server')
        url = server['url']
        if not isinstance(url, str) or not url:
            raise ValueError(f'{prefix}: url must be a nonempty string')
        if '${' in url:
            raise ValueError(
                f'{prefix}: placeholder in url cannot be represented '
                'in generated MCP dialects (placeholders are only '
                'preserved in args/env/cwd)')
        return 'remote'
    if not has_command:
        raise ValueError(f'{prefix}: expected a command or url')
    unknown = sorted(set(server) - {'type', 'command', 'args', 'env',
                                    'cwd'})
    if unknown:
        raise ValueError(
            f'{prefix}: server field(s) {", ".join(unknown)} cannot '
            'be represented in generated MCP dialects (supported '
            'stdio fields: type, command, args, env, cwd)')
    if server_type in ('http', 'streamable-http'):
        raise ValueError(
            f'{prefix}: remote type {server_type!r} with a command '
            'is not a local MCP server')
    command = server['command']
    if not isinstance(command, str) or not command:
        raise ValueError(f'{prefix}: command must be a nonempty string')
    if '${' in command:
        raise ValueError(
            f'{prefix}: placeholder in command cannot be represented '
            'in generated MCP dialects (${PLUGIN_ROOT} is only '
            'preserved in args/env/cwd)')
    args = server.get('args', [])
    if not isinstance(args, list) or \
            any(not isinstance(arg, str) for arg in args):
        raise ValueError(f'{prefix}: args must be an array of strings')
    for arg in args:
        _check_mcp_placeholders(arg, prefix, 'args')
    if 'env' in server:
        env = server['env']
        if not isinstance(env, dict) or any(
                not isinstance(key, str) or not key or
                not isinstance(value, str)
                for key, value in env.items()):
            raise ValueError(
                f'{prefix}: env must be a string-to-string object')
        for key, value in env.items():
            if '${' in key:
                raise ValueError(
                    f'{prefix}: placeholder in env key {key!r}')
            _check_mcp_placeholders(value, prefix, 'env')
    if 'cwd' in server:
        cwd = server['cwd']
        if not isinstance(cwd, str) or not cwd:
            raise ValueError(f'{prefix}: cwd must be a nonempty string')
        _check_mcp_placeholders(cwd, prefix, 'cwd')
        relative = [arg for arg in args if _is_relative_path_arg(arg)]
        if relative and cwd not in ('${PLUGIN_ROOT}', '.', './'):
            raise ValueError(
                f'{prefix}: relative args {relative} combined with '
                f'non-default cwd {cwd!r} cannot be represented in '
                'generated MCP dialects (the Claude dialect drops '
                'cwd, and portable consumers must not guess the '
                'base for relative args)')
    return 'local'


def _derive_portable_server(plugin_dir, name, server):
    """Portable (Codex) spelling of one canonical server."""
    if _validated_mcp_server(plugin_dir, name, server) == 'remote':
        return {'type': 'streamable-http', 'url': server['url']}
    derived = {'type': 'stdio', 'command': server['command']}
    if 'args' in server:
        derived['args'] = list(server['args'])
    if 'env' in server:
        derived['env'] = dict(server['env'])
    if 'cwd' in server:
        derived['cwd'] = server['cwd']
    return derived


def _derive_claude_server(plugin_dir, name, server):
    """Claude spelling of one canonical server: every server is
    redeclared, ``${PLUGIN_ROOT}`` becomes
    ``${CLAUDE_PLUGIN_ROOT}`` (args/env only; command/url carry no
    placeholders), ``cwd`` is dropped, ``http`` stays ``http``, and
    stdio ``type`` presence is preserved from the canonical file.
    """
    if _validated_mcp_server(plugin_dir, name, server) == 'remote':
        return {'type': 'http', 'url': server['url']}
    derived = {}
    if 'type' in server:
        derived['type'] = 'stdio'
    derived['command'] = server['command']
    if 'args' in server:
        derived['args'] = [
            arg.replace('${PLUGIN_ROOT}', '${CLAUDE_PLUGIN_ROOT}')
            for arg in server['args']]
    if 'env' in server:
        derived['env'] = {
            key: value.replace('${PLUGIN_ROOT}',
                               '${CLAUDE_PLUGIN_ROOT}')
            for key, value in server['env'].items()}
    return derived


def build_portable_mcp(plugin_dir):
    """Portable ``mcp.json`` document for a plugin, or None when the
    plugin has no canonical ``.mcp.json``."""
    servers = _canonical_mcp_servers(plugin_dir)
    if servers is None:
        return None
    return {
        '$schema': MCP_SCHEMA_URL,
        'mcpServers': {
            name: _derive_portable_server(plugin_dir, name, server)
            for name, server in servers.items()},
    }


def build_claude_mcp(plugin_dir):
    """Claude ``.mcp.claude.json`` document for a plugin, or None
    when the plugin has no canonical ``.mcp.json`` or is not
    selected on Claude Code."""
    servers = _canonical_mcp_servers(plugin_dir)
    if servers is None:
        return None
    plugin_dir = Path(plugin_dir)
    manifest_path = plugin_dir / 'plugin.json'
    if 'claude' not in _selected_hosts(
            _read_object(manifest_path), manifest_path):
        return None
    return {
        'mcpServers': {
            name: _derive_claude_server(plugin_dir, name, server)
            for name, server in servers.items()},
    }


def _plugin_entries(plugin_dir, manifests, prefix='./'):
    """Entry for an OpenCode TypeScript package, when present.

    Structural detection (#29, generalizing the earlier single-plugin
    precedent): any OpenCode-selected plugin with
    ``opencode/package.json`` is an OpenCode plugin package; every
    other plugin is exposed by configuration alone. Callers guarantee
    OpenCode selection (``build_plugin_config`` refuses excluded
    plugins before deriving entries).
    """
    package_dir = plugin_dir / 'opencode'
    if not (package_dir / 'package.json').is_file():
        return []
    entry = _entry_for(plugin_dir, package_dir, prefix)
    return [entry] if entry else []


_GENERATED_KEYS = frozenset({'$schema', 'skills', 'mcp', 'plugins'})
# Permitted keys are exactly what _translate_mcp_server emits: local
# entries carry type/command, an optional cwd, an optional environment
# (translated from canonical env; no included plugin emits one today), and the
# timeout _translate_mcp_server always sets; remote entries carry only
# type/url. Anything else is a generator bug, not a config feature.
_LOCAL_MCP_KEYS = frozenset({
    'type', 'command', 'cwd', 'environment', 'timeout'})
_REMOTE_MCP_KEYS = frozenset({'type', 'url'})
_LOCAL_TIMEOUT_KEYS = frozenset({'startup'})


def validate_opencode_config(config, plugin_dir=None, path_prefix='./'):
    """Check a derived config against the published schema's emitted subset.

    Mirrors https://opencode.ai/config.json for the keys this generator may
    emit: ``skills`` in array form only, V2 ``mcp.servers`` Encoded entries
    (local: type/command/cwd/environment/timeout; remote: type/url), and
    ``plugins`` string entries only (the object form is never emitted).
    Returns errors (empty when valid); skills paths must also resolve
    inside the plugin.
    """
    errors = []
    if not isinstance(config, dict):
        return ['config must be a JSON object']
    for key in config:
        if key not in _GENERATED_KEYS:
            errors.append(f'generator must not emit unknown key: {key}')
    if config.get('$schema') != OPENCODE_SCHEMA:
        errors.append(f'$schema must be {OPENCODE_SCHEMA}')
    skills = config.get('skills')
    if skills is not None:
        if not isinstance(skills, list) or not skills:
            errors.append('skills must be a nonempty array of strings')
            skills = []
        elif any(not isinstance(entry, str) or not entry for entry in skills):
            errors.append('skills entries must be nonempty strings')
        string_entries = [entry for entry in skills if isinstance(entry, str)]
        if len(set(string_entries)) != len(string_entries):
            errors.append('skills entries must not repeat')
        if plugin_dir is not None:
            for entry in skills:
                if not isinstance(entry, str) or not entry.startswith(path_prefix):
                    errors.append(f'skills entry is not {path_prefix}-relative: {entry}')
                    continue
                target = (Path(plugin_dir) / entry[len(path_prefix):]).resolve()
                if not target.is_relative_to(Path(plugin_dir).resolve()):
                    errors.append(f'skills entry escapes plugin: {entry}')
                elif not _contains_skills(target):
                    errors.append(f'skills entry has no skills: {entry}')
    servers = config.get('mcp', {}).get('servers') if isinstance(config.get('mcp'), dict) else None
    if 'mcp' in config:
        if not isinstance(config['mcp'], dict) or set(config['mcp']) - {'servers'}:
            errors.append('mcp may only carry servers')
        if not isinstance(servers, dict) or not servers:
            errors.append('mcp.servers must be a nonempty object')
        else:
            for name, server in servers.items():
                if not isinstance(server, dict):
                    errors.append(f'mcp.servers.{name} must be an object')
                elif server.get('type') == 'local':
                    if set(server) - _LOCAL_MCP_KEYS:
                        errors.append(f'mcp.servers.{name} has unknown keys')
                    command = server.get('command')
                    if not isinstance(command, list) or not command or \
                            any(not isinstance(part, str) or not part for part in command):
                        errors.append(f'mcp.servers.{name}.command must be a nonempty string array')
                    if 'cwd' in server and \
                            (not isinstance(server['cwd'], str) or not server['cwd']):
                        errors.append(f'mcp.servers.{name}.cwd must be a nonempty string')
                    if 'environment' in server:
                        environment = server['environment']
                        if not isinstance(environment, dict) or \
                                any(not isinstance(key, str) or not key or
                                    not isinstance(value, str)
                                    for key, value in environment.items()):
                            errors.append(
                                f'mcp.servers.{name}.environment must be a '
                                'string-to-string object')
                    timeout = server.get('timeout')
                    if not isinstance(timeout, dict) or \
                            set(timeout) - _LOCAL_TIMEOUT_KEYS or \
                            not isinstance(timeout.get('startup'), int) or \
                            isinstance(timeout.get('startup'), bool) or \
                            timeout.get('startup', 0) <= 0:
                        errors.append(
                            f'mcp.servers.{name}.timeout must carry only a '
                            'positive-int startup')
                elif server.get('type') == 'remote':
                    if set(server) - _REMOTE_MCP_KEYS:
                        errors.append(f'mcp.servers.{name} has unknown keys')
                    if not isinstance(server.get('url'), str) or not server.get('url'):
                        errors.append(f'mcp.servers.{name}.url must be a nonempty string')
                else:
                    errors.append(f'mcp.servers.{name}.type must be local or remote')
    plugins = config.get('plugins')
    if plugins is not None:
        if not isinstance(plugins, list) or not plugins:
            errors.append('plugins must be a nonempty array')
        else:
            for entry in plugins:
                # The generator emits string entries only; the schema's
                # {package, options} object form is never generated.
                if not isinstance(entry, str) or not entry:
                    errors.append('plugins entries must be nonempty strings')
    if not skills and not servers and not plugins:
        errors.append('config exposes no skills, MCP servers, or plugins')
    return errors


def build_plugin_config(plugin_dir, path_prefix='./'):
    """Derived OpenCode configuration for one plugin directory."""
    plugin_dir = Path(plugin_dir)
    manifests = load_manifests(plugin_dir)
    name = manifests[0].get('name')
    manifest_path = plugin_dir / 'plugin.json'
    if not isinstance(name, str) or not name:
        raise ValueError(f'{manifest_path}: invalid plugin name')
    try:
        declaration = _hosts_declaration(manifests[0], manifest_path)
    except ValueError as exc:
        raise ValueError(_with_hint(str(exc), manifest_path)) from exc
    selected, reason = declaration['opencode']
    if not selected:
        raise ValueError(_with_hint(
            f'{manifest_path}: extensions.{HOSTS_NAMESPACE}'
            f'.hosts.opencode excludes OpenCode ({reason})',
            manifest_path))
    config = {'$schema': OPENCODE_SCHEMA}
    skills = _skills_entries(plugin_dir, manifests, path_prefix)
    if skills:
        config['skills'] = skills
    servers = _mcp_servers(plugin_dir, manifests, path_prefix)
    if servers:
        config['mcp'] = {'servers': servers}
    plugins = _plugin_entries(plugin_dir, manifests, path_prefix)
    if plugins:
        config['plugins'] = plugins
    errors = validate_opencode_config(config, plugin_dir, path_prefix)
    if errors:
        raise ValueError(f'{plugin_dir}: ' + '; '.join(errors))
    return config


def build_root_config(repo_root, plugin_names):
    """Root convenience configuration aggregating the given plugins.

    Each plugin's config is derived with a ``./<plugin>/`` path prefix,
    so skills sources, local MCP commands/cwd (including translated
    ``${PLUGIN_ROOT}`` entrypoints), and any TypeScript plugin entry
    are all repo-root-relative. Duplicate MCP server names across
    plugins are refused rather than silently overwritten.
    """
    repo_root = Path(repo_root)
    skills = []
    servers = {}
    plugins = []
    seen = set()
    for name in plugin_names:
        if name in seen:
            continue
        seen.add(name)
        _check_plugin_name(name)
        per_plugin = build_plugin_config(
            repo_root / name, path_prefix=f'./{name}/')
        skills.extend(per_plugin.get('skills', []))
        for server_name, server in \
                per_plugin.get('mcp', {}).get('servers', {}).items():
            if server_name in servers:
                raise ValueError(
                    f'{repo_root}: duplicate mcp server name '
                    f'{server_name!r} in root aggregation')
            servers[server_name] = server
        plugins.extend(per_plugin.get('plugins', []))
    config = {'$schema': OPENCODE_SCHEMA}
    if skills:
        config['skills'] = skills
    if servers:
        config['mcp'] = {'servers': servers}
    if plugins:
        config['plugins'] = plugins
    errors = validate_opencode_config(config, repo_root, './')
    if errors:
        raise ValueError(f'{repo_root}: ' + '; '.join(errors))
    return config


def _root_interface(manifest):
    extensions = manifest.get('extensions')
    if not isinstance(extensions, dict):
        return {}
    com_openai = extensions.get('com.openai')
    if not isinstance(com_openai, dict):
        return {}
    interface = com_openai.get('interface')
    return interface if isinstance(interface, dict) else {}


def _codex_category(manifest, manifest_path, existing_entry=None):
    """Root interface category; an existing entry's category is the
    merge fallback when the root manifest carries none."""
    category = _root_interface(manifest).get('category')
    if isinstance(category, str) and category.strip():
        return category
    if existing_entry is not None:
        existing = existing_entry.get('category')
        if isinstance(existing, str) and existing.strip():
            return existing
    raise ValueError(_with_hint(
        f'{manifest_path}: extensions.com.openai.interface.category '
        'is required for the generated Codex catalog entry',
        manifest_path))


def _claude_fallback_description(manifest, manifest_path):
    """Description for a brand-new Claude entry: the root interface
    ``shortDescription``, else the root ``description``."""
    short = _root_interface(manifest).get('shortDescription')
    if isinstance(short, str) and short.strip():
        return short
    description = manifest.get('description')
    if isinstance(description, str) and description.strip():
        return description
    raise ValueError(_with_hint(
        f'{manifest_path}: extensions.com.openai.interface.'
        'shortDescription (or description) is required for the '
        'generated Claude catalog entry', manifest_path))


def _load_catalog(catalog_path):
    if not catalog_path.is_file():
        raise ValueError(_with_hint(
            f'{catalog_path}: missing marketplace catalog (catalogs '
            'are merged into the existing file, not recreated, so '
            'hand-written entry text cannot be lost)'))
    catalog = _read_object(catalog_path)
    entries = catalog.get('plugins')
    if not isinstance(entries, list):
        raise ValueError(_with_hint(
            f'{catalog_path}: plugins must be an array'))
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or \
                not isinstance(entry.get('name'), str) or \
                not entry['name']:
            raise ValueError(_with_hint(
                f'{catalog_path}: every catalog entry must be an '
                'object with a nonempty name'))
        if entry['name'] in seen:
            raise ValueError(_with_hint(
                f"{catalog_path}: duplicate catalog entry for "
                f"{entry['name']!r}"))
        seen.add(entry['name'])
    return catalog


def _merge_catalog(repo_root, catalog_path, discovered, selections, host,
                   update_existing, make_new):
    """Existing catalog with membership from declarations.

    Existing entries keep their order and text (template fields are
    re-asserted by ``update_existing``); deselected or unknown entries
    are dropped; entries for newly selected plugins are appended in
    scan (sorted) order. Top-level keys are preserved untouched.
    """
    catalog = _load_catalog(Path(repo_root) / catalog_path)
    wanted = {name for name in discovered if host in selections[name]}
    merged = []
    seen = set()
    for entry in catalog['plugins']:
        if entry['name'] not in wanted:
            continue
        updated = copy.deepcopy(entry)
        update_existing(updated, entry['name'])
        merged.append(updated)
        seen.add(entry['name'])
    for name in discovered:
        if name in wanted and name not in seen:
            merged.append(make_new(name))
    result = dict(catalog)
    result['plugins'] = merged
    return result


def _build_codex_catalog(repo_root, discovered, selections):
    repo_root = Path(repo_root)

    def manifest_for(name):
        path = repo_root / name / 'plugin.json'
        return _read_object(path), path

    def update_existing(entry, name):
        manifest, manifest_path = manifest_for(name)
        entry['source'] = {'source': 'local', 'path': f'./{name}'}
        entry['policy'] = copy.deepcopy(CODEX_CATALOG_POLICY)
        entry['category'] = _codex_category(
            manifest, manifest_path, entry)

    def make_new(name):
        manifest, manifest_path = manifest_for(name)
        return {
            'name': name,
            'source': {'source': 'local', 'path': f'./{name}'},
            'policy': copy.deepcopy(CODEX_CATALOG_POLICY),
            'category': _codex_category(manifest, manifest_path),
        }

    return _merge_catalog(repo_root, CODEX_CATALOG_PATH, discovered,
                          selections, 'codex', update_existing, make_new)


def _build_claude_catalog(repo_root, discovered, selections):
    repo_root = Path(repo_root)

    def update_existing(entry, name):
        entry['source'] = f'./{name}'

    def make_new(name):
        manifest_path = repo_root / name / 'plugin.json'
        manifest = _read_object(manifest_path)
        return {
            'name': name,
            'source': f'./{name}',
            'description': _claude_fallback_description(
                manifest, manifest_path),
        }

    return _merge_catalog(repo_root, CLAUDE_CATALOG_PATH, discovered,
                          selections, 'claude', update_existing, make_new)


def _stale_generated_files(repo_root, discovered, selections):
    """Generated artifacts scan mode no longer owns.

    Returns ``(path, reason, hint_path)`` triples: a per-plugin
    ``opencode.json`` left behind for an OpenCode-excluded plugin; a
    portable ``mcp.json`` whose canonical ``.mcp.json`` is gone; and
    a ``.mcp.claude.json`` for a Claude-excluded plugin or whose
    canonical ``.mcp.json`` is gone.
    """
    repo_root = Path(repo_root)
    stale = []
    for name in discovered:
        plugin_dir = repo_root / name
        selected = selections[name]
        manifest_path = plugin_dir / 'plugin.json'
        canonical_path = plugin_dir / CANONICAL_MCP_FILENAME
        canonical = canonical_path.is_file()
        if 'opencode' not in selected:
            path = plugin_dir / OUTPUT_FILENAME
            if path.is_file():
                stale.append((
                    path,
                    'generated config for an OpenCode-excluded plugin',
                    manifest_path))
        portable = plugin_dir / PORTABLE_MCP_FILENAME
        if portable.is_file() and not canonical:
            stale.append((
                portable,
                'generated portable MCP derivative whose canonical '
                '.mcp.json is missing',
                canonical_path))
        claude = plugin_dir / CLAUDE_MCP_FILENAME
        if claude.is_file() and (not canonical or 'claude' not in selected):
            if not canonical:
                stale.append((
                    claude,
                    'generated Claude MCP derivative whose canonical '
                    '.mcp.json is missing',
                    canonical_path))
            else:
                stale.append((
                    claude,
                    'generated Claude MCP derivative for a '
                    'Claude-excluded plugin',
                    manifest_path))
    return stale


def _includes_root(plugin_names, include_root):
    """Root aggregation is a full-set (scan-mode) artifact.

    ``plugin_names=None`` means scan mode. An explicit ``include_root``
    always wins, preserving the programmatic escape hatch.
    """
    if include_root is not None:
        return include_root
    return plugin_names is None


def render_config(config):
    return json.dumps(config, indent=2, ensure_ascii=False) + '\n'


def _rendered_configs(repo_root, plugin_names, include_root=None):
    """``{path: text}`` for every artifact this run owns.

    Scan mode (``plugin_names is None``) owns the OpenCode-selected
    per-plugin configs, the root aggregate, both merged catalogs,
    portable ``mcp.json`` for every MCP plugin (regardless of
    OpenCode selection), and ``.mcp.claude.json`` for every
    Claude-selected MCP plugin. A partial run owns only the named
    plugins' configs and their MCP derivatives.
    """
    repo_root = Path(repo_root)
    scan = plugin_names is None
    if scan:
        discovered, selections = _scan_selections(repo_root)
        names = [name for name in discovered
                 if 'opencode' in selections[name]]
        mcp_names = discovered
    else:
        names = list(plugin_names)
        mcp_names = names
    rendered = {}
    # MCP derivatives are rendered (and therefore validated) first,
    # so an unmappable canonical server fails naming the plugin and
    # server instead of surfacing as an OpenCode translation error.
    for name in mcp_names:
        _check_plugin_name(name)
        plugin_dir = repo_root / name
        portable = build_portable_mcp(plugin_dir)
        if portable is not None:
            rendered[plugin_dir / PORTABLE_MCP_FILENAME] = render_config(
                portable)
        claude = build_claude_mcp(plugin_dir)
        if claude is not None:
            rendered[plugin_dir / CLAUDE_MCP_FILENAME] = render_config(
                claude)
    for name in names:
        _check_plugin_name(name)
        plugin_dir = repo_root / name
        rendered[plugin_dir / OUTPUT_FILENAME] = render_config(
            build_plugin_config(plugin_dir))
    if _includes_root(plugin_names, include_root):
        rendered[repo_root / OUTPUT_FILENAME] = render_config(
            build_root_config(repo_root, names))
    if scan:
        rendered[repo_root / CODEX_CATALOG_PATH] = render_config(
            _build_codex_catalog(repo_root, discovered, selections))
        rendered[repo_root / CLAUDE_CATALOG_PATH] = render_config(
            _build_claude_catalog(repo_root, discovered, selections))
    return rendered


def generate(repo_root, plugin_names, include_root=None):
    """Write generated artifacts; returns the paths written.

    ``plugin_names=None`` scans plugin directories (see
    ``_rendered_configs``) and also removes stale generated files
    (see ``_stale_generated_files``). Stale files are removed after a
    first successful render and the artifacts are then re-rendered,
    so removing a portable ``mcp.json`` that was the legacy OpenCode
    fallback source converges in a single run.
    """
    repo_root = Path(repo_root)
    rendered = _rendered_configs(repo_root, plugin_names, include_root)
    if plugin_names is None:
        discovered, selections = _scan_selections(repo_root)
        stale = _stale_generated_files(repo_root, discovered, selections)
        if stale:
            for path, _reason, _hint in stale:
                path.unlink()
            rendered = _rendered_configs(
                repo_root, plugin_names, include_root)
    for path, text in rendered.items():
        path.write_text(text, encoding='utf-8')
    return list(rendered)


def _drift_hint(path, repo_root):
    """Canonical-manifest hint for a drifted artifact path."""
    try:
        relative = Path(path).relative_to(Path(repo_root))
    except ValueError:
        return _hint_suffix()
    if len(relative.parts) == 2 and \
            relative.parts[1] == OUTPUT_FILENAME:
        return _hint_suffix(
            Path(repo_root) / relative.parts[0] / 'plugin.json')
    if len(relative.parts) == 2 and relative.parts[1] in (
            PORTABLE_MCP_FILENAME, CLAUDE_MCP_FILENAME):
        # MCP derivatives derive from the canonical .mcp.json.
        return _hint_suffix(
            Path(repo_root) / relative.parts[0]
            / CANONICAL_MCP_FILENAME)
    if len(relative.parts) == 1 and \
            relative.parts[0] == OUTPUT_FILENAME:
        return _hint_suffix()
    # Marketplace catalogs: membership comes from every plugin's
    # declaration, so name the declaration location.
    if relative.parts[:1] in (('.agents',), ('.claude-plugin',)):
        return (f' (edit the Selected hosts declaration '
                f'(extensions.{HOSTS_NAMESPACE}.hosts) in the relevant '
                f'plugin.json; run {REGEN_COMMAND})')
    return _hint_suffix()


def find_drift(repo_root, plugin_names, include_root=None):
    """Committed-vs-regenerated differences; empty when in sync.

    Every drift line names the canonical manifest to edit and the
    regeneration command. In scan mode stale generated files (see
    ``_stale_generated_files``) are drift too.
    """
    repo_root = Path(repo_root)
    try:
        rendered = _rendered_configs(repo_root, plugin_names, include_root)
    except (OSError, ValueError) as exc:
        # A generation failure is drift: the committed artifacts cannot
        # be regenerated from the current manifests.
        return [_with_hint(str(exc))]
    drift = []
    for path, text in rendered.items():
        hint = _drift_hint(path, repo_root)
        if not path.is_file():
            drift.append(f'{path}: missing generated config{hint}')
            continue
        try:
            committed = path.read_text(encoding='utf-8')
        except (OSError, ValueError) as exc:
            drift.append(
                f'{path}: unreadable generated config: {exc}{hint}')
            continue
        if committed != text:
            drift.append(f'{path}: differs from generated config{hint}')
    if plugin_names is None:
        try:
            discovered, selections = _scan_selections(repo_root)
        except (OSError, ValueError) as exc:
            drift.append(_with_hint(str(exc)))
        else:
            for path, reason, hint_path in _stale_generated_files(
                    repo_root, discovered, selections):
                drift.append(
                    f'{path}: stale {reason}{_hint_suffix(hint_path)}')
    return drift


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugins', nargs='*', default=None,
                        help='plugin directory names (default: scan '
                             'plugin directories and generate the full set, '
                             'including the root convenience config and '
                             'both marketplace catalogs)')
    parser.add_argument('--repo-root', type=Path,
                        default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check', action='store_true',
                        help='verify committed artifacts match regeneration; '
                             'exit 1 on drift without writing')
    args = parser.parse_args(argv)
    # argparse turns a None default for nargs='*' into []; no plugin
    # names on the command line means scan mode (None internally).
    plugins = args.plugins or None
    if not args.repo_root.is_dir():
        parser.error('repository root must be a directory')
    if args.check:
        try:
            drift = find_drift(args.repo_root, plugins)
        except (OSError, ValueError) as exc:
            print(_with_hint(str(exc)), file=sys.stderr)
            return 1
        if drift:
            for line in drift:
                print(line, file=sys.stderr)
            return 1
        if plugins is None:
            print('generated OpenCode configs are in sync '
                  '(including marketplace catalogs and MCP derivatives)')
        else:
            print('generated OpenCode configs are in sync')
        return 0
    try:
        written = generate(args.repo_root, plugins)
    except (OSError, ValueError) as exc:
        print(_with_hint(str(exc)), file=sys.stderr)
        return 1
    for path in written:
        print(f'wrote {path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
