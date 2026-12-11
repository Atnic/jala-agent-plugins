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
