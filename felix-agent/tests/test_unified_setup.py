"""Unified credential admission and native-client configuration contracts."""

import http.client
import io
import json
import os
from pathlib import Path
import threading
import unittest
from unittest.mock import patch

import test_agents_api as fixtures
import codex_setup
import opencode_setup
from manage import main
from runtime import FelixError
import unified_setup


class UnifiedSetupTests(fixtures.StateCase):
    def setUp(self):
        super().setUp()
        self.codex = self.home / 'codex'
        self.config = self.home / 'opencode.jsonc'
        self.environment = patch.dict(os.environ, {
            'CODEX_HOME': str(self.codex),
            'CLAUDE_DESKTOP_CONFIG_DIR': str(self.home / 'claude-desktop' / 'configLibrary'),
        })
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.network = patch('unified_setup.Client.request', return_value={'id': 'agent_felix'})
        self.request = self.network.start()
        self.addCleanup(self.network.stop)
        self.payload = {'base_url': 'https://one.example', 'api_key': fixtures.TEST_KEY,
                        'model_name': 'My assistant', 'client': 'opencode'}

    def test_one_submission_saves_connection_and_configures_opencode(self):
        result = unified_setup.connect(self.store, 'one', self.payload, config=self.config)
        self.assertEqual(self.store.load('one')['base_url'], 'https://one.example/v1')
        doc = opencode_setup.Document(self.config.read_bytes()).value
        provider = doc['providers']['felix-agent-one']
        self.assertEqual(provider['models']['felix']['name'], 'My assistant')
        self.assertEqual(provider['models']['felix']['modelID'], 'felix')
        self.assertEqual(result['client'], 'opencode')
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))
        self.assertNotIn(fixtures.TEST_KEY, self.config.read_text())

    def test_codex_selection_only_configures_codex(self):
        result = unified_setup.connect(self.store, 'one', {**self.payload, 'client': 'codex'})
        doc = codex_setup.parse_config((self.codex / 'config.toml').read_bytes())
        self.assertEqual(doc['model'], 'felix')
        self.assertEqual(json.loads(Path(result['catalog_path']).read_text())['models'][0]['display_name'], 'My assistant')
        self.assertFalse(self.config.exists())
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))

    def test_invalid_fields_and_failed_discovery_do_not_save(self):
        for update in [{'client': 'other'}, {'client': []}, {'api_key': 'short'}, {'model_name': 'bad\nname'}]:
            with self.assertRaises(FelixError):
                unified_setup.connect(self.store, 'one', {**self.payload, **update}, config=self.config)
        self.request.assert_not_called()
        self.request.side_effect = FelixError('HTTP 401')
        with self.assertRaises(FelixError):
            unified_setup.connect(self.store, 'one', self.payload, config=self.config)
        self.assertEqual(self.store.list(), [])
        self.assertFalse(self.config.exists())

    def test_failed_client_setup_reports_saved_connection_and_keeps_config(self):
        self.config.write_text('invalid json')
        with self.assertRaisesRegex(FelixError, 'Connection saved') as error:
            unified_setup.connect(self.store, 'one', self.payload, config=self.config)
        self.assertTrue(error.exception.details['connection_saved'])
        self.assertEqual(self.config.read_text(), 'invalid json')
        self.assertEqual(self.store.load('one')['base_url'], 'https://one.example/v1')

    def test_concurrent_rotation_cannot_redirect_client_setup(self):
        original = self.store.save
        def rotate(*args):
            saved = original(*args)
            original('one', 'https://replacement.example', fixtures.TEST_KEY + '_rotated')
            return saved
        with patch.object(self.store, 'save', side_effect=rotate):
            with self.assertRaisesRegex(FelixError, 'changed during setup'):
                unified_setup.connect(self.store, 'one', self.payload, config=self.config)
        self.assertEqual(self.request.call_count, 1)
        self.assertFalse(self.config.exists())
        self.assertEqual(self.store.load('one')['base_url'], 'https://replacement.example/v1')

    def test_form_submission_handles_all_fields_and_returns_no_key(self):
        # The unified form is a saved-connection chooser: save first, then post
        # the {connection, client, model_name} shape the page actually sends.
        self.store.save('one', 'https://one.example', fixtures.TEST_KEY)
        with unified_setup.setup_server(self.store, 'one', config=self.config) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                conn.request('GET', '/')
                html = conn.getresponse().read().decode()
                self.assertIn('Set up a Felix client', html)
                self.assertNotIn('__CLIENT_OPTIONS__', html)
                self.assertNotIn(fixtures.TEST_KEY, html)
                headers = {'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{server.server_port}',
                           'X-Setup-Token': server.setup_url.split('#session=', 1)[1]}
                posted = {'connection': 'one', 'client': 'opencode', 'model_name': 'My assistant'}
                conn.request('POST', '/api/setup', body=json.dumps(posted), headers=headers)
                response = conn.getresponse()
                body = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertEqual(json.loads(body)['client'], 'opencode')
                self.assertNotIn(fixtures.TEST_KEY, body)
                doc = opencode_setup.Document(self.config.read_bytes()).value
                self.assertEqual(doc['providers']['felix-agent-one']['models']['felix']['name'], 'My assistant')
                conn.close()
            finally:
                server.shutdown()
                thread.join(timeout=2)

    def test_setup_client_parser_accepts_claude(self):
        from manage import parser
        parsed = parser().parse_args(['setup-client', '--client', 'claude'])
        self.assertEqual(parsed.client, 'claude')

    def test_setup_client_parser_accepts_claude_desktop(self):
        from manage import parser
        parsed = parser().parse_args(['setup-client', '--client', 'claude-desktop'])
        self.assertEqual(parsed.client, 'claude-desktop')

    def test_claude_desktop_selection_configures_desktop_profile(self):
        with patch('claude_setup.configure_desktop', return_value={
                'connection': 'one', 'profile_name': 'Felix Agent', 'active': True}) as configure:
            result = unified_setup.connect(self.store, 'one', {**self.payload, 'client': 'claude-desktop'})
        self.assertEqual(result['client'], 'claude-desktop')
        self.assertEqual(configure.call_args.args[1], 'one')
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(result))

    def test_cli_explicit_connection_and_options(self):
        with patch('manage.Connections', return_value=self.store), patch('manage.importlib.util.find_spec', return_value=object()), patch('sys.stdout', io.StringIO()):
            with patch('unified_setup.setup_web', return_value={'client': 'codex'}) as setup:
                self.assertEqual(main(['--connection', 'one', 'setup-client', '--client', 'codex', '--model-name', 'My assistant']), 0)
                self.assertEqual(setup.call_args.kwargs['client'], 'codex')
                self.assertEqual(setup.call_args.kwargs['model_name'], 'My assistant')
            # Unmocked, the real form refuses an empty connection store.
            self.assertEqual(main(['setup-client']), 1)


if __name__ == '__main__':
    unittest.main()
