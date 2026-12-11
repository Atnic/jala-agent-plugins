"""OpenCode Responses setup and a launcher using saved native credentials."""

import html
import json
import os
from pathlib import Path
import secrets
import shutil
import sys
import subprocess

from client import Client
from codex_setup import PREFIX, model_label, read_local, replace_files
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


def provider(name, connection, transport, model_name=None):
    return {'name': 'Felix', 'env': [environment_key(name)],
            'package': '@opencode/ai/providers/openai/responses',
            'settings': {'baseURL': normalize_url(connection['base_url']), 'transport': transport},
            'models': {'felix': {'name': model_name or 'Felix', 'modelID': 'felix', 'capabilities': {'toolCall': True}}}}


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


def configure(connections, name, selected=None, transport='websocket', model_name=None):
    name = profile_name(name)
    model_name = model_label(model_name)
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
        owned_models = {provider + '/felix' for provider in state['providers']}
        if model != state['applied'] and model not in owned_models:
            state['before'] = {'present': model is not MISSING}
            if model is not MISSING:
                state['before']['value'] = model
        if model_name is None and owned:
            model_name = model_label(owned['entry']['models']['felix']['name'])
        entry = provider(name, connection, transport, model_name)
        doc = doc.edit(('providers', key), entry).edit(('model',), key + '/felix')
        state['providers'][key] = {'connection': name, 'entry': entry}
        state['applied'] = key + '/felix'
        if connections.load(name) != connection:
            raise FelixError('The saved Felix connection changed during verification. Run setup again.')
        commit(path, raw, state_raw, doc, state)
    return {'connection': name, 'provider': key, 'model': key + '/felix', 'transport': transport, 'model_name': model_name or 'Felix',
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


def native_executable(executable):
    if sys.platform != 'win32':
        return executable
    resolved = shutil.which(executable)
    if not resolved:
        raise FelixError('OpenCode was not found. Use --executable with the native opencode.exe path.')
    path = Path(resolved)
    if path.suffix.lower() == '.exe':
        return str(path)
    if path.suffix.lower() in {'.cmd', '.bat'}:
        # npm exposes batch shims on Windows. Resolve the installed native CLI
        # instead of interpreting prompts/arguments through a command shell.
        for candidate in [path.with_suffix('.exe'), path.parent / 'node_modules/@opencode/cli/bin/opencode.exe']:
            if candidate.is_file():
                return str(candidate)
    raise FelixError('Select the native opencode.exe using --executable; Windows batch wrappers are unsupported.')


def launch_arguments(arguments, model):
    """Keep preflight and inference in the same directory and private server."""
    args = list(arguments)
    if args[:1] == ['--']:
        args = args[1:]
    flags = args[:args.index('--')] if '--' in args else args
    for item in flags:
        if (item == '--server' or item.startswith('--server=') or item.startswith('--worktree')
                or item.startswith('-w') or item.startswith('--standalone=')):
            raise FelixError('The saved-key launcher uses a private server in the current directory. Run from the desired directory; server/worktree overrides are unsupported.')
    private_server = [] if '--standalone' in flags else ['--standalone']
    index = 0
    while index < len(args):
        item = args[index]
        if item == 'run':
            has_model = False
            for offset, value in enumerate(flags[index + 1:], start=index + 1):
                if value in {'-m', '--model'}:
                    has_model = True
                    if offset + 1 >= len(args) or args[offset + 1] != model:
                        raise FelixError('The launch model must match the explicit Felix connection.')
                elif value.startswith('--model=') or (value.startswith('-m') and value != '-m'):
                    has_model = True
                    selected = value.split('=', 1)[1] if value.startswith('--model=') else value[2:].lstrip('=')
                    if selected != model:
                        raise FelixError('The launch model must match the explicit Felix connection.')
            model_flags = [] if has_model else ['--model=' + model]
            return [*private_server, *args[:index + 1], *model_flags, *args[index + 1:]]
        if item in {'--auto', '--continue', '-c', '--standalone', '--print-logs', '--help', '-h', '--version', '-v'}:
            index += 1
        elif item in {'--session', '-s', '--prompt', '--log-level'} and index + 1 < len(args):
            index += 2
        elif item.startswith(('--session=', '--prompt=', '--log-level=')):
            index += 1
        else:
            raise FelixError('Launch interactive OpenCode or its run command from the desired project directory; other commands and directory overrides are unsupported.')
    return [*private_server, *args]


def check_config_sources(executable, env, path, provider_id):
    # Native canonical source inspection handles all supported project/global layers.
    # It runs before loading the saved key. Its output can contain unrelated user
    # secrets, so retain it locally and never include it in errors or diagnostics.
    try:
        result = subprocess.run([executable, '--standalone', 'debug', 'config'], env=dict(env),
                                capture_output=True, text=True, encoding="utf-8", timeout=30)
        if result.returncode:
            raise ValueError()
        sources = json.loads(result.stdout)
        if not isinstance(sources, list):
            raise ValueError()
        selected_found = False
        for source in sources:
            if not isinstance(source, dict):
                raise ValueError()
            if source.get('type') == 'directory':
                continue
            if source.get('type') != 'document' or not isinstance(source.get('info'), dict):
                raise ValueError()
            providers = source['info'].get('providers', {})
            if not isinstance(providers, dict):
                raise ValueError()
            if provider_id not in providers:
                continue
            source_path = source.get('path')
            if not isinstance(source_path, str) or Path(source_path).resolve() != path.resolve():
                raise FelixError('Another OpenCode config source overrides the selected Felix provider. Remove that provider override before using its saved credential.')
            selected_found = True
        if not selected_found:
            raise ValueError()
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError):
        raise FelixError('Could not verify OpenCode configuration sources. Use a compatible CLI; no saved credential was supplied.') from None


def launch(connections, name, selected=None, arguments=(), executable='opencode'):
    name = profile_name(name)
    path, provider_id = config_path(selected), PREFIX + name
    model = provider_id + '/felix'
    args = launch_arguments(arguments, model)
    executable = native_executable(executable)
    with local_lock(connections.home, 'opencode:' + str(path)):
        raw, state_raw, doc, state = read_documents(path)
        owned = state['providers'].get(provider_id)
        current = doc.get(('providers', provider_id)) if doc.get(('providers',)) is not MISSING else MISSING
        if not owned or current != owned['entry']:
            raise FelixError('Run setup-opencode for this connection before launching; its provider must still match setup.')
        env = {key: value for key, value in os.environ.items()
               if not (key.startswith('FELIX_AGENT_') and key.endswith('_API_KEY'))}
        if env.get('OPENCODE_CONFIG_CONTENT'):
            raise FelixError('Unset OPENCODE_CONFIG_CONTENT before using the saved-connection launcher.')
        env['OPENCODE_CONFIG'] = str(path)
        # Select this connection without rewriting the user's default model.
        env['OPENCODE_CONFIG_CONTENT'] = json.dumps({'model': model})
        check_config_sources(executable, env, path, provider_id)
        if read_local(path) != raw or read_local(state_path(path)) != state_raw:
            raise FelixError('OpenCode configuration changed during verification. Retry after the editor finishes.')
        connection = connections.load(name)
        if owned['entry']['settings']['baseURL'] != normalize_url(connection['base_url']):
            raise FelixError('The saved endpoint changed. Run setup-opencode again before launching.')
        # An unpredictable per-launch name prevents a different project provider
        # or background agent from reusing the persisted provider's known env name.
        credential_env = 'FELIX_AGENT_LAUNCH_' + secrets.token_hex(16).upper() + '_API_KEY'
        env['OPENCODE_CONFIG_CONTENT'] = json.dumps({'model': model, 'providers': {provider_id: {'env': [credential_env]}}})
        env[credential_env] = connection['api_key']
        try:
            child = subprocess.run([executable, *args], env=env)
        except OSError:
            raise FelixError('Could not start OpenCode. Install a compatible CLI or select its executable.') from None
    return {'connection': name, 'exit_code': child.returncode}


def install_environment(connections, name):
    """Install the saved key into the user session environment.

    Provider setup alone is not enough for sessions started directly
    (desktop app, plain `opencode`): the provider resolves its credential
    from ``environment_key(name)``, which only the launcher injects (under
    a fresh per-launch name). This sets that stable variable in the
    GUI/user session — macOS launchd, Linux systemd user environment, or
    Windows user variables — reading the key from the OS store without
    printing it or writing it to config. Already-running processes do not
    inherit it; restart OpenCode (and shells) afterwards.
    """
    name = profile_name(name)
    key = connections.load(name)["api_key"]
    env_name = environment_key(name)
    verified = False
    try:
        if sys.platform == "darwin":
            if not shutil.which("launchctl"):
                raise FelixError("launchctl not found; set " + env_name + " in your environment from the saved connection key yourself.")
            subprocess.run(["launchctl", "setenv", env_name, key], check=True, capture_output=True)
            shown = subprocess.run(["launchctl", "getenv", env_name], check=True, capture_output=True, text=True).stdout.strip()
            verified = secrets.compare_digest(shown, key)
        elif sys.platform.startswith("linux"):
            if not shutil.which("systemctl"):
                raise FelixError("systemctl not found; set " + env_name + " in your environment from the saved connection key yourself.")
            subprocess.run(["systemctl", "--user", "set-environment", f"{env_name}={key}"], check=True, capture_output=True)
            shown = subprocess.run(["systemctl", "--user", "show-environment"], check=True, capture_output=True, text=True).stdout
            verified = any(line == f"{env_name}={key}" for line in shown.splitlines())
        elif sys.platform == "win32":
            if not shutil.which("setx"):
                raise FelixError("setx not found; set " + env_name + " in your environment from the saved connection key yourself.")
            subprocess.run(["setx", env_name, key], check=True, capture_output=True)
        else:
            raise FelixError("Installing the session environment is supported on macOS, Linux, and Windows; set " + env_name + " from the saved connection key yourself.")
    except subprocess.CalledProcessError:
        raise FelixError("Could not install the session environment variable; no key was printed. Check local permissions and retry.") from None
    if sys.platform != "win32" and not verified:
        raise FelixError("Installed the session environment variable but could not verify it; restart OpenCode and check before relying on direct sessions.")
    return {"connection": name, "environment_key": env_name, "installed": True, "verified": verified,
            "note": "Restart OpenCode (and terminal shells) so new processes inherit the variable; already-running processes do not. The background service resolves provider credentials from its own process environment, so restart it from a shell that has the variable (opencode service restart) or launch the desktop app anew; a CLI started against the old service still gets 401. Use run-opencode or --standalone to select a connection per session without relying on this installed environment."}


def setup_server(connections, selected=None, path=None, transport='websocket', model_name=None):
    from local_setup import setup_server as form_server
    choices = [item for item in connections.list() if not item.get('invalid')]
    if not choices:
        raise FelixError('No saved Felix connections. Run --connection NAME connections setup first.')
    if selected is not None and selected not in {item['name'] for item in choices}:
        raise FelixError('The selected Felix connection is not configured.')
    options = '<option value="" disabled' + ('' if selected else ' selected') + '>Choose a connection</option>'
    for item in choices:
        options += '<option value="' + html.escape(item['name'], quote=True) + '"' + (' selected' if item['name'] == selected else '') + '>' + html.escape(item['name'] + ' - ' + item['base_url']) + '</option>'
    def process(payload):
        if not isinstance(payload, dict) or set(payload) not in ({'connection'}, {'connection', 'model_name'}):
            raise FelixError('Choose a saved Felix connection.')
        return configure(connections, payload['connection'], path, transport, payload.get('model_name', model_name))
    return form_server('OpenCode', connections=connections, process=process,
                       form_path=Path(__file__).parents[1] / 'assets/opencode-setup.html',
                       replacements={'__OPTIONS__': options, '__MODEL_NAME__': html.escape(model_label(model_name) or '', quote=True), '__TRANSPORT__': transport})


def setup_web(connections, selected=None, path=None, transport='websocket', model_name=None):
    from local_setup import run_form
    return run_form(setup_server(connections, selected, path, transport, model_name), label='Felix OpenCode setup')
