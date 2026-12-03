"""OpenCode Responses setup and a launcher using saved native credentials."""

import html
import json
import os
from pathlib import Path
import subprocess

from client import Client
from codex_setup import PREFIX, read_local, replace_files
from jsonc_config import Document, MISSING
from runtime import FelixError, local_lock, normalize_url, profile_name


def config_path(selected=None):
    if selected:
        path = Path(selected).expanduser().absolute()
    elif os.environ.get('OPENCODE_CONFIG'):
        path = Path(os.environ['OPENCODE_CONFIG']).expanduser().absolute()
    else:
        root = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config')).expanduser() / 'opencode'
        paths = [root / 'opencode.json', root / 'opencode.jsonc']
        existing = [path for path in paths if path.exists() or path.is_symlink()]
        if len(existing) > 1:
            raise FelixError('Both OpenCode config files exist. Select one explicitly with --config.')
        path = existing[0] if existing else paths[0]
    if path.suffix not in {'.json', '.jsonc'} or path.parent.is_symlink():
        raise FelixError('Select an OpenCode .json or .jsonc file in a regular directory.')
    return path


def environment_key(name):
    # Hex avoids collisions between names such as a-b and a_b.
    return 'FELIX_AGENT_' + profile_name(name).encode().hex().upper() + '_API_KEY'


def provider(name, connection, transport):
    return {'name': 'Felix — ' + name, 'env': [environment_key(name)],
            'package': '@opencode/ai/providers/openai/responses',
            'settings': {'baseURL': normalize_url(connection['base_url']), 'transport': transport},
            'models': {'felix': {'name': 'Felix', 'modelID': 'felix', 'capabilities': {'toolCall': True}}}}


def state_path(path):
    return path.with_name('.felix-agent-' + path.name + '.json')


def load_state(raw):
    if raw is None:
        return {'version': 1, 'providers': {}, 'before': {'present': False}, 'applied': None}
    try:
        state = json.loads(raw)
        if state['version'] != 1 or not isinstance(state['providers'], dict):
            raise ValueError()
        if not isinstance(state['before'], dict) or type(state['before']['present']) is not bool:
            raise ValueError()
        if state['before']['present'] and not isinstance(state['before']['value'], str):
            raise ValueError()
        if state['applied'] is not None and not isinstance(state['applied'], str):
            raise ValueError()
        for key, value in state['providers'].items():
            if key != PREFIX + profile_name(value['connection']) or not isinstance(value['entry'], dict):
                raise ValueError()
        return state
    except (ValueError, KeyError, TypeError):
        raise FelixError('Felix OpenCode setup state is invalid. Configuration was left unchanged.') from None


def read_documents(path):
    raw, state_raw = read_local(path), read_local(state_path(path))
    doc, state = Document(raw), load_state(state_raw)
    providers = doc.get(('providers',))
    if providers is not MISSING and not isinstance(providers, dict):
        raise FelixError('OpenCode providers must be an object. Configuration was left unchanged.')
    model = doc.get(('model',))
    if model is not MISSING and not isinstance(model, str):
        raise FelixError('OpenCode model must be a string. Configuration was left unchanged.')
    return raw, state_raw, doc, state


def commit(path, raw, state_raw, doc, state):
    replace_files({state_path(path): (json.dumps(state, indent=2) + '\n').encode(), path: doc.bytes()},
                  {state_path(path): state_raw, path: raw})


def configure(connections, name, selected=None, transport='websocket'):
    name = profile_name(name)
    if transport not in {'websocket', 'http'}:
        raise FelixError('Choose websocket or http transport.')
    path = config_path(selected)
    key = PREFIX + name
    with local_lock(connections.home, 'opencode:' + str(path)):
        raw, state_raw, doc, state = read_documents(path)
        current = doc.get(('providers', key)) if doc.get(('providers',)) is not MISSING else MISSING
        owned = state['providers'].get(key)
        if current is not MISSING and (not owned or current != owned['entry']):
            raise FelixError('OpenCode provider already exists or was customized. Preserve it and choose another connection name, or revert the customization explicitly.')
        connection = connections.load(name)
        Client(connection).request('agents.get', params={'agent_id': 'agent_felix'})
        model = doc.get(('model',))
        if model != state['applied']:
            state['before'] = {'present': model is not MISSING}
            if model is not MISSING:
                state['before']['value'] = model
        entry = provider(name, connection, transport)
        doc = doc.edit(('providers', key), entry).edit(('model',), key + '/felix')
        state['providers'][key] = {'connection': name, 'entry': entry}
        state['applied'] = key + '/felix'
        if connections.load(name) != connection:
            raise FelixError('The saved Felix connection changed during verification. Run setup again.')
        commit(path, raw, state_raw, doc, state)
    return {'connection': name, 'provider': key, 'model': key + '/felix', 'transport': transport,
            'config_path': str(path), 'active': True, 'credential_source': 'native',
            'credential_in_config': False, 'environment_key': environment_key(name),
            'note': 'Launch with --connection NAME run-opencode to load the saved key. Discovery was checked; model execution and actual transport were not tested by setup.'}


def status(name=None, selected=None):
    path = config_path(selected)
    _, _, doc, state = read_documents(path)
    model = doc.get(('model',))
    key = PREFIX + profile_name(name) if name else (model.split('/')[0] if isinstance(model, str) else '')
    owned = state['providers'].get(key)
    current = doc.get(('providers', key)) if doc.get(('providers',)) is not MISSING else MISSING
    return {'connection': owned['connection'] if owned else None, 'provider': key or None,
            'configured': bool(owned) and current is not MISSING,
            'matches_setup': bool(owned) and current == owned['entry'],
            'active': bool(owned) and model == key + '/felix', 'config_path': str(path)}


def revert(connections, name, selected=None):
    name = profile_name(name)
    path, key = config_path(selected), PREFIX + name
    with local_lock(connections.home, 'opencode:' + str(path)):
        raw, state_raw, doc, state = read_documents(path)
        owned = state['providers'].get(key)
        if not owned:
            return {'connection': name, 'reverted': False}
        current = doc.get(('providers', key)) if doc.get(('providers',)) is not MISSING else MISSING
        if current is not MISSING and current != owned['entry']:
            return {'connection': name, 'reverted': False, 'retained_custom_provider': True}
        doc = doc.edit(('providers', key))
        restored = False
        model = doc.get(('model',))
        if model == key + '/felix' and model == state['applied']:
            previous = state['before']
            doc = doc.edit(('model',), previous['value'] if previous['present'] else MISSING)
            state['before'], state['applied'], restored = {'present': False}, None, True
        del state['providers'][key]
        commit(path, raw, state_raw, doc, state)
    return {'connection': name, 'reverted': True, 'restored_model': restored, 'credential_removed': False}


def launch(connections, name, selected=None, arguments=(), executable='opencode'):
    name = profile_name(name)
    path = config_path(selected)
    check = status(name, path)
    if not check['configured'] or not check['matches_setup']:
        raise FelixError('Run setup-opencode for this connection before launching; its provider must still match setup.')
    connection = connections.load(name)
    _, _, doc, state = read_documents(path)
    entry = state['providers'][PREFIX + name]['entry']
    if entry['settings']['baseURL'] != normalize_url(connection['base_url']):
        raise FelixError('The saved endpoint changed. Run setup-opencode again before launching.')
    # Secrets are inherited only by the child. No shell, command-line secret or persisted copy.
    env = {**os.environ, environment_key(name): connection['api_key'], 'OPENCODE_CONFIG': str(path)}
    if env.get('OPENCODE_CONFIG_CONTENT'):
        raise FelixError('Unset OPENCODE_CONFIG_CONTENT before using the saved-connection launcher.')
    args = list(arguments)
    if args[:1] == ['--']:
        args = args[1:]
    try:
        child = subprocess.run([executable, *args], env=env)
    except OSError:
        raise FelixError('Could not start OpenCode. Install a compatible CLI or select its executable.') from None
    return {'connection': name, 'exit_code': child.returncode}


def setup_server(connections, selected=None, path=None, transport='websocket'):
    from local_setup import setup_server as form_server
    choices = [item for item in connections.list() if not item.get('invalid')]
    if not choices:
        raise FelixError('No saved Felix connections. Run --connection NAME connections setup first.')
    if selected is not None and selected not in {item['name'] for item in choices}:
        raise FelixError('The selected Felix connection is not configured.')
    options = '<option value="" disabled' + ('' if selected else ' selected') + '>Choose a connection</option>'
    for item in choices:
        options += '<option value="' + html.escape(item['name'], quote=True) + '"' + (' selected' if item['name'] == selected else '') + '>' + html.escape(item['name'] + ' — ' + item['base_url']) + '</option>'
    def process(payload):
        if not isinstance(payload, dict) or set(payload) != {'connection'}:
            raise FelixError('Choose a saved Felix connection.')
        return configure(connections, payload['connection'], path, transport)
    return form_server('OpenCode', connections=connections, process=process,
                       form_path=Path(__file__).parents[1] / 'assets/opencode-setup.html',
                       replacements={'__OPTIONS__': options, '__TRANSPORT__': transport})


def setup_web(connections, selected=None, path=None, transport='websocket'):
    from local_setup import run_form
    return run_form(setup_server(connections, selected, path, transport), label='Felix OpenCode setup')
