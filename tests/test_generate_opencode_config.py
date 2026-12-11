import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / 'scripts/generate_opencode_config.py'
OPENCODE_SCHEMA = 'https://opencode.ai/config.json'


class GenerateOpenCodeConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)

    def write(self, path, content):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')

    def put(self, path, obj):
        self.write(path, json.dumps(obj))

    def make_sample_plugin(self):
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.put('sample/.codex-plugin/plugin.json', {**manifest, 'skills': './skills/'})
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample task\n---\n')

    def make_named_plugin(self, name):
        manifest = {'name': name, 'version': '0.1.0'}
        self.put(f'{name}/plugin.json', manifest)
        self.put(f'{name}/.codex-plugin/plugin.json',
                 {**manifest, 'skills': './skills/'})
        self.write(f'{name}/skills/{name}-task/SKILL.md',
                   f'---\nname: {name}-task\ndescription: Task\n---\n')

    def run_generator(self, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--repo-root', str(self.repo), *args],
            capture_output=True, cwd=cwd)

    def test_generates_plugin_relative_skills_config(self):
        self.make_sample_plugin()
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
        })

    def test_generated_config_validates_against_published_schema_shape(self):
        # Pinned fragment of https://opencode.ai/config.json: top-level
        # additionalProperties is false and `skills` is an array of strings
        # (the object form is deprecated and must not be generated).
        published_top_level = {
            '$schema', 'shell', 'model', 'default_agent', 'update', 'share',
            'enterprise', 'username', 'timezone', 'automations', 'permissions',
            'policies', 'agents', 'snapshots', 'watcher', 'formatter', 'lsp',
            'media', 'tool_output', 'mcp', 'compaction', 'skills', 'commands',
            'instructions', 'references', 'websearch', 'plugins', 'worktree',
            'warming', 'providers', 'identities', 'experimental', 'logLevel',
            'server', 'command', 'reference', 'snapshot', 'plugin',
            'autoshare', 'autoupdate',
        }
        self.make_sample_plugin()
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertLessEqual(set(generated), published_top_level)
        self.assertEqual(generated['$schema'], OPENCODE_SCHEMA)
        self.assertIsInstance(generated['skills'], list)
        self.assertTrue(all(isinstance(entry, str) and entry for entry in generated['skills']))

    def test_skills_entries_point_at_directories_that_contain_skills(self):
        self.make_sample_plugin()
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        plugin = self.repo / 'sample'
        self.assertTrue(generated['skills'])
        for entry in generated['skills']:
            self.assertTrue(entry.startswith('./'), entry)
            directory = plugin / entry[2:]
            self.assertTrue(directory.is_dir(), entry)
            contains_skill = any(directory.glob('*.md')) or any(
                (child / 'SKILL.md').is_file()
                for child in directory.iterdir() if child.is_dir())
            self.assertTrue(contains_skill, entry)

    def test_plugin_without_any_exposure_is_refused(self):
        self.put('sample/plugin.json', {'name': 'sample', 'version': '0.1.0'})
        result = self.run_generator('sample')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.repo / 'sample/opencode.json').exists())

    def test_check_passes_on_clean_tree_and_fails_when_manifest_changes(self):
        self.make_sample_plugin()
        generated = self.run_generator('sample')
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        committed = (self.repo / 'sample/opencode.json').read_bytes()
        again = self.run_generator('sample')
        self.assertEqual(again.returncode, 0, again.stderr.decode('utf-8', errors='replace'))
        self.assertEqual((self.repo / 'sample/opencode.json').read_bytes(), committed)
        clean = self.run_generator('--check', 'sample')
        self.assertEqual(clean.returncode, 0, clean.stderr.decode('utf-8', errors='replace'))

        self.write('sample/other-skills/other-task/SKILL.md',
                   '---\nname: other-task\ndescription: Other task\n---\n')
        self.put('sample/.codex-plugin/plugin.json',
                 {'name': 'sample', 'version': '0.1.0', 'skills': './other-skills/'})
        drifted = self.run_generator('--check', 'sample')
        self.assertNotEqual(drifted.returncode, 0)
        self.assertIn('opencode.json',
                      drifted.stderr.decode('utf-8', errors='replace')
                      + drifted.stdout.decode('utf-8', errors='replace'))
        self.assertEqual((self.repo / 'sample/opencode.json').read_bytes(), committed)

    def test_default_pilot_gog_config_is_committed_and_in_sync(self):
        result = subprocess.run([sys.executable, str(SCRIPT), '--check'],
                                capture_output=True, cwd=REPO_ROOT)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads(
            (REPO_ROOT / 'gog/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
        })
        skills_dir = REPO_ROOT / 'gog/skills'
        self.assertTrue(any((child / 'SKILL.md').is_file()
                            for child in skills_dir.iterdir() if child.is_dir()))

    def make_scheduler_plugin(self):
        manifest = {'name': 'scheduler', 'version': '0.1.4'}
        self.put('scheduler/plugin.json', manifest)
        self.put('scheduler/.codex-plugin/plugin.json', {**manifest, 'skills': './skills/'})
        self.write('scheduler/skills/scheduler-task/SKILL.md',
                   '---\nname: scheduler-task\ndescription: Scheduler task\n---\n')
        self.put('scheduler/opencode/package.json',
                 {'name': 'scheduler-opencode', 'version': '0.1.4', 'type': 'module'})

    def test_scheduler_config_includes_skills_and_plugin_entry(self):
        self.make_scheduler_plugin()
        result = self.run_generator('scheduler')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'scheduler/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
            'plugins': ['./opencode'],
        })
        self.assertTrue((self.repo / 'scheduler/opencode/package.json').is_file())

    def test_non_scheduler_plugin_gets_no_plugin_entry(self):
        self.make_sample_plugin()
        self.put('sample/opencode/package.json', {'name': 'sample-opencode', 'version': '0.1.0'})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertNotIn('plugins', generated)

    def test_scheduler_plugin_entry_requires_the_typescript_package(self):
        manifest = {'name': 'scheduler', 'version': '0.1.4'}
        self.put('scheduler/plugin.json', manifest)
        self.write('scheduler/skills/scheduler-task/SKILL.md',
                   '---\nname: scheduler-task\ndescription: Scheduler task\n---\n')
        result = self.run_generator('scheduler')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'scheduler/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated['skills'], ['./skills'])
        self.assertNotIn('plugins', generated)

    def test_committed_scheduler_config_is_in_sync(self):
        result = subprocess.run([sys.executable, str(SCRIPT), '--check', 'scheduler'],
                                capture_output=True, cwd=REPO_ROOT)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads(
            (REPO_ROOT / 'scheduler/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
            'plugins': ['./opencode'],
        })
        package = json.loads(
            (REPO_ROOT / 'scheduler/opencode/package.json').read_text(encoding='utf-8'))
        manifest = json.loads(
            (REPO_ROOT / 'scheduler/plugin.json').read_text(encoding='utf-8'))
        self.assertEqual(package['version'], manifest['version'])
    def test_skills_glue_batch_configs_are_committed_and_in_sync(self):
        # Ticket #20 batch plus the #17 pilot reached via the default set.
        batch = (
            'gog', '9router-jala', 'app-store-connect', 'crisp-jala',
            'felix-agent', 'jala-app', 'odoo-jala-xmlrpc',
            'mattpocock-skills-engineering',
            'mattpocock-skills-productivity', 'odoo-jala-web',
        )
        for name in batch:
            generated = json.loads(
                (REPO_ROOT / name / 'opencode.json').read_text(encoding='utf-8'))
            self.assertEqual(generated, {
                '$schema': OPENCODE_SCHEMA,
                'skills': ['./skills'],
            }, name)
            skills_dir = REPO_ROOT / name / 'skills'
            self.assertTrue(
                any((child / 'SKILL.md').is_file()
                    for child in skills_dir.iterdir() if child.is_dir()),
                name)
        # felix-agent's pre-existing provider-setup skill ships unchanged
        # under the same skills exposure.
        self.assertTrue(
            (REPO_ROOT / 'felix-agent/skills/felix-agent-opencode-setup/SKILL.md').is_file())
        self.assertFalse(
            (REPO_ROOT / 'microsoft-office-addin/opencode.json').exists())
        result = subprocess.run([sys.executable, str(SCRIPT), '--check'],
                                capture_output=True, cwd=REPO_ROOT)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))

    def test_default_generation_covers_full_skills_glue_set(self):
        batch = (
            'gog', '9router-jala', 'app-store-connect', 'crisp-jala',
            'felix-agent', 'jala-app', 'odoo-jala-xmlrpc',
            'mattpocock-skills-engineering',
            'mattpocock-skills-productivity', 'odoo-jala-web',
        )
        for name in batch:
            self.make_named_plugin(name)
        # Ticket #18 widened the default set with the MCP batch; ticket
        # #19 added google-play-console (own MCP server).
        mcp_batch = ('figma-ui', 'mattermost-jala', 'metabase-jala',
                     'google-play-console')
        for name in mcp_batch:
            self.make_named_plugin(name)
        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        for name in (*batch, *mcp_batch):
            self.assertTrue((self.repo / name / 'opencode.json').is_file(), name)

    def test_check_covers_skills_glue_batch_outputs(self):
        batch = (
            '9router-jala', 'app-store-connect', 'crisp-jala', 'felix-agent',
            'jala-app', 'odoo-jala-xmlrpc', 'mattpocock-skills-engineering',
            'mattpocock-skills-productivity', 'odoo-jala-web',
        )
        for name in batch:
            self.make_named_plugin(name)
        generated = self.run_generator(*batch)
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        for name in batch:
            config = json.loads((self.repo / name / 'opencode.json')
                                .read_text(encoding='utf-8'))
            self.assertEqual(config, {
                '$schema': OPENCODE_SCHEMA,
                'skills': ['./skills'],
            }, name)
        clean = self.run_generator('--check', *batch)
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))

        tampered = self.repo / 'felix-agent/opencode.json'
        committed = tampered.read_bytes()
        tampered.write_text(committed.decode('utf-8').replace('./skills', './missing'),
                            encoding='utf-8')
        names = tampered.read_bytes()
        drifted = self.run_generator('--check', *batch)
        self.assertNotEqual(drifted.returncode, 0)
        self.assertIn('felix-agent/opencode.json',
                      drifted.stderr.decode('utf-8', errors='replace')
                      + drifted.stdout.decode('utf-8', errors='replace'))
        self.assertEqual(tampered.read_bytes(), names)

    def test_excluded_plugin_is_refused(self):
        manifest = {'name': 'microsoft-office-addin', 'version': '0.1.0'}
        self.put('microsoft-office-addin/plugin.json', manifest)
        self.write('microsoft-office-addin/skills/office-task/SKILL.md',
                   '---\nname: office-task\ndescription: Office task\n---\n')
        result = self.run_generator('microsoft-office-addin')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.repo / 'microsoft-office-addin/opencode.json').exists())

    def test_plugin_name_cannot_escape_repository(self):
        # A plugin-shaped directory next to (not inside) the temp repo root.
        outside = self.repo.parent / (self.repo.name + '-outside')
        outside.mkdir(parents=True, exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(outside, ignore_errors=True))
        (outside / 'plugin.json').write_text(
            json.dumps({'name': 'outside', 'version': '0.1.0'}), encoding='utf-8')
        skills = outside / 'skills/outside-task'
        skills.mkdir(parents=True, exist_ok=True)
        (skills / 'SKILL.md').write_text('---\nname: outside-task\ndescription: Outside\n---\n',
                                         encoding='utf-8')
        result = self.run_generator('../' + outside.name)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((outside / 'opencode.json').exists())

    @unittest.skipUnless(shutil.which('opencode'), 'OpenCode CLI not available')
    def test_opencode_cli_loads_generated_gog_config(self):
        # Smoke: `opencode debug config` lists merged config documents.
        # The standalone skill-list API returns no skills for a fresh
        # instance in v2.0.29 (even for default discovery), so the loaded
        # document and its skills entries are the observable evidence.
        result = subprocess.run(['opencode', 'debug', 'config'],
                                capture_output=True, cwd=REPO_ROOT / 'gog',
                                timeout=120)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        documents = json.loads(result.stdout.decode('utf-8'))
        ours = [doc for doc in documents
                if str(doc.get('path', '')).replace('\\', '/').endswith('gog/opencode.json')]
        self.assertTrue(ours, result.stdout.decode('utf-8', errors='replace'))
        self.assertEqual(ours[0].get('info', {}).get('skills'), ['./skills'])

    def test_check_fails_when_generated_file_is_missing(self):
        self.make_sample_plugin()
        result = self.run_generator('--check', 'sample')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('opencode.json',
                      result.stderr.decode('utf-8', errors='replace')
                      + result.stdout.decode('utf-8', errors='replace'))
        self.assertFalse((self.repo / 'sample/opencode.json').exists())

    def make_stdio_plugin(self):
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample task\n---\n')
        # Mirrors figma-ui: .mcp.json omits `type`, mcp.json spells `stdio`.
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'command': 'npx', 'args': ['-y', 'sample-mcp@1.2.3']}}})
        self.put('sample/mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'npx', 'args': ['-y', 'sample-mcp@1.2.3']}}})

    def test_generates_stdio_mcp_server_from_source_declaration(self):
        self.make_stdio_plugin()
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
            'mcp': {'servers': {'sample_mcp': {
                'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3']}}},
        })

    def make_remote_plugin(self):
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        # Mirrors mattermost-jala/metabase-jala: .mcp.json spells `http`,
        # mcp.json spells `streamable-http`; both carry the same URL.
        self.put('sample/.mcp.json', {'mcpServers': {'sample_remote': {
            'type': 'http', 'url': 'https://example.com/mcp'}}})
        self.put('sample/mcp.json', {'mcpServers': {'sample_remote': {
            'type': 'streamable-http', 'url': 'https://example.com/mcp'}}})

    def test_generates_remote_mcp_server_without_credentials(self):
        self.make_remote_plugin()
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        # Exact entry: no oauth/headers/credentials keys. OpenCode enables
        # OAuth by default for remote servers; sign-in happens via /mcps.
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'mcp': {'servers': {'sample_remote': {
                'type': 'remote', 'url': 'https://example.com/mcp'}}},
        })

    def test_reads_mcp_declaration_from_mcp_json_when_dotfile_absent(self):
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.put('sample/mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'npx', 'args': ['-y', 'sample-mcp@1.2.3']}}})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated['mcp'], {'servers': {'sample_mcp': {
            'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3']}}})

    def test_translates_plugin_root_placeholder_in_local_mcp_command_and_cwd(self):
        # Mirrors google-play-console: .mcp.json only (no mcp.json), with
        # ${PLUGIN_ROOT} in the entrypoint arg and in cwd.
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample task\n---\n')
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'python3',
            'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
            'cwd': '${PLUGIN_ROOT}'}}})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
            'mcp': {'servers': {'sample_mcp': {
                'type': 'local',
                'command': ['python3', './scripts/entrypoint.py'],
                'cwd': '.'}}},
        })
        self.assertNotIn('${', json.dumps(generated))

    def test_reads_mcp_declaration_from_dot_mcp_json_when_mcp_json_absent(self):
        # Mirror of the mcp.json-only test above: google-play-console
        # ships .mcp.json only, and that location must be honored too.
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'npx', 'args': ['-y', 'sample-mcp@1.2.3']}}})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated['mcp'], {'servers': {'sample_mcp': {
            'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3']}}})

    def test_reads_mcp_declaration_from_manifest_pointed_file(self):
        # First candidate in the lookup (#18): a host manifest's
        # `mcpServers` pointer wins over the conventional filenames.
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.put('sample/.codex-plugin/plugin.json',
                 {**manifest, 'mcpServers': './custom-mcp.json'})
        self.put('sample/custom-mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'npx', 'args': ['-y', 'sample-mcp@1.2.3']}}})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated['mcp'], {'servers': {'sample_mcp': {
            'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3']}}})

    def test_check_fails_when_placeholder_mcp_declaration_changes(self):
        # Drift detection for the #19 output shape: editing the
        # ${PLUGIN_ROOT} declaration after generation must fail --check.
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample task\n---\n')
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'python3',
            'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
            'cwd': '${PLUGIN_ROOT}'}}})
        generated = self.run_generator('sample')
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        committed = (self.repo / 'sample/opencode.json').read_bytes()
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'python3',
            'args': ['${PLUGIN_ROOT}/scripts/other.py'],
            'cwd': '${PLUGIN_ROOT}'}}})
        drifted = self.run_generator('--check', 'sample')
        self.assertNotEqual(drifted.returncode, 0)
        self.assertIn('opencode.json',
                      drifted.stderr.decode('utf-8', errors='replace')
                      + drifted.stdout.decode('utf-8', errors='replace'))
        self.assertEqual((self.repo / 'sample/opencode.json').read_bytes(), committed)

    def test_untranslatable_host_placeholder_in_mcp_command_is_refused(self):
        # OpenCode does not expand shell-style $VAR placeholders, so a
        # declaration carrying a placeholder other than ${PLUGIN_ROOT}
        # must fail generation instead of emitting it verbatim.
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/plugin.json', manifest)
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample task\n---\n')
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'python3',
            'args': ['${SOMEWHERE_ELSE}/scripts/entrypoint.py']}}})
        result = self.run_generator('sample')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.repo / 'sample/opencode.json').exists())

    def test_check_fails_when_mcp_declaration_changes(self):
        self.make_stdio_plugin()
        generated = self.run_generator('sample')
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        committed = (self.repo / 'sample/opencode.json').read_bytes()
        self.put('sample/.mcp.json', {'mcpServers': {'sample_mcp': {
            'command': 'npx', 'args': ['-y', 'sample-mcp@9.9.9']}}})
        drifted = self.run_generator('--check', 'sample')
        self.assertNotEqual(drifted.returncode, 0)
        self.assertIn('opencode.json',
                      drifted.stderr.decode('utf-8', errors='replace')
                      + drifted.stdout.decode('utf-8', errors='replace'))
        self.assertEqual((self.repo / 'sample/opencode.json').read_bytes(), committed)

    def test_committed_mcp_plugin_configs_match_source_declarations(self):
        expected = {
            'figma-ui': {
                '$schema': OPENCODE_SCHEMA,
                'skills': ['./skills'],
                'mcp': {'servers': {'figma_ui_mcp': {
                    'type': 'local',
                    'command': ['npx', '-y', 'figma-ui-mcp@2.5.26']}}},
            },
            'mattermost-jala': {
                '$schema': OPENCODE_SCHEMA,
                'mcp': {'servers': {'mattermost_jala': {
                    'type': 'remote',
                    'url': 'https://mattermost.jala.tech/plugins/mattermost-ai/mcp-server/mcp'}}},
            },
            'metabase-jala': {
                '$schema': OPENCODE_SCHEMA,
                'mcp': {'servers': {'metabase_jala': {
                    'type': 'remote',
                    'url': 'https://metabase.jala.tech/api/metabase-mcp'}}},
            },
        }
        for name, config in expected.items():
            with self.subTest(plugin=name):
                generated = json.loads(
                    (REPO_ROOT / name / 'opencode.json').read_text(encoding='utf-8'))
                self.assertEqual(generated, config)
        skills_dir = REPO_ROOT / 'figma-ui/skills'
        self.assertTrue(any((child / 'SKILL.md').is_file()
                            for child in skills_dir.iterdir() if child.is_dir()))
        result = subprocess.run(
            [sys.executable, str(SCRIPT), '--check',
             'figma-ui', 'mattermost-jala', 'metabase-jala'],
            capture_output=True, cwd=REPO_ROOT)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))

    def test_committed_google_play_console_config(self):
        # Ticket #19: google-play-console ships its own MCP server process
        # declared only in .mcp.json, with ${PLUGIN_ROOT} placeholders in
        # the entrypoint arg and cwd. The committed config carries them
        # translated to plugin-relative paths, with no placeholder left.
        generated = json.loads(
            (REPO_ROOT / 'google-play-console/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': ['./skills'],
            'mcp': {'servers': {'google_play_console': {
                'type': 'local',
                'command': ['python3', './scripts/entrypoint.py'],
                'cwd': '.'}}},
        })
        self.assertNotIn('${', json.dumps(generated))
        plugin = REPO_ROOT / 'google-play-console'
        server = generated['mcp']['servers']['google_play_console']
        self.assertTrue((plugin / server['command'][1][2:]).is_file())
        self.assertTrue(any((child / 'SKILL.md').is_file()
                            for child in (plugin / 'skills').iterdir()
                            if child.is_dir()))
        result = subprocess.run(
            [sys.executable, str(SCRIPT), '--check', 'google-play-console'],
            capture_output=True, cwd=REPO_ROOT)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))


if __name__ == '__main__':
    unittest.main()
