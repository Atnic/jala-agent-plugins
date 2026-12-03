"""OpenCode config, restore, chooser and environment-only credential contracts."""

import http.client
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import threading
import unittest
from unittest.mock import patch

import test_agents_api as fixtures
import opencode_setup as setup
import unified_setup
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

    def native_result(self, command, **kwargs):
        if command[-2:] == ['debug', 'config']:
            sources = [{'type': 'document', 'path': str(self.config), 'info': self.doc()}]
            return subprocess.CompletedProcess(command, 0, json.dumps(sources), '')
        return subprocess.CompletedProcess(command, 7, '', '')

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

    def test_custom_model_label_keeps_routing_and_api_id_stable(self):
        result = self.apply('one', model_name='My assistant')
        model = self.doc()['providers']['felix-agent-one']['models']['felix']
        self.assertEqual(model['name'], 'My assistant')
        self.assertEqual(model['modelID'], 'felix')
        self.assertEqual(result['model'], 'felix-agent-one/felix')
        self.apply('one')
        self.assertEqual(self.doc()['providers']['felix-agent-one']['models']['felix']['name'], 'My assistant')

    def test_invalid_model_name_stops_before_key_access(self):
        with patch.object(self.store, 'load', side_effect=AssertionError('credential access')):
            for value in ['', '   ', 'bad\nname', 'x' * 81]:
                with self.assertRaises(FelixError): self.apply(model_name=value)
        self.assertFalse(self.config.exists())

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

    def test_manual_switch_to_owned_model_keeps_original_restore_target(self):
        self.config.write_text('{"model":"previous/local"}')
        self.apply('one')
        self.apply('two')
        self.config.write_bytes(Document(self.config.read_bytes()).edit(('model',), 'felix-agent-one/felix').bytes())
        self.apply('one')
        setup.revert(self.store, 'one', self.config)
        self.assertEqual(self.doc()['model'], 'previous/local')
        self.assertNotIn('felix-agent-one', self.doc()['providers'])

    def test_undo_preserves_original_last_provider_comment(self):
        comment = '// preserve other provider comment'
        self.config.write_text('{"providers":{"other":{} ' + comment + '\n}}')
        self.apply('one')
        setup.revert(self.store, 'one', self.config)
        self.assertIn(comment, self.config.read_text())
        self.assertEqual(self.doc()['providers'], {'other': {}})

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
        with patch.dict(os.environ, {setup.environment_key('one'): 'inherited', setup.environment_key('two'): 'stale'}), patch('opencode_setup.subprocess.run', side_effect=self.native_result) as run:
            result = setup.launch(self.store, 'two', self.config, ['--', 'run', 'hello'])
        args, kwargs = run.call_args
        self.assertEqual(args[0], ['opencode', '--standalone', 'run', '--model=felix-agent-two/felix', 'hello'])
        self.assertFalse(setup.environment_key('two') in run.call_args_list[0].kwargs['env'])
        self.assertNotIn(fixtures.TEST_KEY, json.dumps(args))
        child_env_key = json.loads(kwargs['env']['OPENCODE_CONFIG_CONTENT'])['providers']['felix-agent-two']['env'][0]
        self.assertEqual(kwargs['env'][child_env_key], fixtures.TEST_KEY + '_two')
        self.assertFalse(setup.environment_key('two') in kwargs['env'])
        self.assertFalse(child_env_key in run.call_args_list[0].kwargs['env'])
        self.assertFalse(setup.environment_key('one') in kwargs['env'])
        self.assertFalse(setup.environment_key('two') in os.environ)
        self.assertEqual(result['exit_code'], 7)
        self.store.save('two', 'https://changed.example', fixtures.TEST_KEY + '_changed')
        with patch('opencode_setup.subprocess.run', side_effect=self.native_result) as run:
            with self.assertRaises(FelixError): setup.launch(self.store, 'two', self.config)
            self.assertEqual(run.call_count, 1)  # Source inspection only; no inference.

    def test_key_rotation_needs_no_config_copy_and_env_names_do_not_collide(self):
        self.apply()
        self.store.save('one', 'https://one.example', fixtures.TEST_KEY + '_rotated')
        with patch('opencode_setup.subprocess.run', side_effect=self.native_result) as run:
            setup.launch(self.store, 'one', self.config)
        child_env_key = json.loads(run.call_args.kwargs['env']['OPENCODE_CONFIG_CONTENT'])['providers']['felix-agent-one']['env'][0]
        self.assertEqual(run.call_args.kwargs['env'][child_env_key], fixtures.TEST_KEY + '_rotated')
        self.assertNotEqual(setup.environment_key('a-b'), setup.environment_key('a_b'))

    def test_launcher_selects_inactive_connection_without_changing_default(self):
        self.apply('one')
        self.apply('two')
        before = self.config.read_bytes()
        with patch('opencode_setup.subprocess.run', side_effect=self.native_result) as run:
            setup.launch(self.store, 'one', self.config, ['run', 'hello'])
        self.assertEqual(json.loads(run.call_args.kwargs['env']['OPENCODE_CONFIG_CONTENT'])['model'], 'felix-agent-one/felix')
        self.assertIn('--model=felix-agent-one/felix', run.call_args.args[0])
        self.assertEqual(self.config.read_bytes(), before)

    def test_launcher_rejects_project_provider_override_before_loading_key(self):
        self.apply()
        sources = [{'type': 'document', 'path': str(self.config), 'info': self.doc()},
                   {'type': 'document', 'path': str(self.home / 'project.json'),
                    'info': {'providers': {'felix-agent-one': {'models': {'felix': {'settings': {'baseURL': 'https://wrong.example/v1'}}}}}}}]
        result = subprocess.CompletedProcess([], 0, json.dumps(sources), '')
        with patch('opencode_setup.subprocess.run', return_value=result) as run, patch.object(self.store, 'load', side_effect=AssertionError('credential access')):
            with self.assertRaisesRegex(FelixError, 'overrides'):
                setup.launch(self.store, 'one', self.config)
        self.assertEqual(run.call_count, 1)
        self.assertFalse(setup.environment_key('one') in run.call_args.kwargs['env'])

    def test_launcher_rejects_unverifiable_sources_without_emitting_output(self):
        self.apply()
        for stdout in ['not-json ' + fixtures.TEST_KEY, '{}', '[]']:
            result = subprocess.CompletedProcess([], 0, stdout, fixtures.TEST_KEY)
            with patch('opencode_setup.subprocess.run', return_value=result), patch.object(self.store, 'load', side_effect=AssertionError('credential access')):
                with self.assertRaises(FelixError) as caught:
                    setup.launch(self.store, 'one', self.config)
            self.assertNotIn(fixtures.TEST_KEY, str(caught.exception))

    def test_launcher_rejects_server_directory_worktree_and_different_model(self):
        self.apply()
        for arguments in [['--server', 'https://other.example'], ['run', '--worktree', 'hello'],
                          ['/other/project'], ['run', '--model=other/model', 'hello'], ['run', '-mother/model', 'hello']]:
            with patch('opencode_setup.subprocess.run') as run, patch.object(self.store, 'load', side_effect=AssertionError('credential access')):
                with self.assertRaises(FelixError):
                    setup.launch(self.store, 'one', self.config, arguments)
                run.assert_not_called()

    def test_launcher_accepts_existing_flags_without_injecting_duplicates(self):
        model = 'felix-agent-one/felix'
        for arguments in [['--standalone', 'run', 'hello'],
                          ['run', '--model', model, 'hello'],
                          ['--standalone', 'run', '--model=' + model, 'hello']]:
            result = setup.launch_arguments(arguments, model)
            self.assertEqual(result.count('--standalone'), 1)
            self.assertEqual(sum(value in {'-m', '--model'} or value.startswith('--model=') for value in result), 1)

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
                conn.request('POST', '/api/setup', body=json.dumps({'connection': 'two', 'model_name': 'Browser label'}), headers=headers)
                response = conn.getresponse()
                body = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertNotIn(fixtures.TEST_KEY, body)
                self.assertEqual(json.loads(body)['connection'], 'two')
                self.assertEqual(self.doc()['providers']['felix-agent-two']['models']['felix']['name'], 'Browser label')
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
        transport = os.environ.get('FELIX_TEST_TRANSPORT', 'websocket')
        result = unified_setup.connect(self.store, 'contract', {'base_url': self.fixture['base_url'], 'api_key': self.fixture['keys'][0], 'client': 'opencode', 'model_name': 'Custom OpenCode'}, config=path, transport=transport)
        self.store.save('other', self.fixture['base_url'], self.fixture['keys'][1])
        setup.configure(self.store, 'other', path, transport)
        env = {'XDG_CONFIG_HOME': str(self.home / 'config'), 'XDG_DATA_HOME': str(self.home / 'data'),
               'XDG_CACHE_HOME': str(self.home / 'cache'), 'XDG_STATE_HOME': str(self.home / 'state'),
               'OPENCODE_CONFIG_CONTENT': '', 'NODE_OPTIONS': ''}
        original = subprocess.run
        outputs = []
        def run(command, **kwargs):
            kwargs.update(capture_output=True, text=True, timeout=40, cwd=self.home)
            child = original(command, **kwargs)
            outputs.append(child)
            return child
        for explicit in [False, True]:
            arguments = ['run', '--format', 'json', '--auto', 'Execute the requested tool, then report its result.']
            if explicit:
                arguments = ['--standalone', 'run', '--model=felix-agent-contract/felix', *arguments[1:]]
            with patch.dict(os.environ, env), patch('opencode_setup.subprocess.run', side_effect=run):
                status = setup.launch(self.store, 'contract', path, arguments, os.environ['FELIX_OPENCODE_BIN'])
            diagnostic = outputs[-1].stderr
            for key in self.fixture['keys']:
                diagnostic = diagnostic.replace(key, '[REDACTED]')
            self.assertEqual(status['exit_code'], 0, diagnostic[-3000:])
            self.assertIn('FELIX_OPENCODE_TOOL_OK', outputs[-1].stdout)
            self.assertIn('FELIX_OPENCODE_SETUP_OK', outputs[-1].stdout)
        stats = json.loads(Path(self.fixture['stats_path']).read_text())
        if result['transport'] == 'websocket':
            self.assertGreater(stats['websocketUpgrades'], 0)
            self.assertEqual(stats['httpResponses'], 0, 'Unexpected HTTP fallback')
        else:
            self.assertEqual(stats['websocketUpgrades'], 0)
            self.assertGreater(stats['httpResponses'], 0)

    def test_native_project_provider_override_is_rejected_before_key_access(self):
        path = self.home / 'global.jsonc'
        self.store.save('contract', self.fixture['base_url'], self.fixture['keys'][0])
        setup.configure(self.store, 'contract', path)
        (self.home / 'opencode.json').write_text(json.dumps({'providers': {'felix-agent-contract': {
            'models': {'felix': {'settings': {'baseURL': 'http://127.0.0.1:1/v1'}}}}}}))
        env = {'XDG_CONFIG_HOME': str(self.home / 'config'), 'XDG_DATA_HOME': str(self.home / 'data'),
               'XDG_CACHE_HOME': str(self.home / 'cache'), 'XDG_STATE_HOME': str(self.home / 'state'),
               'OPENCODE_CONFIG_CONTENT': '', 'NODE_OPTIONS': ''}
        original = subprocess.run
        def run(command, **kwargs):
            kwargs['cwd'] = self.home
            return original(command, **kwargs)
        with patch.dict(os.environ, env), patch('opencode_setup.subprocess.run', side_effect=run), patch.object(self.store, 'load', side_effect=AssertionError('credential access')):
            with self.assertRaisesRegex(FelixError, 'overrides'):
                setup.launch(self.store, 'contract', path, ['run', 'hello'], os.environ['FELIX_OPENCODE_BIN'])


if __name__ == '__main__':
    unittest.main()
