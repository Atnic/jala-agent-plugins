import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/validate_plugin.py'
spec = importlib.util.spec_from_file_location('validator', SCRIPT)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.plugin = self.repo / 'sample'
        self.write('README.md', '[Sample](sample/README.md)')
        self.write('sample/README.md', '# Sample')
        self.manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', self.manifest)
        self.write('sample/skills/sample-task/SKILL.md', '---\nname: sample-task\ndescription: Sample task\n---\n')

    def write(self, path, content):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def put(self, path, obj):
        self.write(path, json.dumps(obj))

    def errors(self):
        # Normalize Windows separators so POSIX path fragments in
        # assertions match the validator's absolute paths on any OS.
        return [error.replace('\\', '/')
                for error in validator.validate(self.plugin, self.repo)]

    def host(self):
        self.put('sample/.codex-plugin/plugin.json', {**self.manifest, 'skills': './skills/'})
        self.put('.agents/plugins/marketplace.json', {'plugins': [{'name': 'sample', 'source': {'source': 'local', 'path': './sample'}}]})

    def test_skills_without_branding_or_hosts(self):
        self.assertEqual(self.errors(), [])

    def test_mcp_only_and_combined(self):
        self.put('sample/.mcp.json', {'mcpServers': {'remote': {'url': 'https://example.com/mcp'}}})
        self.assertEqual(self.errors(), [])
        (self.plugin / 'skills/sample-task/SKILL.md').unlink()
        (self.plugin / 'skills/sample-task').rmdir()
        self.assertEqual(self.errors(), [])

    def test_empty_and_missing_entrypoint(self):
        (self.plugin / 'skills/sample-task/SKILL.md').unlink()
        self.assertTrue(self.errors())
        (self.plugin / 'skills/sample-task').rmdir()
        self.assertTrue(self.errors())

    def test_malformed_json(self):
        self.write('sample/plugin.json', '{')
        self.assertTrue(self.errors())

    def test_identity_and_version(self):
        self.host()
        for key, value in [('name', 'other'), ('version', '0.2.0')]:
            with self.subTest(key=key):
                self.put('sample/.codex-plugin/plugin.json', {**self.manifest, key: value, 'skills': './skills/'})
                self.assertTrue(self.errors())

    def test_legacy_claude_manifest_may_omit_version(self):
        self.put('sample/.claude-plugin/plugin.json', {'name': 'sample'})
        self.put('.claude-plugin/marketplace.json', {'plugins': [{'name': 'sample', 'source': './sample'}]})
        self.assertEqual(self.errors(), [])

    def test_declared_claude_version_must_match(self):
        self.put('.claude-plugin/marketplace.json', {'plugins': [{'name': 'sample', 'source': './sample'}]})
        self.put('sample/.claude-plugin/plugin.json', self.manifest)
        self.assertEqual(self.errors(), [])
        for version in ('0.0.9', None, '', 1):
            with self.subTest(version=version):
                self.put('sample/.claude-plugin/plugin.json', {**self.manifest, 'version': version})
                self.assertTrue(any('version must match portable manifest' in error for error in self.errors()))

    def test_legacy_claude_manifest_still_requires_matching_name(self):
        self.put('.claude-plugin/marketplace.json', {'plugins': [{'name': 'sample', 'source': './sample'}]})
        for name in ('other', None):
            with self.subTest(name=name):
                manifest = {} if name is None else {'name': name}
                self.put('sample/.claude-plugin/plugin.json', manifest)
                self.assertTrue(any('name must match portable manifest' in error for error in self.errors()))

    def test_codex_manifest_requires_matching_version(self):
        self.host()
        self.put('sample/.codex-plugin/plugin.json', {'name': 'sample', 'skills': './skills/'})
        self.assertTrue(any('version must match portable manifest' in error for error in self.errors()))

    def test_catalog_errors(self):
        self.host()
        self.assertEqual(self.errors(), [])
        for entries in [[], [{'name': 'sample', 'source': './sample'}] * 2,
                        [{'name': 'sample', 'source': './other'}]]:
            self.put('.agents/plugins/marketplace.json', {'plugins': entries})
            self.assertTrue(self.errors())

    def test_missing_paths(self):
        for field, value in [('skills', './missing'), ('mcpServers', './missing.json')]:
            self.put('sample/plugin.json', {**self.manifest, field: value})
            self.assertTrue(self.errors())
        self.put('sample/plugin.json', {**self.manifest, 'extensions': {'com.openai': {'interface': {'logo': './missing.svg'}}}})
        self.assertTrue(self.errors())

    def test_escaping_paths_and_symlinks(self):
        for field in ['skills', 'mcpServers']:
            self.put('sample/plugin.json', {**self.manifest, field: '../README.md'})
            self.assertTrue(self.errors())
        self.put('sample/plugin.json', self.manifest)
        (self.plugin / 'skills/sample-task/SKILL.md').unlink()
        (self.plugin / 'skills/sample-task/SKILL.md').symlink_to(self.repo / 'README.md')
        self.assertTrue(self.errors())
        self.assertTrue(validator.validate(self.repo.parent, self.repo))

    def declare(self, hosts=None):
        if hosts is None:
            hosts = {host: {'selected': True} for host in ('codex', 'claude', 'opencode')}
        root = {
            'name': 'sample',
            'version': '0.1.0',
            'description': 'Sample plugin.',
            'author': {'name': 'JALA'},
            'repository': 'https://example.com/sample',
            'extensions': {'tech.jala': {'hosts': hosts}},
        }
        self.put('sample/plugin.json', root)
        return root

    def host_manifest(self, root, host, **changes):
        manifest = {field: root[field]
                    for field in ('name', 'version', 'description', 'author', 'repository')}
        manifest.update(changes)
        relative = '.codex-plugin/plugin.json' if host == 'codex' else '.claude-plugin/plugin.json'
        self.put(f'sample/{relative}', manifest)
        return manifest

    def catalog(self, host, entries):
        relative = '.agents/plugins/marketplace.json' if host == 'codex' else '.claude-plugin/marketplace.json'
        self.put(relative, {'plugins': entries})

    def strict_plugin(self, hosts=None):
        root = self.declare(hosts)
        self.host_manifest(root, 'codex', skills='./skills/')
        self.host_manifest(root, 'claude')
        self.catalog('codex', [{'name': 'sample', 'source': {'source': 'local', 'path': './sample'}}])
        self.catalog('claude', [{'name': 'sample', 'source': './sample'}])
        self.put('sample/opencode.json', {})
        return root

    def test_strict_declaration_all_selected_passes(self):
        self.strict_plugin()
        self.assertEqual(self.errors(), [])

    def test_malformed_declaration_names_plugin_and_field(self):
        root = self.strict_plugin()
        command = 'python3 .agents/skills/create-plugin/scripts/validate_plugin.py sample'
        cases = [
            ('namespace not an object', 'yes', 'extensions.tech.jala'),
            ('unknown namespace key', {'hosts': {}, 'bogus': {}}, 'extensions.tech.jala: unknown key'),
            ('hosts not an object', {'hosts': []}, 'extensions.tech.jala.hosts: must be an object'),
            ('unknown host', {'hosts': {'vscode': {'selected': True}}}, 'extensions.tech.jala.hosts.vscode'),
            ('entry not an object', {'hosts': {'codex': True}}, 'extensions.tech.jala.hosts.codex'),
            ('unknown entry key', {'hosts': {'codex': {'selected': True, 'bogus': 1}}},
             'extensions.tech.jala.hosts.codex: unknown key'),
            ('selected missing', {'hosts': {'codex': {}}}, 'extensions.tech.jala.hosts.codex.selected'),
            ('selected not boolean', {'hosts': {'codex': {'selected': 1}}},
             'extensions.tech.jala.hosts.codex.selected: must be a boolean'),
            ('reason on selected host', {'hosts': {'codex': {'selected': True, 'reason': 'why'}}},
             'extensions.tech.jala.hosts.codex.reason'),
            ('excluded without reason', {'hosts': {'claude': {'selected': False}}},
             'extensions.tech.jala.hosts.claude.reason'),
            ('excluded with blank reason', {'hosts': {'claude': {'selected': False, 'reason': '  '}}},
             'extensions.tech.jala.hosts.claude.reason'),
            ('excluded with non-string reason', {'hosts': {'claude': {'selected': False, 'reason': 3}}},
             'extensions.tech.jala.hosts.claude.reason'),
        ]
        for label, namespace, fragment in cases:
            with self.subTest(label=label):
                root['extensions']['tech.jala'] = namespace
                self.put('sample/plugin.json', root)
                errors = self.errors()
                self.assertTrue(
                    any('sample/plugin.json' in error and fragment in error for error in errors),
                    errors)
                self.assertTrue(any(command in error for error in errors), errors)

    def test_strict_missing_selected_manifest_is_an_error(self):
        command = 'python3 .agents/skills/create-plugin/scripts/validate_plugin.py sample'
        for host, relative in [('codex', '.codex-plugin/plugin.json'),
                               ('claude', '.claude-plugin/plugin.json')]:
            with self.subTest(host=host):
                self.strict_plugin()
                (self.plugin / relative).unlink()
                errors = self.errors()
                self.assertTrue(any(relative in error and 'selected' in error
                                    for error in errors), errors)
                self.assertTrue(any(command in error for error in errors), errors)

    def test_strict_excluded_host(self):
        hosts = {
            'codex': {'selected': True},
            'claude': {'selected': False, 'reason': 'No Claude packaging.'},
            'opencode': {'selected': True},
        }
        root = self.declare(hosts)
        self.host_manifest(root, 'codex', skills='./skills/')
        self.catalog('codex', [{'name': 'sample', 'source': {'source': 'local', 'path': './sample'}}])
        self.put('sample/opencode.json', {})
        self.assertEqual(self.errors(), [])
        with self.subTest(case='stray manifest for excluded host'):
            self.host_manifest(root, 'claude')
            errors = self.errors()
            self.assertTrue(any('.claude-plugin/plugin.json' in error and 'excluded' in error
                                for error in errors), errors)
            (self.plugin / '.claude-plugin/plugin.json').unlink()
        with self.subTest(case='catalog entry for excluded host'):
            self.catalog('claude', [{'name': 'sample', 'source': './sample'}])
            errors = self.errors()
            self.assertTrue(any('must have no catalog entry' in error
                                for error in errors), errors)

    def test_strict_opencode_selected_requires_generated_config(self):
        command = 'python3 .agents/skills/create-plugin/scripts/validate_plugin.py sample'
        self.strict_plugin()
        self.assertEqual(self.errors(), [])
        with self.subTest(case='selected host missing opencode.json'):
            (self.plugin / 'opencode.json').unlink()
            errors = self.errors()
            self.assertTrue(any('opencode.json' in error and 'selected' in error
                                for error in errors), errors)
            self.assertTrue(any(command in error for error in errors), errors)

    def test_strict_opencode_excluded_forbids_generated_config(self):
        hosts = {
            'codex': {'selected': True},
            'claude': {'selected': True},
            'opencode': {'selected': False, 'reason': 'No OpenCode packaging.'},
        }
        root = self.declare(hosts)
        self.host_manifest(root, 'codex', skills='./skills/')
        self.host_manifest(root, 'claude')
        self.catalog('codex', [{'name': 'sample', 'source': {'source': 'local', 'path': './sample'}}])
        self.catalog('claude', [{'name': 'sample', 'source': './sample'}])
        self.assertEqual(self.errors(), [])
        with self.subTest(case='stray opencode.json for excluded host'):
            self.put('sample/opencode.json', {})
            errors = self.errors()
            self.assertTrue(any('opencode.json' in error and 'excluded' in error
                                for error in errors), errors)
            self.assertTrue(any('validate_plugin.py sample' in error
                                for error in errors), errors)

    def test_no_declaration_tolerates_opencode_config_presence(self):
        # Legacy mode is unchanged: no declaration, no OpenCode check.
        self.put('sample/opencode.json', {})
        self.assertEqual(self.errors(), [])

    def test_strict_scalar_drift_is_rejected(self):
        wrong = {
            'name': 'other',
            'version': '0.2.0',
            'description': 'Other description.',
            'author': {'name': 'Other'},
            'repository': 'https://example.com/other',
        }
        for host in ('codex', 'claude'):
            for field, value in wrong.items():
                with self.subTest(host=host, field=field, case='wrong value'):
                    root = self.strict_plugin()
                    extra = {'skills': './skills/'} if host == 'codex' else {}
                    self.host_manifest(root, host, **{**extra, field: value})
                    errors = self.errors()
                    self.assertTrue(any(f'{field} must match portable manifest' in error
                                        for error in errors), errors)
                    self.assertTrue(any('sample/plugin.json' in error and
                                        'validate_plugin.py sample' in error
                                        for error in errors), errors)
            for field in wrong:
                with self.subTest(host=host, field=field, case='absent'):
                    root = self.strict_plugin()
                    relative = ('sample/.codex-plugin/plugin.json' if host == 'codex'
                                else 'sample/.claude-plugin/plugin.json')
                    manifest = json.loads((self.repo / relative).read_text(encoding='utf-8'))
                    del manifest[field]
                    self.put(relative, manifest)
                    errors = self.errors()
                    self.assertTrue(any(f'{field} must match portable manifest' in error
                                        for error in errors), errors)

    def test_strict_optional_host_fields_are_tolerated(self):
        root = self.strict_plugin()
        self.host_manifest(
            root, 'codex', skills='./skills/', displayName='Other Name',
            icon='./assets/not-checked.png', keywords=['anything'],
            interface={'displayName': 'Other', 'category': 'Whatever', 'capabilities': ['Nope']})
        self.host_manifest(
            root, 'claude', displayName='Other Name', icon='./assets/not-checked.png',
            keywords=['anything'])
        self.assertEqual(self.errors(), [])

    def test_strict_catalog_membership_must_match_declaration(self):
        with self.subTest(case='selected host missing catalog entry'):
            self.strict_plugin()
            self.catalog('codex', [])
            self.assertTrue(any('expected exactly one matching plugin entry' in error
                                for error in self.errors()))
        with self.subTest(case='duplicate catalog entries'):
            self.strict_plugin()
            entry = {'name': 'sample', 'source': './sample'}
            self.catalog('claude', [entry, entry])
            self.assertTrue(any('expected exactly one matching plugin entry' in error
                                for error in self.errors()))
        with self.subTest(case='catalog checked even when manifest is missing'):
            self.strict_plugin()
            (self.plugin / '.codex-plugin/plugin.json').unlink()
            self.catalog('codex', [])
            errors = self.errors()
            self.assertTrue(any('selected' in error for error in errors), errors)
            self.assertTrue(any('expected exactly one matching plugin entry' in error
                                for error in errors), errors)

    def test_no_declaration_retains_legacy_presence_behavior(self):
        # No hosts declaration: a catalog entry without a host manifest
        # is tolerated, as before (catalog is only consulted for hosts
        # whose manifest exists).
        self.catalog('claude', [{'name': 'sample', 'source': './sample'}])
        self.assertEqual(self.errors(), [])

    def mcp_plugin(self, hosts=None):
        root = self.strict_plugin(hosts)
        self.put('sample/.mcp.json', {'mcpServers': {'sample': {'command': 'sample-server'}}})
        self.put('sample/.mcp.claude.json', {'mcpServers': {'sample': {'command': 'sample-server'}}})
        self.host_manifest(root, 'codex', skills='./skills/', mcpServers='./.mcp.json')
        self.host_manifest(root, 'claude', mcpServers='./.mcp.claude.json')
        return root

    def test_strict_mcp_pointers_must_match_reality(self):
        self.mcp_plugin()
        self.assertEqual(self.errors(), [])
        cases = [
            ('codex missing pointer', 'codex', {'skills': './skills/'},
             'mcpServers must point at ./.mcp.json'),
            ('codex wrong pointer', 'codex', {'skills': './skills/', 'mcpServers': './mcp.json'},
             'mcpServers must point at ./.mcp.json'),
            ('claude missing pointer', 'claude', {},
             'mcpServers must point at ./.mcp.claude.json'),
            ('claude wrong pointer', 'claude', {'mcpServers': './.mcp.json'},
             'mcpServers must point at ./.mcp.claude.json'),
        ]
        for label, host, extra, fragment in cases:
            with self.subTest(label=label):
                root = self.mcp_plugin()
                self.put('sample/mcp.json', {'mcpServers': {'sample': {'command': 'sample-server'}}})
                self.host_manifest(root, host, **extra)
                errors = self.errors()
                self.assertTrue(any(fragment in error for error in errors), errors)
                self.assertTrue(any('validate_plugin.py sample' in error for error in errors), errors)

    def test_strict_claude_excluded_mcp_plugin_needs_no_claude_pointer(self):
        hosts = {
            'codex': {'selected': True},
            'claude': {'selected': False, 'reason': 'No Claude packaging.'},
            'opencode': {'selected': True},
        }
        root = self.declare(hosts)
        self.put('sample/.mcp.json', {'mcpServers': {'sample': {'command': 'sample-server'}}})
        self.host_manifest(root, 'codex', skills='./skills/', mcpServers='./.mcp.json')
        self.catalog('codex', [{'name': 'sample', 'source': {'source': 'local', 'path': './sample'}}])
        self.put('sample/opencode.json', {})
        self.assertEqual(self.errors(), [])

    def hooks_plugin(self):
        root = self.strict_plugin()
        self.write('sample/hooks/codex.json', '{}')
        self.write('sample/hooks/claude.json', '{}')
        self.host_manifest(root, 'codex', skills='./skills/', hooks='./hooks/codex.json')
        self.host_manifest(root, 'claude', hooks='./hooks/claude.json')
        return root

    def test_strict_hooks_pointers_must_match_existing_files(self):
        self.hooks_plugin()
        self.assertEqual(self.errors(), [])
        cases = [
            ('codex missing hooks', 'codex', {'skills': './skills/'},
             'hooks must point at ./hooks/codex.json'),
            ('codex wrong hooks', 'codex', {'skills': './skills/', 'hooks': './hooks/claude.json'},
             'hooks must point at ./hooks/codex.json'),
            ('claude missing hooks', 'claude', {}, 'hooks must point at ./hooks/claude.json'),
            ('claude wrong hooks', 'claude', {'hooks': './hooks/codex.json'},
             'hooks must point at ./hooks/claude.json'),
        ]
        for label, host, extra, fragment in cases:
            with self.subTest(label=label):
                root = self.hooks_plugin()
                self.host_manifest(root, host, **extra)
                errors = self.errors()
                self.assertTrue(any(fragment in error for error in errors), errors)
        with self.subTest(label='declared hooks must resolve'):
            for name in ('codex', 'claude'):
                hook_file = self.plugin / 'hooks' / f'{name}.json'
                if hook_file.exists():
                    hook_file.unlink()
            root = self.strict_plugin()
            self.host_manifest(root, 'codex', skills='./skills/', hooks='./hooks/missing.json')
            self.assertTrue(any('missing hooks configuration' in error
                                for error in self.errors()))

    def test_strict_skills_pointer_is_codex_conventional(self):
        # Claude tolerates a missing skills pointer; Codex does not.
        self.strict_plugin()
        self.assertEqual(self.errors(), [])
        with self.subTest(case='codex manifest omits skills'):
            root = self.strict_plugin()
            self.host_manifest(root, 'codex')
            errors = self.errors()
            self.assertTrue(any('declare the skills directory' in error for error in errors), errors)
            self.assertTrue(any('validate_plugin.py sample' in error for error in errors), errors)
        with self.subTest(case='claude declares a missing skills directory'):
            root = self.strict_plugin()
            self.host_manifest(root, 'claude', skills='./missing')
            self.assertTrue(any('missing skills directory' in error for error in self.errors()))

    def test_strict_read_only(self):
        self.mcp_plugin()
        before = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob('*') if p.is_file()}
        self.assertEqual(self.errors(), [])
        after = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_read_only(self):
        self.host()
        before = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob('*') if p.is_file()}
        self.assertEqual(self.errors(), [])
        after = {p.relative_to(self.repo): p.read_bytes() for p in self.repo.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_utf8_files_do_not_depend_on_the_platform_default_encoding(self):
        (self.repo / 'README.md').write_text('文書 — [Sample](sample/README.md)', encoding='utf-8')
        (self.plugin / 'plugin.json').write_text(json.dumps({**self.manifest, 'description': '文書'}, ensure_ascii=False), encoding='utf-8')
        result = subprocess.run([sys.executable, '-X', 'warn_default_encoding', '-W', 'error::EncodingWarning',
                                 str(SCRIPT), str(self.plugin), '--repo-root', str(self.repo)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))

    def test_invalid_utf8_readme_is_a_validation_error(self):
        (self.repo / 'README.md').write_bytes(b'\xff')
        self.assertTrue(any('README.md' in error for error in self.errors()))

    def test_cli_exit_codes(self):
        def run(*args):
            return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True)
        self.assertEqual(run(self.plugin, '--repo-root', self.repo).returncode, 0)
        self.assertEqual(run(self.repo / 'missing', '--repo-root', self.repo).returncode, 1)
        self.assertEqual(run(self.plugin, '--repo-root', self.repo / 'missing').returncode, 2)


if __name__ == '__main__':
    unittest.main()
