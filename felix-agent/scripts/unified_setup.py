"""One local form to save a Felix connection and configure its selected client."""

import html
from pathlib import Path

from client import Client
from codex_setup import model_label
from runtime import FelixError, normalize_url, profile_name


class SavedConnection:
    """Keep client setup bound to the credential revision just submitted."""
    def __init__(self, source, name, revision):
        self.home = source.home
        self.source, self.name, self.revision = source, name, revision

    def load(self, name):
        if name != self.name:
            raise FelixError('The selected connection changed during setup.')
        value = self.source.load(name)
        if value['revision'] != self.revision:
            raise FelixError('The saved connection changed during setup. Try again.')
        return value


def connect(connections, name, payload, *, auth_mode='chatgpt', transport='websocket', config=None):
    name = profile_name(name)
    if (not isinstance(payload, dict) or set(payload) != {'base_url', 'api_key', 'model_name', 'client'}
            or not isinstance(payload['client'], str) or payload['client'] not in {'codex', 'opencode'}):
        raise FelixError('Enter the URL and API key, then choose Codex or OpenCode.')
    label = model_label(payload['model_name'])
    key = payload['api_key']
    if not isinstance(key, str) or not 8 <= len(key) <= 4096 or not all(33 <= ord(c) <= 126 for c in key):
        raise FelixError('Enter a valid API Contact key.')
    connection = {'base_url': normalize_url(payload['base_url']), 'api_key': key}
    Client(connection).request('agents.get', params={'agent_id': 'agent_felix'})
    saved = connections.save(name, connection['base_url'], key)
    selected = SavedConnection(connections, name, saved['revision'])
    try:
        if payload['client'] == 'codex':
            from codex_setup import configure
            result = configure(selected, name, auth_mode, transport, label)
        else:
            from opencode_setup import configure
            result = configure(selected, name, config, transport, label)
    except FelixError as error:
        raise FelixError('Connection saved, but client setup did not finish. ' + str(error),
                         connection_saved=True, **error.details) from None
    except (OSError, ValueError, KeyError, TypeError):
        raise FelixError('Connection saved, but client setup did not finish. Check the local configuration and retry.', connection_saved=True) from None
    return {**result, 'client': payload['client'], 'connection_saved': True}


def setup_server(connections, name, *, client=None, model_name=None, auth_mode='chatgpt', transport='websocket', config=None):
    from local_setup import setup_server as form_server
    name = profile_name(name)
    if client not in {None, 'codex', 'opencode'}:
        raise FelixError('Choose Codex or OpenCode.')
    label = model_label(model_name)
    existing = next((item for item in connections.list() if item['name'] == name and not item.get('invalid')), None)
    options = '<option value="" disabled' + ('' if client else ' selected') + '>Choose a client</option>'
    for value, title in [('codex', 'Codex'), ('opencode', 'OpenCode')]:
        options += '<option value="' + value + '"' + (' selected' if client == value else '') + '>' + title + '</option>'
    def process(payload):
        return connect(connections, name, payload, auth_mode=auth_mode, transport=transport, config=config)
    return form_server(name, connections=connections, process=process,
                       form_path=Path(__file__).parents[1] / 'assets/client-setup.html',
                       replacements={'__BASE_URL__': html.escape(existing['base_url'] if existing else '', quote=True),
                                     '__MODEL_NAME__': html.escape(label or '', quote=True), '__CLIENT_OPTIONS__': options})


def setup_web(connections, name, **options):
    from local_setup import run_form
    return run_form(setup_server(connections, name, **options), label='Felix client setup')
