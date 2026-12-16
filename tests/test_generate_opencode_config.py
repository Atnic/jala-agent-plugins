import base64
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.parse
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / 'scripts/generate_opencode_config.py'
OPENCODE_SCHEMA = 'https://opencode.ai/config.json'
# Every generated local MCP server carries this startup budget (300s,
# covering a first-launch install such as google-play-console's).
LOCAL_TIMEOUT = {'startup': 300000}
MCP_SCHEMA = 'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json'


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

    def make_named_plugin(self, name, hosts=None, category='Productivity',
                          description=None, short_description=None):
        manifest = {'name': name, 'version': '0.1.0'}
        if description is not None:
            manifest['description'] = description
        manifest['extensions'] = {'com.openai': {'interface': {
            'category': category,
            'shortDescription': short_description
            or f'{name} short description.'}}}
        if hosts is not None:
            manifest['extensions']['tech.jala'] = {'hosts': hosts}
        self.put(f'{name}/plugin.json', manifest)
        self.put(f'{name}/.codex-plugin/plugin.json',
                 {**manifest, 'skills': './skills/'})
        self.write(f'{name}/skills/{name}-task/SKILL.md',
                   f'---\nname: {name}-task\ndescription: Task\n---\n')

    def make_codex_entry(self, name, category='Productivity'):
        return {
            'name': name,
            'source': {'source': 'local', 'path': f'./{name}'},
            'policy': {'installation': 'AVAILABLE',
                       'authentication': 'ON_INSTALL'},
            'category': category,
        }

    def make_claude_entry(self, name, description=None):
        return {
            'name': name,
            'source': f'./{name}',
            'description': description
            or f'{name} hand-written catalog description.',
        }

    def make_catalogs(self, codex_entries, claude_entries):
        self.put('.agents/plugins/marketplace.json', {
            'name': 'jala-agent-plugins',
            'interface': {'displayName': 'JALA Agent Plugins'},
            'plugins': codex_entries,
        })
        self.put('.claude-plugin/marketplace.json', {
            'name': 'jala-agent-plugins',
            'description': 'Test catalog copy.',
            'owner': {'name': 'JALA'},
            'plugins': claude_entries,
        })

    def catalog_entries(self, relative):
        return json.loads(
            (self.repo / relative).read_text(encoding='utf-8'))['plugins']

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

    def test_non_scheduler_plugin_with_package_gets_plugin_entry(self):
        # Generic structural detection (#29): any OpenCode-selected plugin
        # with opencode/package.json gets a `plugins` entry, not only a
        # plugin literally named scheduler.
        self.make_sample_plugin()
        self.put('sample/opencode/package.json', {'name': 'sample-opencode', 'version': '0.1.0'})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads((self.repo / 'sample/opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated['plugins'], ['./opencode'])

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

    def make_full_default_repo(self):
        # Fake repo mirroring the real exposure classes of the 15 included
        # plugins: skills-only batch, figma-ui (skills + stdio MCP),
        # mattermost/metabase (remote MCP only, no skills dir),
        # google-play-console (skills + own MCP via ${PLUGIN_ROOT}), and
        # scheduler (skills + TypeScript package).
        for name in ('gog', '9router-jala', 'app-store-connect', 'crisp-jala',
                     'felix-agent', 'jala-app', 'odoo-jala-xmlrpc',
                     'mattpocock-skills-engineering',
                     'mattpocock-skills-productivity', 'odoo-jala-web'):
            self.make_named_plugin(name)
        self.make_named_plugin('figma-ui')
        self.put('figma-ui/.mcp.json', {'mcpServers': {'figma_ui_mcp': {
            'command': 'npx', 'args': ['-y', 'figma-ui-mcp@2.5.26']}}})
        for name, server, url in (
                ('mattermost-jala', 'mattermost_jala',
                 'https://example.com/mattermost/mcp'),
                ('metabase-jala', 'metabase_jala',
                 'https://example.com/metabase/mcp')):
            self.put(f'{name}/plugin.json', {'name': name, 'version': '0.1.0'})
            self.put(f'{name}/.mcp.json', {'mcpServers': {server: {
                'type': 'http', 'url': url}}})
        self.make_named_plugin('google-play-console')
        self.put('google-play-console/.mcp.json', {'mcpServers': {
            'google_play_console': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        self.write('google-play-console/scripts/entrypoint.py', '# fake\n')
        self.make_scheduler_plugin()
        # Scan-mode generation (#29) also merges both catalogs, whose
        # membership here (no declarations: every host selected) covers
        # all 15 fixture plugins.
        names = sorted((
            'gog', '9router-jala', 'app-store-connect', 'crisp-jala',
            'felix-agent', 'jala-app', 'odoo-jala-xmlrpc',
            'mattpocock-skills-engineering',
            'mattpocock-skills-productivity', 'odoo-jala-web',
            'figma-ui', 'mattermost-jala', 'metabase-jala',
            'google-play-console', 'scheduler'))
        self.make_catalogs(
            [self.make_codex_entry(name) for name in names],
            [self.make_claude_entry(name) for name in names])

    def test_root_config_aggregates_full_default_set_with_repo_root_paths(self):
        self.make_full_default_repo()
        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        generated = json.loads(
            (self.repo / 'opencode.json').read_text(encoding='utf-8'))
        # Scan discovery is sorted by plugin directory name (#29), so
        # the aggregated skills order is alphabetical.
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': [
                './9router-jala/skills',
                './app-store-connect/skills',
                './crisp-jala/skills',
                './felix-agent/skills',
                './figma-ui/skills',
                './gog/skills',
                './google-play-console/skills',
                './jala-app/skills',
                './mattpocock-skills-engineering/skills',
                './mattpocock-skills-productivity/skills',
                './odoo-jala-web/skills',
                './odoo-jala-xmlrpc/skills',
                './scheduler/skills',
            ],
            'mcp': {'servers': {
                'figma_ui_mcp': {
                    'type': 'local',
                    'command': ['npx', '-y', 'figma-ui-mcp@2.5.26'], 'timeout': LOCAL_TIMEOUT},
                'mattermost_jala': {
                    'type': 'remote', 'url': 'https://example.com/mattermost/mcp'},
                'metabase_jala': {
                    'type': 'remote', 'url': 'https://example.com/metabase/mcp'},
                'google_play_console': {
                    'type': 'local',
                    'command': ['python3', './scripts/entrypoint.py'],
                    'cwd': './google-play-console', 'timeout': LOCAL_TIMEOUT},
            }},
            'plugins': ['./scheduler/opencode'],
        })
        self.assertNotIn('microsoft-office-addin', json.dumps(generated))
        self.assertNotIn('${', json.dumps(generated))
        for entry in generated['skills']:
            self.assertTrue(entry.startswith('./'), entry)
            self.assertTrue((self.repo / entry[2:]).is_dir(), entry)
        server = generated['mcp']['servers']['google_play_console']
        # OpenCode resolves the command against the server cwd, so the
        # joined cwd+command path must be the entrypoint that exists.
        self.assertTrue(
            (self.repo / server['cwd'][2:] / server['command'][1][2:]).is_file())
        self.assertTrue((self.repo / server['cwd'][2:]).is_dir())
        self.assertTrue(
            (self.repo / generated['plugins'][0][2:] / 'package.json').is_file())

    def test_check_covers_root_config_drift(self):
        self.make_full_default_repo()
        generated = self.run_generator()
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        clean = self.run_generator('--check')
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))
        root = self.repo / 'opencode.json'
        tampered = root.read_text(encoding='utf-8').replace(
            './gog/skills', './missing/skills')
        root.write_text(tampered, encoding='utf-8')
        drifted = self.run_generator('--check')
        self.assertNotEqual(drifted.returncode, 0)
        self.assertIn(str(root),
                      drifted.stderr.decode('utf-8', errors='replace')
                      + drifted.stdout.decode('utf-8', errors='replace'))
        self.assertEqual(root.read_text(encoding='utf-8'), tampered)

        root.unlink()
        missing = self.run_generator('--check')
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn(str(root),
                      missing.stderr.decode('utf-8', errors='replace')
                      + missing.stdout.decode('utf-8', errors='replace'))
        self.assertFalse(root.exists())

    def test_root_aggregation_refuses_duplicate_mcp_server_names(self):
        self.make_full_default_repo()
        self.put('google-play-console/.mcp.json', {'mcpServers': {
            'figma_ui_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        result = self.run_generator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('duplicate mcp server',
                      result.stderr.decode('utf-8', errors='replace'))
        self.assertFalse((self.repo / 'opencode.json').exists())

    def test_committed_root_config_covers_exactly_the_16_included_plugins(self):
        included = {
            'gog', '9router-jala', 'app-store-connect', 'crisp-jala',
            'felix-agent', 'jala-app', 'odoo-jala-xmlrpc',
            'mattpocock-skills-engineering',
            'mattpocock-skills-productivity', 'odoo-jala-web',
            'figma-ui', 'mattermost-jala', 'metabase-jala',
            'google-play-console', 'scheduler', 'tableu-site-plugin',
        }
        self.assertEqual(len(included), 16)
        generated = json.loads(
            (REPO_ROOT / 'opencode.json').read_text(encoding='utf-8'))
        self.assertEqual(generated, {
            '$schema': OPENCODE_SCHEMA,
            'skills': [
                './9router-jala/skills',
                './app-store-connect/skills',
                './crisp-jala/skills',
                './felix-agent/skills',
                './figma-ui/skills',
                './gog/skills',
                './google-play-console/skills',
                './jala-app/skills',
                './mattpocock-skills-engineering/skills',
                './mattpocock-skills-productivity/skills',
                './odoo-jala-web/skills',
                './odoo-jala-xmlrpc/skills',
                './scheduler/skills',
                './tableu-site-plugin/skills',
            ],
            'mcp': {'servers': {
                'figma_ui_mcp': {
                    'type': 'local',
                    'command': ['npx', '-y', 'figma-ui-mcp@2.5.26'], 'timeout': LOCAL_TIMEOUT},
                'mattermost_jala': {
                    'type': 'remote',
                    'url': 'https://mattermost.jala.tech/plugins/mattermost-ai/mcp-server/mcp'},
                'metabase_jala': {
                    'type': 'remote',
                    'url': 'https://metabase.jala.tech/api/metabase-mcp'},
                'google_play_console': {
                    'type': 'local',
                    'command': ['python3', './scripts/entrypoint.py'],
                    'cwd': './google-play-console', 'timeout': LOCAL_TIMEOUT},
            }},
            'plugins': ['./scheduler/opencode'],
        })
        # The skills plugin segments are exactly the included set minus
        # the two MCP-only plugins; office is nowhere in the root config.
        skills_plugins = {entry.split('/')[1] for entry in generated['skills']}
        self.assertEqual(
            skills_plugins, included - {'mattermost-jala', 'metabase-jala'})
        self.assertEqual(len(generated['skills']), 14)
        self.assertNotIn('microsoft-office-addin', json.dumps(generated))
        self.assertFalse(
            (REPO_ROOT / 'microsoft-office-addin/opencode.json').exists())

    def test_committed_catalogs_match_selected_hosts_declarations(self):
        # Independent parse of the root declarations (the generator is
        # not imported): every root manifest declares all three hosts,
        # the matrix is Codex 17 / Claude Code 14 / OpenCode 16, and
        # every exclusion carries a reason.
        discovered = sorted(
            path.parent.name for path in REPO_ROOT.glob('*/plugin.json'))
        self.assertEqual(len(discovered), 17)
        selected = {'codex': set(), 'claude': set(), 'opencode': set()}
        categories = {}
        for name in discovered:
            manifest = json.loads(
                (REPO_ROOT / name / 'plugin.json').read_text(
                    encoding='utf-8'))
            hosts = manifest['extensions']['tech.jala']['hosts']
            self.assertEqual(set(hosts), {'codex', 'claude', 'opencode'}, name)
            for host, entry in hosts.items():
                if entry['selected']:
                    selected[host].add(name)
                    self.assertNotIn('reason', entry, name)
                else:
                    self.assertTrue(entry['reason'].strip(), name)
            categories[name] = manifest['extensions']['com.openai'][
                'interface']['category']
        self.assertEqual(
            {host: len(names) for host, names in selected.items()},
            {'codex': 17, 'claude': 14, 'opencode': 16})
        self.assertEqual(selected['claude'], set(discovered) - {
            'microsoft-office-addin', 'mattpocock-skills-engineering',
            'mattpocock-skills-productivity'})
        self.assertEqual(selected['opencode'], set(discovered) - {
            'microsoft-office-addin'})

        codex_catalog = json.loads((REPO_ROOT / '.agents/plugins'
                                    / 'marketplace.json').read_text(
                                        encoding='utf-8'))
        self.assertEqual(codex_catalog['name'], 'jala-agent-plugins')
        self.assertEqual(codex_catalog['interface'],
                         {'displayName': 'JALA Agent Plugins'})
        self.assertEqual(codex_catalog['plugins'], [{
            'name': name,
            'source': {'source': 'local', 'path': f'./{name}'},
            'policy': {'installation': 'AVAILABLE',
                       'authentication': 'ON_INSTALL'},
            'category': categories[name],
        } for name in sorted(selected['codex'])])

        claude_descriptions = {
            '9router-jala': 'Use a configured 9Router gateway for JALA chat, images, audio, embeddings, web search, and web fetch workflows.',
            'app-store-connect': 'Manage App Store Connect reports and apps, and read verified purchase/refund evidence through a separate App Store Server API connection.',
            'crisp-jala': 'Operate JALA Crisp conversations, messages, people profiles, and workspace data through REST API skills.',
            'felix-agent': 'Manage Felix deployments and API connections, or configure Codex to use a saved Felix instance.',
            'figma-ui': 'Create and refine Figma screens, components, diagrams, and prototypes.',
            'gog': 'Search and manage Gmail, Calendar, Drive, Docs, Sheets, and more.',
            'google-play-console': 'Manage Google Play Console through typed Android Publisher and Play Developer Reporting API actions.',
            'jala-app': 'Connect to JALA App and manage authorized farm, cultivation, stock, and business data.',
            'mattermost-jala': 'Search Mattermost, read channel threads, create channels, and post in JALA.',
            'metabase-jala': 'Connect to JALA Metabase for permission-scoped content and query workflows.',
            'odoo-jala-web': 'Automate personal Odoo JALA browser tasks and turn taught workflows into reusable personal skills.',
            'odoo-jala-xmlrpc': 'Read JALA Odoo records and discover schemas through a read-only XML-RPC client and workflow guidance.',
            'scheduler': 'Schedule prompts in existing ChatGPT/Codex desktop and Claude sessions with capability-aware setup.',
            'tableu-site-plugin': 'Query Tableau data and manage Prep workflows.',
        }
        claude_catalog = json.loads((REPO_ROOT / '.claude-plugin'
                                     / 'marketplace.json').read_text(
                                         encoding='utf-8'))
        self.assertEqual(claude_catalog['name'], 'jala-agent-plugins')
        self.assertEqual(
            claude_catalog['description'],
            'JALA agent plugins for App Store Connect, integrations, '
            'design, and productivity workflows.')
        self.assertEqual(claude_catalog['owner'], {'name': 'JALA'})
        self.assertEqual(set(claude_descriptions), selected['claude'])
        self.assertEqual(claude_catalog['plugins'], [{
            'name': name,
            'source': f'./{name}',
            'description': claude_descriptions[name],
        } for name in sorted(selected['claude'])])

    def test_committed_root_config_matches_published_schema_shape(self):
        # Pinned fragments of https://opencode.ai/config.json: top-level
        # keys, `skills` array-of-strings form, V2 mcp.servers Encoded
        # entries, and plugins string/{package, options} entries.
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
        # Tightened to what the generator emits (see
        # validate_opencode_config): local carries type/command/cwd/
        # environment/timeout, remote carries type/url only.
        local_keys = {
            'type', 'command', 'cwd', 'environment', 'timeout'}
        remote_keys = {'type', 'url'}
        generated = json.loads(
            (REPO_ROOT / 'opencode.json').read_text(encoding='utf-8'))
        self.assertLessEqual(set(generated), published_top_level)
        self.assertEqual(generated['$schema'], OPENCODE_SCHEMA)
        self.assertIsInstance(generated['skills'], list)
        self.assertTrue(generated['skills'])
        self.assertTrue(all(isinstance(entry, str) and entry
                            for entry in generated['skills']))
        self.assertLessEqual(set(generated['mcp']), {'servers', 'timeout'})
        servers = generated['mcp']['servers']
        self.assertIsInstance(servers, dict)
        self.assertTrue(servers)
        for name, server in servers.items():
            with self.subTest(server=name):
                self.assertIsInstance(server, dict)
                if server.get('type') == 'local':
                    self.assertLessEqual(set(server), local_keys)
                    self.assertIsInstance(server.get('command'), list)
                    self.assertTrue(server['command'])
                    self.assertTrue(all(isinstance(part, str) and part
                                        for part in server['command']))
                elif server.get('type') == 'remote':
                    self.assertLessEqual(set(server), remote_keys)
                    self.assertIsInstance(server.get('url'), str)
                    self.assertTrue(server['url'])
                else:
                    self.fail(f'unexpected mcp server type: {server.get("type")!r}')
        plugins = generated['plugins']
        self.assertIsInstance(plugins, list)
        self.assertTrue(plugins)
        for entry in plugins:
            # Generator emits string entries only (never the schema's
            # {package, options} object form).
            self.assertIsInstance(entry, str)
            self.assertTrue(entry)

    def test_committed_root_config_paths_resolve_inside_checkout(self):
        generated = json.loads(
            (REPO_ROOT / 'opencode.json').read_text(encoding='utf-8'))
        root = REPO_ROOT.resolve()

        def inside(entry):
            target = (REPO_ROOT / entry[2:]).resolve()
            return target.is_relative_to(root), target

        self.assertNotIn('${', json.dumps(generated))
        for entry in generated['skills']:
            self.assertTrue(entry.startswith('./'), entry)
            self.assertFalse(entry.startswith('/'), entry)
            resolved, target = inside(entry)
            self.assertTrue(resolved, entry)
            self.assertTrue(target.is_dir(), entry)
            contains_skill = any(target.glob('*.md')) or any(
                (child / 'SKILL.md').is_file()
                for child in target.iterdir() if child.is_dir())
            self.assertTrue(contains_skill, entry)
        for entry in generated['plugins']:
            self.assertIsInstance(entry, str)
            self.assertTrue(entry.startswith('./'), entry)
            resolved, target = inside(entry)
            self.assertTrue(resolved, entry)
            self.assertTrue(target.is_dir(), entry)
            self.assertTrue((target / 'package.json').is_file(), entry)
        for name, server in generated['mcp']['servers'].items():
            with self.subTest(server=name):
                if server['type'] == 'local':
                    cwd = server.get('cwd')
                    base = REPO_ROOT
                    if cwd is not None:
                        self.assertTrue(cwd.startswith('./'), cwd)
                        resolved, target = inside(cwd)
                        self.assertTrue(resolved, cwd)
                        self.assertTrue(target.is_dir(), cwd)
                        base = target
                    # OpenCode resolves relative command parts against
                    # the server cwd, so resolve them from there.
                    for part in server['command']:
                        if part.startswith('./'):
                            resolved_target = (base / part[2:]).resolve()
                            self.assertTrue(
                                resolved_target.is_relative_to(root), part)
                            self.assertTrue(resolved_target.is_file(), part)
                else:
                    self.assertTrue(server['url'].startswith('https://'))

    @unittest.skipUnless(shutil.which('opencode'), 'OpenCode CLI not available')
    def test_opencode_cli_loads_committed_root_config(self):
        # Smoke only (loadability): `opencode debug config` at the repo
        # root lists the merged config documents. Finding our document
        # with the expected skills/mcp/plugins entries proves the root
        # config is loaded; it does not prove skill discovery (see the
        # gog server discovery test -- a root prompt admission would
        # also spawn the root config's local MCP servers) and it does
        # not prove the scheduler plugin's setup() executed (on
        # v2.0.29 a config `plugins` entry may not run setup()).
        result = subprocess.run(['opencode', 'debug', 'config'],
                                capture_output=True, cwd=REPO_ROOT,
                                timeout=120)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        documents = json.loads(result.stdout.decode('utf-8'))
        ours = []
        for doc in documents:
            path = str(doc.get('path', '')).replace('\\', '/')
            if path.endswith('/opencode.json'):
                try:
                    if Path(path).resolve() == (REPO_ROOT / 'opencode.json').resolve():
                        ours.append(doc)
                except OSError:
                    continue
        self.assertTrue(ours, result.stdout.decode('utf-8', errors='replace'))
        info = ours[0].get('info', {})
        self.assertEqual(info.get('skills'), [
            './9router-jala/skills',
            './app-store-connect/skills',
            './crisp-jala/skills',
            './felix-agent/skills',
            './figma-ui/skills',
            './gog/skills',
            './google-play-console/skills',
            './jala-app/skills',
            './mattpocock-skills-engineering/skills',
            './mattpocock-skills-productivity/skills',
            './odoo-jala-web/skills',
            './odoo-jala-xmlrpc/skills',
            './scheduler/skills',
            './tableu-site-plugin/skills',
        ])
        self.assertEqual(set(info.get('mcp', {}).get('servers', {})),
                         {'figma_ui_mcp', 'mattermost_jala', 'metabase_jala',
                          'google_play_console'})
        self.assertEqual(info.get('plugins'), ['./scheduler/opencode'])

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
        # Ticket #22 widened the default set with scheduler (15 total),
        # which also triggers the root convenience configuration.
        self.make_scheduler_plugin()
        # Scan mode also merges both catalogs (#29); with no
        # declarations every fixture plugin is selected on every host.
        names = sorted((*batch, *mcp_batch, 'scheduler'))
        self.make_catalogs(
            [self.make_codex_entry(name) for name in names],
            [self.make_claude_entry(name) for name in names])
        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        for name in (*batch, *mcp_batch, 'scheduler'):
            self.assertTrue((self.repo / name / 'opencode.json').is_file(), name)
        self.assertTrue((self.repo / 'opencode.json').is_file())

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
        # Exclusion is declaration-driven (#29): an OpenCode-excluded
        # plugin is refused even when explicitly named, and the failure
        # names the canonical manifest and the regeneration command.
        manifest = {
            'name': 'sample', 'version': '0.1.0',
            'extensions': {'tech.jala': {'hosts': {
                'opencode': {
                    'selected': False,
                    'reason': 'Sample is not provided for OpenCode.'}}}},
        }
        self.put('sample/plugin.json', manifest)
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample task\n---\n')
        result = self.run_generator('sample')
        self.assertNotEqual(result.returncode, 0)
        stderr = result.stderr.decode('utf-8', errors='replace')
        self.assertIn('sample/plugin.json', stderr)
        self.assertIn('extensions.tech.jala.hosts.opencode', stderr)
        self.assertIn('Sample is not provided for OpenCode.', stderr)
        self.assertIn('python3 scripts/generate_opencode_config.py', stderr)
        self.assertFalse((self.repo / 'sample/opencode.json').exists())

    def test_malformed_hosts_declaration_is_refused(self):
        cases = {
            'namespace is not an object': 'all',
            'unknown namespace key': {'bogus': True},
            'hosts is not an object': {'hosts': []},
            'unknown host': {'hosts': {'cursor': {'selected': True}}},
            'host entry is not an object': {'hosts': {'opencode': True}},
            'selected is not a boolean': {
                'hosts': {'opencode': {'selected': 'yes'}}},
            'selected with a reason': {'hosts': {'opencode': {
                'selected': True, 'reason': 'not needed'}}},
            'excluded without a reason': {
                'hosts': {'opencode': {'selected': False}}},
            'excluded with a blank reason': {'hosts': {'opencode': {
                'selected': False, 'reason': '  '}}},
            'unknown host entry key': {'hosts': {'opencode': {
                'selected': True, 'bogus': 1}}},
        }
        for label, namespace in cases.items():
            with self.subTest(case=label):
                manifest = {
                    'name': 'sample', 'version': '0.1.0',
                    'extensions': {'tech.jala': namespace},
                }
                self.put('sample/plugin.json', manifest)
                self.write('sample/skills/sample-task/SKILL.md',
                           '---\nname: sample-task\n'
                           'description: Sample task\n---\n')
                generated = self.repo / 'sample/opencode.json'
                if generated.exists():
                    generated.unlink()
                result = self.run_generator('sample')
                self.assertNotEqual(result.returncode, 0, label)
                stderr = result.stderr.decode('utf-8', errors='replace')
                self.assertIn('sample/plugin.json', stderr, label)
                self.assertIn('extensions.tech.jala', stderr, label)
                self.assertFalse(generated.exists(), label)

    def test_scan_merges_catalogs_from_declarations(self):
        self.make_named_plugin('alpha', category='Design', hosts={
            'codex': {'selected': True}, 'claude': {'selected': True},
            'opencode': {'selected': True}})
        self.make_named_plugin('beta', hosts={
            'claude': {'selected': False,
                       'reason': 'Beta is not provided for Claude Code.'}})
        self.make_named_plugin('gamma', hosts={
            'opencode': {'selected': False,
                         'reason': 'Gamma is not provided for OpenCode.'}})
        # delta is selected everywhere but absent from both catalogs:
        # its entries are appended with template/root-derived fields.
        self.make_named_plugin('delta')
        # Non-plugin directories are ignored by scan discovery.
        self.write('docs/notes.md', 'not a plugin\n')

        stale_alpha = self.make_codex_entry('alpha', category='Stale')
        stale_alpha['policy'] = {'installation': 'FORGED',
                                 'authentication': 'FORGED'}
        self.make_catalogs(
            [self.make_codex_entry('gamma', category='Stale'),
             stale_alpha,
             self.make_codex_entry('beta'),
             self.make_codex_entry('ghost')],
            [self.make_claude_entry('alpha', 'Alpha hand copy.'),
             self.make_claude_entry('beta', 'Beta hand copy.'),
             self.make_claude_entry('gamma', 'Gamma hand copy.')])

        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))

        codex = self.catalog_entries('.agents/plugins/marketplace.json')
        # Existing order preserved, deselected/unknown dropped, the new
        # plugin appended, template policy and root category re-asserted.
        self.assertEqual([entry['name'] for entry in codex],
                         ['gamma', 'alpha', 'beta', 'delta'])
        by_name = {entry['name']: entry for entry in codex}
        for entry in codex:
            self.assertEqual(entry['policy'], {
                'installation': 'AVAILABLE',
                'authentication': 'ON_INSTALL'})
            self.assertEqual(entry['source'], {
                'source': 'local', 'path': f"./{entry['name']}"})
        self.assertEqual(by_name['alpha']['category'], 'Design')
        self.assertEqual(by_name['gamma']['category'], 'Productivity')
        self.assertEqual(by_name['delta']['category'], 'Productivity')

        claude_catalog = json.loads((self.repo / '.claude-plugin'
                                     / 'marketplace.json').read_text(
                                         encoding='utf-8'))
        self.assertEqual(claude_catalog['description'], 'Test catalog copy.')
        self.assertEqual(claude_catalog['owner'], {'name': 'JALA'})
        claude = claude_catalog['plugins']
        self.assertEqual([entry['name'] for entry in claude],
                         ['alpha', 'gamma', 'delta'])
        by_name = {entry['name']: entry for entry in claude}
        self.assertEqual(by_name['alpha']['description'], 'Alpha hand copy.')
        self.assertEqual(by_name['gamma']['description'], 'Gamma hand copy.')
        # Brand-new entry fallback: the root interface shortDescription.
        self.assertEqual(by_name['delta']['description'],
                         'delta short description.')
        self.assertEqual(by_name['delta']['source'], './delta')

        for name in ('alpha', 'beta', 'delta'):
            self.assertTrue(
                (self.repo / name / 'opencode.json').is_file(), name)
        self.assertFalse((self.repo / 'gamma/opencode.json').exists())
        root = json.loads((self.repo / 'opencode.json').read_text(
            encoding='utf-8'))
        self.assertEqual(root['skills'], [
            './alpha/skills', './beta/skills', './delta/skills'])

        clean = self.run_generator('--check')
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))

    def test_check_covers_catalog_drift(self):
        self.make_named_plugin('sample')
        self.make_catalogs([self.make_codex_entry('sample')],
                           [self.make_claude_entry('sample')])
        generated = self.run_generator()
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        catalog_path = self.repo / '.agents/plugins/marketplace.json'
        catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
        catalog['plugins'][0]['policy']['installation'] = 'FORGED'
        tampered = json.dumps(catalog, indent=2) + '\n'
        catalog_path.write_text(tampered, encoding='utf-8')

        drifted = self.run_generator('--check')
        self.assertNotEqual(drifted.returncode, 0)
        stderr = drifted.stderr.decode('utf-8', errors='replace')
        self.assertIn('.agents/plugins/marketplace.json', stderr)
        self.assertIn('extensions.tech.jala.hosts', stderr)
        self.assertIn('plugin.json', stderr)
        self.assertIn('python3 scripts/generate_opencode_config.py', stderr)
        self.assertEqual(catalog_path.read_text(encoding='utf-8'), tampered)

    def test_scan_fails_loud_when_a_catalog_is_missing(self):
        self.make_named_plugin('sample')
        result = self.run_generator()
        self.assertNotEqual(result.returncode, 0)
        stderr = result.stderr.decode('utf-8', errors='replace')
        self.assertIn('.agents/plugins/marketplace.json', stderr)
        self.assertIn('python3 scripts/generate_opencode_config.py', stderr)
        self.assertFalse((self.repo / 'opencode.json').exists())

    def test_stale_opencode_config_for_excluded_plugin(self):
        self.make_named_plugin('keeper')
        self.make_named_plugin('sample', hosts={
            'opencode': {'selected': False,
                         'reason': 'Sample is excluded from OpenCode.'}})
        self.make_catalogs(
            [self.make_codex_entry('keeper'),
             self.make_codex_entry('sample')],
            [self.make_claude_entry('keeper'),
             self.make_claude_entry('sample')])
        stale = self.repo / 'sample/opencode.json'
        stale.write_text('{}\n', encoding='utf-8')

        drifted = self.run_generator('--check')
        self.assertNotEqual(drifted.returncode, 0)
        stderr = drifted.stderr.decode('utf-8', errors='replace')
        self.assertIn('sample/opencode.json', stderr)
        self.assertIn('stale', stderr)
        self.assertIn('sample/plugin.json', stderr)
        self.assertIn('python3 scripts/generate_opencode_config.py', stderr)
        self.assertTrue(stale.is_file())

        generated = self.run_generator()
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8', errors='replace'))
        self.assertFalse(stale.exists())
        clean = self.run_generator('--check')
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))

    def test_scan_refuses_manifest_name_mismatch(self):
        self.put('sample/plugin.json', {'name': 'other', 'version': '0.1.0'})
        self.write('sample/skills/sample-task/SKILL.md',
                   '---\nname: sample-task\ndescription: Sample\n---\n')
        result = self.run_generator()
        self.assertNotEqual(result.returncode, 0)
        stderr = result.stderr.decode('utf-8', errors='replace')
        self.assertIn('sample/plugin.json', stderr)
        self.assertIn('other', stderr)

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
        # Smoke (loadability only): `opencode debug config` lists merged
        # config documents, proving the generated gog config is loaded
        # with its skills entry. Actual skill discovery needs instance
        # init (session creation + prompt admission) before the skill
        # list API returns generated skills; that is exercised by
        # test_opencode_cli_discovers_skills_from_generated_gog_config.
        # A bare skill-list call on a fresh instance returns no generated
        # skills on v2.0.29, so it is never asserted as discovery proof.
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

    @unittest.skipUnless(shutil.which('opencode'), 'OpenCode CLI not available')
    def test_opencode_cli_discovers_skills_from_generated_gog_config(self):
        # Discovery smoke (probed on v2.0.29): a bare GET /api/skill on a
        # fresh instance returns no generated skills. After proper
        # instance init -- session creation plus a prompt admission at
        # the gog location -- GET /api/skill?location[directory]=<gog>
        # lists the skills from the generated config. The gog config has
        # no MCP servers, so this never starts a local server process.
        gog = REPO_ROOT / 'gog'
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        password = 'opencode-config-smoke'
        auth = base64.b64encode(f'opencode:{password}'.encode()).decode()
        env = {**os.environ, 'OPENCODE_SERVER_PASSWORD': password}
        server = subprocess.Popen(
            ['opencode', 'serve', '--port', str(port)],
            cwd=gog, env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            base = f'http://127.0.0.1:{port}'

            def request(method, path, payload=None):
                data = json.dumps(payload).encode() if payload is not None else None
                req = urllib.request.Request(
                    base + path, data=data, method=method,
                    headers={'Authorization': f'Basic {auth}',
                             'Content-Type': 'application/json'})
                with urllib.request.urlopen(req, timeout=15) as response:
                    return json.loads(response.read().decode('utf-8'))

            deadline = time.monotonic() + 30
            while True:
                try:
                    request('GET', '/api/plugin')
                    break
                except Exception:
                    if time.monotonic() > deadline or server.poll() is not None:
                        self.fail('OpenCode server did not become ready')
                    time.sleep(0.5)
            session = request('POST', '/api/session', {})['data']['id']
            request('POST', f'/api/session/{session}/prompt',
                    {'text': 'skill discovery smoke'})
            query = urllib.parse.urlencode({'location[directory]': str(gog)})
            listed = request('GET', f'/api/skill?{query}')
            ids = {entry.get('id') for entry in listed.get('data', [])}
            self.assertIn('gog', ids)
            self.assertIn('gog-gmail', ids)
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()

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
                'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3'], 'timeout': LOCAL_TIMEOUT}}},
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
            'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3'], 'timeout': LOCAL_TIMEOUT}}})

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
                'cwd': '.', 'timeout': LOCAL_TIMEOUT}}},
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
            'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3'], 'timeout': LOCAL_TIMEOUT}}})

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
            'type': 'local', 'command': ['npx', '-y', 'sample-mcp@1.2.3'], 'timeout': LOCAL_TIMEOUT}}})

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

    def test_untranslatable_host_placeholder_in_mcp_env_is_refused(self):
        # A leftover placeholder in a legacy (non-canonical) env value
        # must fail naming the plugin and server, not be dropped.
        self.make_sample_plugin()
        self.put('sample/mcp.json', {'mcpServers': {'sample_mcp': {
            'type': 'stdio', 'command': 'python3',
            'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
            'env': {'TOKEN_FILE': '${ELSEWHERE}/token'}}}})
        result = self.run_generator('sample')
        self.assertNotEqual(result.returncode, 0)
        stderr = result.stderr.decode('utf-8', errors='replace')
        self.assertIn('sample', stderr)
        self.assertIn('sample_mcp', stderr)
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
                    'command': ['npx', '-y', 'figma-ui-mcp@2.5.26'], 'timeout': LOCAL_TIMEOUT}}},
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
                'cwd': '.', 'timeout': LOCAL_TIMEOUT}}},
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

    # --- MCP dialect derivation (#31) ---
    # Seam: the generator CLI over a fixture repo (plus, for the
    # committed-files test below, the real repo tree), exactly like the
    # OpenCode-config tests above. Expected documents are literals from
    # the #28/#31 mapping rules, not recomputed by generator logic.

    def derivation_servers(self):
        return {
            'sample_local': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py', '--flag'],
                'env': {'PLUGIN_DIR': '${PLUGIN_ROOT}'},
                'cwd': '${PLUGIN_ROOT}'},
            'sample_remote': {
                'type': 'http', 'url': 'https://example.com/mcp'},
            'sample_bare': {
                'command': 'npx', 'args': ['-y', 'sample-mcp@1.0.0']},
        }

    def expected_portable_servers(self):
        return {
            'sample_local': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py', '--flag'],
                'env': {'PLUGIN_DIR': '${PLUGIN_ROOT}'},
                'cwd': '${PLUGIN_ROOT}'},
            'sample_remote': {
                'type': 'streamable-http', 'url': 'https://example.com/mcp'},
            'sample_bare': {
                'type': 'stdio', 'command': 'npx',
                'args': ['-y', 'sample-mcp@1.0.0']},
        }

    def expected_claude_servers(self):
        # Claude dialect: ${CLAUDE_PLUGIN_ROOT}, no cwd, `http` kept,
        # canonical `type` presence preserved for stdio (sample_bare
        # carries no type in the canonical file and none here).
        return {
            'sample_local': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${CLAUDE_PLUGIN_ROOT}/scripts/entrypoint.py',
                         '--flag'],
                'env': {'PLUGIN_DIR': '${CLAUDE_PLUGIN_ROOT}'}},
            'sample_remote': {
                'type': 'http', 'url': 'https://example.com/mcp'},
            'sample_bare': {
                'command': 'npx', 'args': ['-y', 'sample-mcp@1.0.0']},
        }

    def test_scan_derives_portable_and_claude_mcp_from_canonical_only(self):
        # Derivation source is pinned to <plugin>/.mcp.json (#31
        # hazard): stale portable / Claude derivative decoys, and host
        # manifests pointing at them, must not hijack derivation or
        # the OpenCode translation.
        self.make_named_plugin('sample')
        self.put('sample/.mcp.json',
                 {'mcpServers': self.derivation_servers()})
        self.put('sample/mcp.json', {'mcpServers': {'decoy_portable': {
            'type': 'stdio', 'command': 'decoy', 'args': []}}})
        self.put('sample/.mcp.claude.json', {'mcpServers': {
            'decoy_claude': {
                'command': 'decoy',
                'args': ['${CLAUDE_PLUGIN_ROOT}/decoy.py']}}})
        manifest = {'name': 'sample', 'version': '0.1.0'}
        self.put('sample/.codex-plugin/plugin.json',
                 {**manifest, 'mcpServers': './mcp.json'})
        self.put('sample/.claude-plugin/plugin.json',
                 {**manifest, 'mcpServers': './.mcp.claude.json'})
        self.make_catalogs([self.make_codex_entry('sample')],
                           [self.make_claude_entry('sample')])

        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))

        portable = json.loads((self.repo / 'sample/mcp.json').read_text(
            encoding='utf-8'))
        self.assertEqual(portable, {
            '$schema': MCP_SCHEMA,
            'mcpServers': self.expected_portable_servers()})
        claude = json.loads((self.repo / 'sample/.mcp.claude.json')
                            .read_text(encoding='utf-8'))
        self.assertEqual(claude, {
            'mcpServers': self.expected_claude_servers()})
        self.assertNotIn('${PLUGIN_ROOT}', json.dumps(claude))
        for server in claude['mcpServers'].values():
            self.assertNotIn('cwd', server)

        generated = json.loads((self.repo / 'sample/opencode.json')
                               .read_text(encoding='utf-8'))
        servers = generated['mcp']['servers']
        self.assertEqual(set(servers), {
            'sample_local', 'sample_remote', 'sample_bare'})
        self.assertEqual(servers['sample_local']['command'],
                         ['python3', './scripts/entrypoint.py', '--flag'])
        self.assertEqual(servers['sample_local']['cwd'], '.')
        # Canonical `env` is emitted as OpenCode `environment` with the
        # same ${PLUGIN_ROOT} translation as args (never dropped).
        self.assertEqual(servers['sample_local']['environment'],
                         {'PLUGIN_DIR': '.'})
        self.assertNotIn('environment', servers['sample_remote'])
        self.assertNotIn('CLAUDE_PLUGIN_ROOT', json.dumps(generated))
        self.assertNotIn('decoy', json.dumps(generated))

        root_generated = json.loads((self.repo / 'opencode.json')
                                    .read_text(encoding='utf-8'))
        self.assertEqual(
            root_generated['mcp']['servers']['sample_local']['environment'],
            {'PLUGIN_DIR': './sample'})

        clean = self.run_generator('--check')
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))

    def test_partial_run_derives_mcp_dialects_for_named_plugin(self):
        # Mirrors google-play-console: canonical .mcp.json only, no
        # portable file yet; a named (partial) run creates both
        # derivatives next to the per-plugin OpenCode config.
        self.make_sample_plugin()
        self.put('sample/.mcp.json', {'mcpServers': {
            'sample_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        self.assertEqual(
            json.loads((self.repo / 'sample/mcp.json').read_text(
                encoding='utf-8')),
            {'$schema': MCP_SCHEMA, 'mcpServers': {'sample_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        self.assertEqual(
            json.loads((self.repo / 'sample/.mcp.claude.json').read_text(
                encoding='utf-8')),
            {'mcpServers': {'sample_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${CLAUDE_PLUGIN_ROOT}/scripts/entrypoint.py']}}})

    def test_claude_excluded_plugin_gets_portable_mcp_without_claude(self):
        # Office-shaped exclusion on Claude only: portable derivation
        # is host-independent, the Claude derivative follows the
        # declaration.
        self.make_named_plugin('sample', hosts={
            'claude': {'selected': False,
                       'reason': 'Sample is not provided for Claude.'}})
        self.put('sample/.mcp.json', {'mcpServers': {
            'sample_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        result = self.run_generator('sample')
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        self.assertTrue((self.repo / 'sample/mcp.json').is_file())
        self.assertFalse((self.repo / 'sample/.mcp.claude.json').exists())

    def test_scan_derives_portable_for_opencode_excluded_mcp_plugin(self):
        # microsoft-office-addin shape: excluded from both Claude and
        # OpenCode, so scan mode emits no opencode.json and no Claude
        # derivative for it, but its portable mcp.json (Codex) is
        # still generated from the canonical file.
        self.make_named_plugin('keeper')
        self.make_named_plugin('sample', hosts={
            'claude': {'selected': False,
                       'reason': 'Sample is not provided for Claude.'},
            'opencode': {'selected': False,
                         'reason': 'Sample is not provided for OpenCode.'}})
        self.put('sample/.mcp.json', {'mcpServers': {
            'sample_mcp': {
                'type': 'stdio', 'command': 'node',
                'args': ['${PLUGIN_ROOT}/bootstrap.mjs'],
                'cwd': '${PLUGIN_ROOT}'}}})
        self.make_catalogs(
            [self.make_codex_entry('keeper'),
             self.make_codex_entry('sample')],
            [self.make_claude_entry('keeper')])
        result = self.run_generator()
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))
        self.assertEqual(
            json.loads((self.repo / 'sample/mcp.json').read_text(
                encoding='utf-8')),
            {'$schema': MCP_SCHEMA, 'mcpServers': {'sample_mcp': {
                'type': 'stdio', 'command': 'node',
                'args': ['${PLUGIN_ROOT}/bootstrap.mjs'],
                'cwd': '${PLUGIN_ROOT}'}}})
        self.assertFalse((self.repo / 'sample/.mcp.claude.json').exists())
        self.assertFalse((self.repo / 'sample/opencode.json').exists())
        self.assertTrue((self.repo / 'keeper/opencode.json').is_file())

    def test_mcp_derivation_fails_loud_on_unmappable_shapes(self):
        # Each shape below must fail non-zero naming the plugin and
        # the server, and must write no generated artifact (#31 /
        # notes §4). Headers fail in any form (credential-bearing or
        # expansion-dependent alike) -- the accepted strictness,
        # since no in-repo server needs them.
        cases = {
            'placeholder in portable command': {
                'type': 'stdio', 'command': '${PLUGIN_ROOT}/server.py',
                'args': []},
            'unknown placeholder in command': {
                'type': 'stdio', 'command': '${ELSEWHERE}/server.py',
                'args': []},
            'ws server': {
                'type': 'ws', 'url': 'wss://example.com/mcp'},
            'oauth field': {
                'type': 'http', 'url': 'https://example.com/mcp',
                'oauth': {'authorizationServer': 'https://example.com'}},
            'headersHelper field': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/server.py'],
                'headersHelper': 'python3 ${PLUGIN_ROOT}/headers.py'},
            'credential-bearing headers': {
                'type': 'http', 'url': 'https://example.com/mcp',
                'headers': {'Authorization': 'Bearer secret'}},
            'expansion-dependent headers': {
                'type': 'http', 'url': 'https://example.com/mcp',
                'headers': {'X-Token': '${PLUGIN_ROOT}/token'}},
            'bearerToken field': {
                'type': 'stdio', 'command': 'npx',
                'args': ['-y', 'sample-mcp@1.0.0'],
                'bearerToken': 'secret'},
            'env_vars field': {
                'type': 'stdio', 'command': 'npx',
                'args': ['-y', 'sample-mcp@1.0.0'],
                'env_vars': {'TOKEN': 'secret'}},
            'unknown placeholder in args': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${ELSEWHERE}/server.py']},
            'unknown placeholder in env': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/server.py'],
                'env': {'TOKEN_FILE': '${ELSEWHERE}/token'}},
            'unknown placeholder in cwd': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/server.py'],
                'cwd': '${ELSEWHERE}'},
            'placeholder in url': {
                'type': 'http', 'url': 'https://${ELSEWHERE}/mcp'},
            'malformed placeholder in args': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT/server.py']},
            'relative args with subdir cwd': {
                'type': 'stdio', 'command': 'python3',
                'args': ['./server.py'], 'cwd': 'subdir'},
            'relative args with plugin subdir cwd': {
                'type': 'stdio', 'command': 'python3',
                'args': ['scripts/server.py'],
                'cwd': '${PLUGIN_ROOT}/subdir'},
            'bare relative arg with subdir cwd': {
                'type': 'stdio', 'command': 'python3',
                'args': ['server.py'], 'cwd': 'subdir'},
        }
        self.make_sample_plugin()
        for label, server in cases.items():
            with self.subTest(case=label):
                for stale in ('sample/mcp.json',
                              'sample/.mcp.claude.json',
                              'sample/opencode.json'):
                    path = self.repo / stale
                    if path.exists():
                        path.unlink()
                self.put('sample/.mcp.json',
                         {'mcpServers': {'sample_mcp': server}})
                result = self.run_generator('sample')
                self.assertNotEqual(result.returncode, 0, label)
                stderr = result.stderr.decode('utf-8', errors='replace')
                self.assertIn('sample', stderr, label)
                self.assertIn('sample_mcp', stderr, label)
                self.assertFalse(
                    (self.repo / 'sample/opencode.json').exists(), label)
                self.assertFalse(
                    (self.repo / 'sample/mcp.json').exists(), label)
                self.assertFalse(
                    (self.repo / 'sample/.mcp.claude.json').exists(),
                    label)

    def test_stale_claude_mcp_for_claude_excluded_plugin(self):
        # Scan mode owns .mcp.claude.json: a leftover for a
        # Claude-excluded MCP plugin is stale drift, and generation
        # removes it (the portable derivative stays).
        self.make_named_plugin('sample', hosts={
            'claude': {'selected': False,
                       'reason': 'Sample is not provided for Claude.'}})
        self.put('sample/.mcp.json', {'mcpServers': {
            'sample_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        self.make_catalogs([self.make_codex_entry('sample')], [])
        stale = self.repo / 'sample/.mcp.claude.json'
        stale.write_text('{}\n', encoding='utf-8')

        drifted = self.run_generator('--check')
        self.assertNotEqual(drifted.returncode, 0)
        stderr = drifted.stderr.decode('utf-8', errors='replace')
        self.assertIn('sample/.mcp.claude.json', stderr)
        self.assertIn('stale', stderr)
        self.assertIn('sample/plugin.json', stderr)
        self.assertIn('python3 scripts/generate_opencode_config.py',
                      stderr)
        self.assertTrue(stale.is_file())

        generated = self.run_generator()
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8',
                                                 errors='replace'))
        self.assertFalse(stale.exists())
        self.assertTrue((self.repo / 'sample/mcp.json').is_file())
        clean = self.run_generator('--check')
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))

    def test_stale_mcp_derivatives_when_canonical_disappears(self):
        # Leftover portable/Claude derivatives whose canonical
        # .mcp.json was removed are stale in scan mode; generation
        # removes them and converges in one run (the OpenCode config
        # is re-rendered without the portable fallback source).
        self.make_named_plugin('sample')
        self.put('sample/.mcp.json', {'mcpServers': {
            'sample_mcp': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}}})
        self.make_catalogs([self.make_codex_entry('sample')],
                           [self.make_claude_entry('sample')])
        generated = self.run_generator()
        self.assertEqual(generated.returncode, 0,
                         generated.stderr.decode('utf-8',
                                                 errors='replace'))
        self.assertTrue((self.repo / 'sample/mcp.json').is_file())
        self.assertTrue((self.repo / 'sample/.mcp.claude.json').is_file())
        (self.repo / 'sample/.mcp.json').unlink()

        drifted = self.run_generator('--check')
        self.assertNotEqual(drifted.returncode, 0)
        stderr = drifted.stderr.decode('utf-8', errors='replace')
        self.assertIn('sample/mcp.json', stderr)
        self.assertIn('sample/.mcp.claude.json', stderr)
        self.assertIn('stale', stderr)
        self.assertTrue((self.repo / 'sample/mcp.json').is_file())

        regenerated = self.run_generator()
        self.assertEqual(regenerated.returncode, 0,
                         regenerated.stderr.decode(
                             'utf-8', errors='replace'))
        self.assertFalse((self.repo / 'sample/mcp.json').exists())
        self.assertFalse((self.repo / 'sample/.mcp.claude.json').exists())
        clean = self.run_generator('--check')
        self.assertEqual(clean.returncode, 0,
                         clean.stderr.decode('utf-8', errors='replace'))
        config = json.loads((self.repo / 'sample/opencode.json')
                            .read_text(encoding='utf-8'))
        self.assertEqual(config, {
            '$schema': OPENCODE_SCHEMA, 'skills': ['./skills']})

    def test_committed_mcp_derivatives_match_canonical_sources(self):
        # Committed generated dialects for the 5 MCP plugins (#31):
        # portable mcp.json for all five (google-play-console gains
        # the file it lacked), .mcp.claude.json for the four
        # Claude-selected plugins and none for the Claude-excluded
        # microsoft-office-addin. Expected documents are literals
        # from the #28 mapping rules; the previously hand-maintained
        # portable files must regenerate semantically unchanged
        # (microsoft-office-addin's reformat is formatting only).
        expected_portable = {
            'figma-ui': {'figma_ui_mcp': {
                'type': 'stdio', 'command': 'npx',
                'args': ['-y', 'figma-ui-mcp@2.5.26']}},
            'google-play-console': {'google_play_console': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${PLUGIN_ROOT}/scripts/entrypoint.py'],
                'cwd': '${PLUGIN_ROOT}'}},
            'mattermost-jala': {'mattermost_jala': {
                'type': 'streamable-http',
                'url': 'https://mattermost.jala.tech/plugins/'
                       'mattermost-ai/mcp-server/mcp'}},
            'metabase-jala': {'metabase_jala': {
                'type': 'streamable-http',
                'url': 'https://metabase.jala.tech/api/metabase-mcp'}},
            'microsoft-office-addin': {'microsoft_office_addin': {
                'type': 'stdio', 'command': 'node',
                'args': ['${PLUGIN_ROOT}/bootstrap.mjs'],
                'cwd': '${PLUGIN_ROOT}'}},
        }
        expected_claude = {
            'figma-ui': {'figma_ui_mcp': {
                'command': 'npx',
                'args': ['-y', 'figma-ui-mcp@2.5.26']}},
            'google-play-console': {'google_play_console': {
                'type': 'stdio', 'command': 'python3',
                'args': ['${CLAUDE_PLUGIN_ROOT}/scripts/entrypoint.py']}},
            'mattermost-jala': {'mattermost_jala': {
                'type': 'http',
                'url': 'https://mattermost.jala.tech/plugins/'
                       'mattermost-ai/mcp-server/mcp'}},
            'metabase-jala': {'metabase_jala': {
                'type': 'http',
                'url': 'https://metabase.jala.tech/api/metabase-mcp'}},
        }
        for name, servers in expected_portable.items():
            with self.subTest(portable=name):
                generated = json.loads(
                    (REPO_ROOT / name / 'mcp.json').read_text(
                        encoding='utf-8'))
                self.assertEqual(generated, {
                    '$schema': MCP_SCHEMA, 'mcpServers': servers})
        for name, servers in expected_claude.items():
            with self.subTest(claude=name):
                path = REPO_ROOT / name / '.mcp.claude.json'
                self.assertTrue(path.is_file(), name)
                text = path.read_text(encoding='utf-8')
                generated = json.loads(text)
                self.assertEqual(generated, {'mcpServers': servers})
                # Redeclare-all invariant, checked against the
                # canonical file parsed independently here.
                canonical = json.loads(
                    (REPO_ROOT / name / '.mcp.json').read_text(
                        encoding='utf-8'))
                self.assertEqual(set(servers),
                                 set(canonical['mcpServers']))
                self.assertNotIn('${PLUGIN_ROOT}', text)
                for server in servers.values():
                    self.assertNotIn('cwd', server)
        self.assertFalse(
            (REPO_ROOT / 'microsoft-office-addin'
             / '.mcp.claude.json').exists())
        result = subprocess.run([sys.executable, str(SCRIPT), '--check'],
                                capture_output=True, cwd=REPO_ROOT)
        self.assertEqual(result.returncode, 0,
                         result.stderr.decode('utf-8', errors='replace'))


if __name__ == '__main__':
    unittest.main()
