"""OpenCode config, restore, chooser and environment-only credential contracts."""

import http.client
import io
import json
import os
from pathlib import Path
import stat
import threading
import unittest
from unittest.mock import patch

import test_agents_api as fixtures
import opencode_setup as setup
from jsonc_config import Document
from manage import main
from runtime import FelixError


class OpenCodeSetupTests(fixtures.StateCase):
    def setUp(self):
        super().setUp()
        self.config = self.home / 'opencode.jsonc'
        self.store.save('one', 'https://one.example', fixtures.TEST_KEY + '_one')
        self.store.save('two', 'https://two.example', fixtures.TEST_KEY + '_two')
        self.network = patch('opencode_setup.Client.request', return_value={'id': 'agent_felix'})
        self.request = self.network.start()
        self.addCleanup(self.network.stop)

    def apply(self, name='one', **kwargs):
        return setup.configure(self.store, name, self.config, **kwargs)

    def doc(self):
        return Document(self.config.read_bytes()).value

    def test_selected_instance_jsonc_comments_and_no_secret_copy(self):
        other = '"other": {"settings": {"baseURL": "https://other.example"}}'
        self.config.write_text('{\n// personal preferences\n"model":"other/local",\n"providers":{/* keep provider */' + other + ',},\n"permission": {"shell": "ask"},\n}\n')
        result = self.apply('two')
        doc = self.doc()
        self.assertEqual(doc['model'], 'felix-agent-two/felix')
        provider = doc['providers']['felix-agent-two']
        self.assertEqual(provider['settings'], {'baseURL': 'https://two.example/v1', 'transport': 'websocket'})
        self.assertEqual(provider['package'], '@opencode/ai/providers/openai/responses')
        self.assertEqual(provider['models']['felix']['modelID'], 'felix')
        self.assertEqual(provider['env'], [setup.environment_key('two')])
        self.assertIn(other, self.config.read_text())
        self.assertIn('// personal preferences', self.config.read_text())
        self.assertIn('/* keep provider */', self.config.read_text())
        self.assertEqual(doc['permission'], {'shell': 'ask'})
        for output in [self.config.read_text(), setup.state_path(self.config).read_text(), json.dumps(result)]:
            self.assertNotIn(fixtures.TEST_KEY, output)
        if os.name != 'nt':
            self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o600)

    def test_switch_revert_inactive_and_restore_original_model(self):
        self.config.write_text('{"model":"previous/local", "providers": {"previous":{}}, "custom":true}')
        self.apply()
        self.apply('two', transport='http')
        self.assertTrue(setup.status('two', self.config)['active'])
        setup.revert(self.store, 'one', self.config)
        self.assertEqual(self.doc()['model'], 'felix-agent-two/felix')
        setup.revert(self.store, 'two', self.config)
        self.assertEqual(self.doc(), {'model': 'previous/local', 'providers': {'previous': {}}, 'custom': True})
        self.assertFalse(setup.revert(self.store, 'two', self.config)['reverted'])
        self.assertEqual(self.store.load('two')['api_key'], fixtures.TEST_KEY + '_two')

    def test_later_model_and_provider_customizations_are_retained(self):
        self.apply()
        self.config.write_bytes(Document(self.config.read_bytes()).edit(('model',), 'custom/local').bytes())
        setup.revert(self.store, 'one', self.config)
        self.assertEqual(self.doc()['model'], 'custom/local')
        self.apply()
        self.config.write_bytes(Document(self.config.read_bytes()).edit(('providers', 'felix-agent-one', 'name'), 'Edited').bytes())
        self.assertTrue(setup.revert(self.store, 'one', self.config)['retained_custom_provider'])
        with self.assertRaises(FelixError): self.apply()
        self.assertEqual(self.doc()['providers']['felix-agent-one']['name'], 'Edited')

    def test_invalid_or_conflicting_config_stops_before_credential_access(self):
        for text in ['{"model":', '{"model":"a","model":"b"}', '{"providers":[]}', '{"model":42}', '{"providers":{"felix-agent-one":{}}}']:
            self.config.write_text(text)
            with patch.object(self.store, 'load', side_effect=AssertionError('credential access')):
                with self.assertRaises(FelixError): self.apply()
            self.assertEqual(self.config.read_text(), text)
        self.request.assert_not_called()

    def test_network_rotation_and_concurrent_edits_preserve_config(self):
        self.config.write_text('{"model":"previous"}')
        original = self.config.read_bytes()
        self.request.side_effect = FelixError('HTTP 401')
        with self.assertRaises(FelixError): self.apply()
        self.assertEqual(self.config.read_bytes(), original)
        self.request.side_effect = lambda *a, **kw: self.store.save('one', 'https://one.example', fixtures.TEST_KEY + '_rotated')
        with self.assertRaises(FelixError): self.apply()
        self.assertEqual(self.config.read_bytes(), original)
        self.request.side_effect = lambda *a, **kw: self.config.write_text('{"edited":true}')
        with self.assertRaises(FelixError): self.apply()
        self.assertEqual(self.doc(), {'edited': True})
        self.assertFalse(setup.state_path(self.config).exists())

    def test_failed_write_rolls_back_state(self):
        from codex_setup import private_write
        def write(path, raw):
            if path == self.config: raise OSError('disk full')
            private_write(path, raw)
        with patch('codex_setup.private_write', side_effect=write):
            with self.assertRaises(FelixError) as error: self.apply()
        self.assertTrue(error.exception.details['rollback_completed'])
        self.assertFalse(self.config.exists())
        self.assertFalse(setup.state_path(self.config).exists())

    @unittest.skipIf(os.name == 'nt', 'Needs symlink privilege')
    def test_symlink_is_rejected_before_network(self):
        target = self.home / 'target'
        target.write_text('{}')
        self.config.symlink_to(target)
        with self.assertRaises(FelixError): self.apply()
        self.request.assert_not_called()
        self.assertEqual(target.read_text(), '{}')

    def test_launcher_uses_only_selected_key_in_child_environment(self):
        self.apply('two')
        with patch('opencode_setup.subprocess.run') as run:
            run.return_value.returncode = 7
            result = setup.launch(self.store, 'two', self.config, ['--', 'run', 'hello'])
        args, kwargs = run.call_args
        self.assertEqual(args[0], ['opencode', 'run', 'hello'])
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(args))
        self.assertEqual(kwargs['env'][setup.environment_key('two')], fixtures.TEST_KEY + '_two')
        self.assertNotIn(setup.environment_key('one'), kwargs['env'])
        self.assertNotIn(setup.environment_key('two'), os.environ)
        self.assertEqual(result['exit_code'], 7)
        self.store.save('two', 'https://changed.example', fixtures.TEST_KEY + '_changed')
        with patch('opencode_setup.subprocess.run') as run:
            with self.assertRaises(FelixError): setup.launch(self.store, 'two', self.config)
            run.assert_not_called()

    def test_key_rotation_needs_no_config_copy_and_env_names_do_not_collide(self):
        self.apply()
        self.store.save('one', 'https://one.example', fixtures.TEST_KEY + '_rotated')
        with patch('opencode_setup.subprocess.run') as run:
            run.return_value.returncode = 0
            setup.launch(self.store, 'one', self.config)
        self.assertEqual(run.call_args.kwargs['env'][setup.environment_key('one')], fixtures.TEST_KEY + '_rotated')
        self.assertNotEqual(setup.environment_key('a-b'), setup.environment_key('a_b'))

    def test_chooser_submits_only_connection(self):
        with setup.setup_server(self.store, path=self.config) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                conn.request('GET', '/')
                document = conn.getresponse().read().decode()
                self.assertIn('value="two"', document)
                self.assertNotIn(fixtures.TEST_KEY, document)
                headers = {'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{server.server_port}',
                           'X-Setup-Token': server.setup_url.split('#session=', 1)[1]}
                conn.request('POST', '/api/setup', body=json.dumps({'connection': 'two'}), headers=headers)
                response = conn.getresponse()
                body = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertNotIn(fixtures.TEST_KEY, body)
                self.assertEqual(json.loads(body)['connection'], 'two')
                conn.close()
            finally:
                server.shutdown()
                thread.join(timeout=2)

    def test_cli_direct_status_and_missing_connection(self):
        output = io.StringIO()
        with patch('manage.Connections', return_value=self.store), patch('manage.importlib.util.find_spec', return_value=object()), patch('sys.stdout', output):
            self.assertEqual(main(['--connection', 'one', 'setup-opencode', '--reuse-saved-key', '--config', str(self.config)]), 0)
            self.assertEqual(main(['opencode-status', '--config', str(self.config)]), 0)
            self.assertEqual(main(['setup-opencode', '--reuse-saved-key']), 1)
        self.assertNotIn(fixtures.TEST_KEY, output.getvalue())

    def test_config_selection_detects_ambiguity(self):
        root = self.home / 'config' / 'opencode'
        root.mkdir(parents=True)
        with patch.dict(os.environ, {'XDG_CONFIG_HOME': str(root.parent), 'OPENCODE_CONFIG': ''}):
            self.assertEqual(setup.config_path(), root / 'opencode.json')
            (root / 'opencode.jsonc').write_text('{}')
            self.assertEqual(setup.config_path(), root / 'opencode.jsonc')
            (root / 'opencode.json').write_text('{}')
            with self.assertRaises(FelixError): setup.config_path()


class JSONCEditingTests(unittest.TestCase):
    def test_nested_strings_arrays_comments_and_member_removal(self):
        text = '{/* top */"a": ["//keep", {"escaped":"a\\\"b",},], "b":2, "c":3 /*end*/}'
        doc = Document(text.encode())
        for key in ['a', 'b', 'c']:
            changed = doc.edit((key,))
            expected = dict(doc.value)
            del expected[key]
            self.assertEqual(changed.value, expected)
        self.assertEqual(doc.edit(('a',), 'replaced').value['b'], 2)
        self.assertEqual(Document(b'{"x":1,//last\n}').edit(('y',), 2).value, {'x': 1, 'y': 2})


@unittest.skipUnless(os.environ.get('FELIX_SOURCE_ROOT') and os.environ.get('FELIX_OPENCODE_BIN'), 'Needs FELIX_SOURCE_ROOT and FELIX_OPENCODE_BIN (OpenCode 2.3.2)')
class OpenCodeUpstreamTests(fixtures.StateCase):
    native_mode = 'opencode'
    setUpClass = classmethod(fixtures.UpstreamContractTests.setUpClass.__func__)
    tearDownClass = classmethod(fixtures.UpstreamContractTests.tearDownClass.__func__)

    def test_generated_config_and_launcher_use_native_tools_without_http_fallback(self):
        path = self.home / 'opencode.jsonc'
        path.write_text('{// keep existing title preference\n"agents":{"title":{"disabled":true}}}')
        self.store.save('contract', self.fixture['base_url'], self.fixture['keys'][0])
        transport = os.environ.get('FELIX_TEST_TRANSPORT', 'websocket')
        result = setup.configure(self.store, 'contract', path, transport)
        env = {'XDG_CONFIG_HOME': str(self.home / 'config'), 'XDG_DATA_HOME': str(self.home / 'data'),
               'XDG_CACHE_HOME': str(self.home / 'cache'), 'XDG_STATE_HOME': str(self.home / 'state'),
               'OPENCODE_CONFIG_CONTENT': '', 'NODE_OPTIONS': ''}
        import subprocess
        original = subprocess.run
        outputs = []
        def run(command, **kwargs):
            kwargs.update(capture_output=True, text=True, timeout=40, cwd=self.home)
            child = original(command, **kwargs)
            outputs.append(child)
            return child
        with patch.dict(os.environ, env), patch('opencode_setup.subprocess.run', side_effect=run):
            status = setup.launch(self.store, 'contract', path,
                                  ['--standalone', 'run', '--format', 'json', '--auto', 'Execute the requested tool, then report its result.'],
                                  os.environ['FELIX_OPENCODE_BIN'])
        diagnostic = outputs[0].stderr
        for key in self.fixture['keys']:
            diagnostic = diagnostic.replace(key, '[REDACTED]')
        self.assertEqual(status['exit_code'], 0, diagnostic[-3000:])
        self.assertIn('FELIX_OPENCODE_TOOL_OK', outputs[0].stdout)
        self.assertIn('FELIX_OPENCODE_SETUP_OK', outputs[0].stdout)
        stats = json.loads(Path(self.fixture['stats_path']).read_text())
        if result['transport'] == 'websocket':
            self.assertGreater(stats['websocketUpgrades'], 0)
            self.assertEqual(stats['httpResponses'], 0, 'Unexpected HTTP fallback')
        else:
            self.assertEqual(stats['websocketUpgrades'], 0)
            self.assertGreater(stats['httpResponses'], 0)


if __name__ == '__main__':
    unittest.main()
