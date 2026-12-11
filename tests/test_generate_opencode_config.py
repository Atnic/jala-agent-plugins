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
        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        for name in batch:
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


if __name__ == '__main__':
    unittest.main()
