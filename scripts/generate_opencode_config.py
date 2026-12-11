#!/usr/bin/env python3
"""Generate per-plugin OpenCode configuration from Agent Plugins manifests.

The Agent Plugins manifests (canonical root ``plugin.json`` plus any host
manifests) remain the single source of truth. This generator derives one
committed ``opencode.json`` per selected plugin, with plugin-relative paths,
so OpenCode support cannot silently drift from the manifests.

Ticket #17 scope: the ``gog`` pilot, skills entries only. Ticket #20 widens
the default set to the remaining skills-glue plugins; ticket #18 adds the
MCP-bearing batch (``figma-ui``, ``mattermost-jala``, ``metabase-jala``);
ticket #19 adds the own-MCP-server plugin (``google-play-console``), whose
``${PLUGIN_ROOT}`` placeholders translate to plugin-relative paths; ticket
#21 emits the scheduler TypeScript plugin entry via ``_plugin_entries``
for the ``scheduler`` plugin only. Ticket #22 adds scheduler to the
default set (15 included plugins, office excluded) and emits a root
convenience ``opencode.json`` aggregating that full set with
repo-root-relative paths, built by merging per-plugin configs derived
with a ``./<plugin>/`` path prefix.

Usage:
    python3 scripts/generate_opencode_config.py [--check] [PLUGIN ...]
    python3 scripts/generate_opencode_config.py --repo-root DIR --check sample

With no plugin names, the default set (all 15 included plugins) is
generated, together with the root convenience configuration. The root
file is a full-set artifact: it is emitted and checked only when the
full default set is being generated, so a partial run such as
``--check scheduler`` verifies just that plugin's config. ``--check``
regenerates in memory and exits 1 if a committed config is missing or
stale.
"""
import argparse
import json
from pathlib import Path
import re
import sys

OPENCODE_SCHEMA = 'https://opencode.ai/config.json'
OUTPUT_FILENAME = 'opencode.json'
# Startup budget emitted for every local MCP server (see
# _translate_mcp_server): 300s covers a first-launch download/install
# (google-play-console's own runtime install allows 240s).
LOCAL_STARTUP_TIMEOUT_MS = 300_000
# Default set: #17 pilot (gog), the #20 skills-glue batch, the #18 MCP
# batch, #19's own-MCP plugin, and #21's scheduler (skills plus the
# TypeScript plugin entry). Fifteen plugins: every plugin except the
# excluded ``microsoft-office-addin`` (spec #16).
DEFAULT_PLUGINS = (
    'gog',
    '9router-jala',
    'app-store-connect',
    'crisp-jala',
    'felix-agent',
    'jala-app',
    'odoo-jala-xmlrpc',
    'mattpocock-skills-engineering',
    'mattpocock-skills-productivity',
    'odoo-jala-web',
    'figma-ui',
    'mattermost-jala',
    'metabase-jala',
    'google-play-console',
    'scheduler',
)
# Spec #16 excludes this plugin from OpenCode support entirely.
EXCLUDED_PLUGINS = frozenset({'microsoft-office-addin'})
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
    """First MCP declaration: manifest-pointed file, else .mcp.json, else mcp.json."""
    candidates = []
    for manifest in manifests:
        declared = manifest.get('mcpServers')
        if isinstance(declared, str) and declared.strip():
            candidates.append(declared.strip())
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
            # command ./google-play-console/scripts/entrypoint.py
            # with cwd ./google-play-console would double the plugin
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
        # Every local server gets the same generous startup budget: a
        # first launch may have to download/install the server (npx) or
        # bootstrap a private runtime (google-play-console allows 240s
        # for its pip install), far beyond OpenCode's 30s default.
        entry['timeout'] = {'startup': LOCAL_STARTUP_TIMEOUT_MS}
        if any('${' in part for part in entry['command']) or \
                '${' in entry.get('cwd', ''):
            raise ValueError(
                f'mcp.servers.{name}: untranslatable host placeholder '
                'in command or cwd')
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
    return {name: _translate_mcp_server(name, server, prefix)
            for name, server in servers.items()}


def _plugin_entries(plugin_dir, manifests, prefix='./'):
    """Entry for the scheduler TypeScript package (#21), when present.

    Scheduler is the one plugin with a genuine OpenCode plugin package
    (``opencode/``); every other plugin is exposed by configuration alone.
    """
    if manifests[0].get('name') != 'scheduler':
        return []
    package_dir = plugin_dir / 'opencode'
    if not (package_dir / 'package.json').is_file():
        return []
    entry = _entry_for(plugin_dir, package_dir, prefix)
    return [entry] if entry else []


_GENERATED_KEYS = frozenset({'$schema', 'skills', 'mcp', 'plugins'})
# Permitted keys are exactly what _translate_mcp_server emits: local
# entries carry type/command, an optional cwd, an optional environment
# (validated when present; no included plugin emits one today), and the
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
    if plugin_dir.name in EXCLUDED_PLUGINS:
        raise ValueError(
            f'{plugin_dir}: excluded from OpenCode support (spec #16)')
    manifests = load_manifests(plugin_dir)
    name = manifests[0].get('name')
    if not isinstance(name, str) or not name:
        raise ValueError(f'{plugin_dir}/plugin.json: invalid plugin name')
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

    Each plugin's config is derived with a ``./<plugin>/`` path prefix
    (the extension point stubbed in #17), so skills sources, local MCP
    commands/cwd (including google-play-console's translated
    ``${PLUGIN_ROOT}`` entrypoint), and the scheduler plugin entry are
    all repo-root-relative. Duplicate MCP server names across plugins
    are refused rather than silently overwritten.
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


def _includes_root(plugin_names, include_root):
    """Root aggregation covers the full default set (see module docstring)."""
    if include_root is not None:
        return include_root
    return set(plugin_names) == set(DEFAULT_PLUGINS)


def render_config(config):
    return json.dumps(config, indent=2, ensure_ascii=False) + '\n'


def _rendered_configs(repo_root, plugin_names, include_root=None):
    repo_root = Path(repo_root)
    rendered = {}
    for name in plugin_names:
        _check_plugin_name(name)
        plugin_dir = repo_root / name
        rendered[plugin_dir / OUTPUT_FILENAME] = render_config(
            build_plugin_config(plugin_dir))
    if _includes_root(plugin_names, include_root):
        rendered[repo_root / OUTPUT_FILENAME] = render_config(
            build_root_config(repo_root, plugin_names))
    return rendered


def generate(repo_root, plugin_names, include_root=None):
    """Write generated configs; returns the paths written.

    ``include_root=None`` emits the root convenience configuration only
    when ``plugin_names`` is the full default set.
    """
    rendered = _rendered_configs(repo_root, plugin_names, include_root)
    for path, text in rendered.items():
        path.write_text(text, encoding='utf-8')
    return list(rendered)


def find_drift(repo_root, plugin_names, include_root=None):
    """Committed-vs-regenerated differences; empty when in sync."""
    repo_root = Path(repo_root)
    try:
        rendered = _rendered_configs(repo_root, plugin_names, include_root)
    except (OSError, ValueError) as exc:
        # A generation failure is drift: the committed artifacts cannot
        # be regenerated from the current manifests.
        return [str(exc)]
    drift = []
    for path, text in rendered.items():
        if not path.is_file():
            drift.append(f'{path}: missing generated config')
            continue
        try:
            committed = path.read_text(encoding='utf-8')
        except (OSError, ValueError) as exc:
            drift.append(f'{path}: unreadable generated config: {exc}')
            continue
        if committed != text:
            drift.append(f'{path}: differs from generated config')
    return drift


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugins', nargs='*', default=list(DEFAULT_PLUGINS),
                        help='plugin directory names (default: the 15-plugin '
                             'default set, plus the root convenience config)')
    parser.add_argument('--repo-root', type=Path,
                        default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check', action='store_true',
                        help='verify committed configs match regeneration; '
                             'exit 1 on drift without writing')
    args = parser.parse_args(argv)
    if not args.repo_root.is_dir():
        parser.error('repository root must be a directory')
    if args.check:
        try:
            drift = find_drift(args.repo_root, args.plugins)
        except (OSError, ValueError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        if drift:
            for line in drift:
                print(line, file=sys.stderr)
            return 1
        print('generated OpenCode configs are in sync')
        return 0
    try:
        written = generate(args.repo_root, args.plugins)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    for path in written:
        print(f'wrote {path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
