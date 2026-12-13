#!/usr/bin/env python3
"""Read-only local plugin consistency checks; not a host schema validator."""
import argparse
import json
from pathlib import Path
import re
import sys

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
VERSION = re.compile(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?\Z")
# Selected-host declaration namespace in each root plugin.json
# (extensions.<namespace>.hosts.<host>.selected, with a required reason
# for every excluded host). Fixed by the generator (#29) and shared
# here; a missing namespace means no declaration (legacy behavior) and
# a missing host inside it means selected (all three Hosts by default).
HOSTS_NAMESPACE = 'tech.jala'
KNOWN_HOSTS = ('codex', 'claude', 'opencode')


def _hosts_declaration(manifest):
    """(present, declaration, error) for a root manifest's hosts declaration.

    Mirrors the generator's parser: returns ``{host: (selected, reason)}``
    for every known host. ``present`` is true when the namespace key is
    present (or ``extensions`` itself is malformed), which selects the
    strict declaration-driven branch; without a namespace the caller
    keeps the previous behavior for repositories that declare nothing.
    On a malformed declaration ``declaration`` is None and ``error``
    names the offending field.
    """
    prefix = f'extensions.{HOSTS_NAMESPACE}'
    declaration = {host: (True, None) for host in KNOWN_HOSTS}
    extensions = manifest.get('extensions')
    if extensions is None:
        return False, declaration, None
    if not isinstance(extensions, dict):
        return True, None, f'{prefix}: extensions must be an object'
    if HOSTS_NAMESPACE not in extensions:
        return False, declaration, None
    namespace = extensions[HOSTS_NAMESPACE]
    if not isinstance(namespace, dict):
        return True, None, f'{prefix}: must be an object'
    unknown = sorted(set(namespace) - {'hosts'})
    if unknown:
        return True, None, f'{prefix}: unknown key(s): {", ".join(unknown)}'
    hosts = namespace.get('hosts', {})
    if not isinstance(hosts, dict):
        return True, None, f'{prefix}.hosts: must be an object'
    for host, entry in hosts.items():
        host_prefix = f'{prefix}.hosts.{host}'
        if host not in KNOWN_HOSTS:
            return True, None, (
                f'{host_prefix}: unknown host '
                f'(known hosts: {", ".join(KNOWN_HOSTS)})')
        if not isinstance(entry, dict):
            return True, None, (
                f'{host_prefix}: must be an object with a boolean '
                '"selected" field')
        unknown = sorted(set(entry) - {'selected', 'reason'})
        if unknown:
            return True, None, f'{host_prefix}: unknown key(s): {", ".join(unknown)}'
        if 'selected' not in entry:
            return True, None, f'{host_prefix}.selected: required boolean'
        selected = entry['selected']
        if not isinstance(selected, bool):
            return True, None, f'{host_prefix}.selected: must be a boolean'
        if selected:
            if 'reason' in entry:
                return True, None, (
                    f'{host_prefix}.reason: a reason is only allowed '
                    'for an excluded host')
            declaration[host] = (True, None)
        else:
            reason = entry.get('reason')
            if not isinstance(reason, str) or not reason.strip():
                return True, None, (
                    f'{host_prefix}.reason: an excluded host requires '
                    'a non-empty reason string')
            declaration[host] = (False, reason)
    return True, declaration, None


def validate(plugin, repo):
    errors = []

    def fail(path, message):
        errors.append(f"{path}: {message}")

    def read(path):
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(obj, dict):
                raise ValueError('expected a JSON object')
            return obj
        except (OSError, ValueError) as exc:
            fail(path, str(exc))
            return {}

    def local(base, value, kind):
        if not isinstance(value, str) or not value:
            fail(base, f'{kind} must be a nonempty local path')
            return None
        target = (base / value).resolve()
        if not target.is_relative_to(base.resolve()):
            fail(base, f'{kind} escapes permitted root: {value}')
            return None
        if not target.exists():
            fail(base, f'missing {kind}: {value}')
            return None
        return target

    plugin, repo = Path(plugin).resolve(), Path(repo).resolve()
    if not plugin.is_relative_to(repo) or plugin == repo:
        return ['plugin directory must be inside the repository']
    portable = read(plugin / 'plugin.json')
    name, version = portable.get('name'), portable.get('version')
    if not isinstance(name, str) or not NAME.fullmatch(name):
        fail(plugin / 'plugin.json', 'invalid plugin name')
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        fail(plugin / 'plugin.json', 'invalid semantic version')
    strict, declaration, declaration_error = _hosts_declaration(portable)
    relative = plugin.relative_to(repo).as_posix()
    # Declaration-driven failures name the canonical root manifest to
    # edit and the exact command that re-runs this check for the plugin.
    hint = (f' (edit {relative}/plugin.json; run python3 '
            f'.agents/skills/create-plugin/scripts/validate_plugin.py {relative})'
            if strict else '')
    if declaration_error:
        fail(plugin / 'plugin.json', f'{declaration_error}{hint}')

    def catalog_membership(catalog_path, require_entry, suffix,
                           missing_ok=False):
        """Catalog membership/source check shared by both branches.

        With ``require_entry`` the catalog must carry exactly one entry
        for this plugin whose local source resolves to the plugin
        directory; without it, any matching entry is an error. Strict
        mode passes its hint as ``suffix`` and tolerates a missing
        catalog file (treated as no entries); legacy mode passes no
        suffix and reads the catalog unconditionally, as before.
        """
        if missing_ok and not catalog_path.is_file():
            entries = []
        else:
            entries = read(catalog_path).get('plugins', [])
            if not isinstance(entries, list):
                fail(catalog_path, f'plugins must be an array{suffix}')
                entries = []
        matches = [e for e in entries
                   if isinstance(e, dict) and e.get('name') == name]
        if not require_entry:
            if matches:
                fail(catalog_path,
                     f'excluded host must have no catalog entry{suffix}')
            return
        if len(matches) != 1:
            fail(catalog_path,
                 f'expected exactly one matching plugin entry{suffix}')
            return
        source = matches[0].get('source')
        if isinstance(source, dict):
            source = source.get('path') if source.get('source') == 'local' else None
        target = local(repo, source, 'catalog source')
        if target is not None and target != plugin:
            fail(catalog_path,
                 f'catalog source resolves to a different package{suffix}')

    manifests = [('portable', portable)]
    hosts = [('codex', '.codex-plugin/plugin.json', '.agents/plugins/marketplace.json'),
             ('claude', '.claude-plugin/plugin.json', '.claude-plugin/marketplace.json')]
    for host, manifest, catalog in hosts:
        path = plugin / manifest
        catalog_path = repo / catalog
        if strict and declaration is not None:
            # Declaration-driven branch: selection comes from the root
            # manifest. Optional host fields (displayName, icon,
            # keywords, interface content) are hand-owned and unchecked.
            selected = declaration[host][0]
            if selected:
                if not path.exists():
                    fail(path, f'selected host requires a host manifest{hint}')
                else:
                    obj = read(path)
                    manifests.append((host, obj))
                    for field in ('name', 'version', 'description', 'author', 'repository'):
                        if obj.get(field) != portable.get(field):
                            fail(path, f'{field} must match portable manifest{hint}')
                    if (plugin / '.mcp.json').exists():
                        expected_mcp = './.mcp.json' if host == 'codex' else './.mcp.claude.json'
                        if obj.get('mcpServers') != expected_mcp:
                            fail(path, f'mcpServers must point at {expected_mcp}{hint}')
                    expected_hooks = './hooks/codex.json' if host == 'codex' else './hooks/claude.json'
                    if (plugin / expected_hooks[2:]).exists():
                        if obj.get('hooks') != expected_hooks:
                            fail(path, f'hooks must point at {expected_hooks}{hint}')
                    elif 'hooks' in obj:
                        local(plugin, obj['hooks'], 'hooks configuration')
            elif path.exists():
                fail(path, f'excluded host must not have a host manifest{hint}')
                manifests.append((host, read(path)))
            catalog_membership(catalog_path, selected, hint, missing_ok=True)
            continue
        # Legacy branch (no declaration, or a malformed one already
        # reported above): previous manifest-presence behavior verbatim.
        if not path.exists():
            continue
        obj = read(path)
        manifests.append((host, obj))
        if obj.get('name') != name:
            fail(path, 'name must match portable manifest')
        if not (host == 'claude' and 'version' not in obj) and obj.get('version') != version:
            fail(path, 'version must match portable manifest')
        catalog_membership(catalog_path, True, '')

    # Declaration mode only: OpenCode has no hand-owned host manifest,
    # so the generated <plugin>/opencode.json stands in for one --
    # required when OpenCode is selected, forbidden when excluded.
    # Legacy mode (no declaration) keeps the previous behavior.
    if strict and declaration is not None:
        opencode_path = plugin / 'opencode.json'
        if declaration['opencode'][0]:
            if not opencode_path.exists():
                fail(opencode_path,
                     f'selected host requires an OpenCode config{hint}')
        elif opencode_path.exists():
            fail(opencode_path,
                 f'excluded host must not have an OpenCode config{hint}')

    skill_roots = set()
    if (plugin / 'skills').exists():
        target = local(plugin, 'skills', 'skills directory')
        if target:
            skill_roots.add(target)
    for host, obj in manifests:
        if 'skills' in obj:
            target = local(plugin, obj['skills'], 'skills directory')
            if target:
                skill_roots.add(target)
        if host == 'codex' and (plugin / 'skills').is_dir() and 'skills' not in obj:
            fail(plugin / '.codex-plugin/plugin.json', f'declare the skills directory{hint}')
        interface = obj.get('interface', {}) if host == 'codex' else obj.get('extensions', {}).get('com.openai', {}).get('interface', {})
        if not isinstance(interface, dict):
            fail(plugin, 'interface must be an object')
            continue
        for key in ('composerIcon', 'logo', 'logoDark'):
            if key in interface:
                target = local(plugin, interface[key], key)
                if target and not target.is_file():
                    fail(target, 'asset must be a file')

    skill_count = 0
    for folder in skill_roots:
        if not folder.is_dir():
            fail(folder, 'skills path must be a directory')
            continue
        for child in folder.iterdir():
            if not child.is_dir():
                continue
            if not child.resolve().is_relative_to(plugin):
                fail(child, 'skill directory escapes package')
            if not NAME.fullmatch(child.name) or len(child.name) > 64:
                fail(child, 'invalid skill directory name')
            if not (child / 'SKILL.md').is_file():
                fail(child, 'missing SKILL.md')
            elif not (child / 'SKILL.md').resolve().is_relative_to(plugin):
                fail(child, 'SKILL.md escapes package')
            else:
                skill_count += 1

    mcp_count = 0

    def mcp(obj, path):
        nonlocal mcp_count
        servers = obj.get('mcpServers')
        if not isinstance(servers, dict) or not servers:
            fail(path, 'mcpServers must be a nonempty object')
        elif any(not isinstance(s, dict) or not s for s in servers.values()):
            fail(path, 'each MCP server must be a nonempty object')
        else:
            mcp_count += len(servers)

    if (plugin / '.mcp.json').exists():
        target = local(plugin, '.mcp.json', 'MCP configuration')
        if target:
            mcp(read(target), target)
    for _, obj in manifests:
        if 'mcpServers' not in obj:
            continue
        value = obj['mcpServers']
        if isinstance(value, str):
            target = local(plugin, value, 'MCP configuration')
            if target:
                mcp(read(target), target)
        elif isinstance(value, dict):
            mcp({'mcpServers': value}, plugin)
        else:
            fail(plugin, 'mcpServers must be a path or server map')
    if not skill_count and not mcp_count:
        fail(plugin, 'package must contain skills or declared MCP configuration')
    if not (plugin / 'README.md').is_file():
        fail(plugin, 'missing plugin README.md')
    try:
        if f'{plugin.relative_to(repo).as_posix()}/README.md' not in (repo / 'README.md').read_text(encoding='utf-8'):
            fail(repo / 'README.md', 'missing plugin README reference')
    except (OSError, UnicodeError) as exc:
        fail(repo / 'README.md', str(exc))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plugin_directory', type=Path)
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[4])
    args = parser.parse_args()
    if not args.repo_root.is_dir() or not (args.repo_root / 'README.md').is_file():
        parser.error('repository root must be a directory with README.md')
    try:
        errors = validate(args.plugin_directory, args.repo_root)
    except (OSError, TypeError, AttributeError) as exc:
        errors = [f'cannot inspect package: {exc}']
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('Structural validation passed. Host compatibility and runtime behavior were not tested.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
