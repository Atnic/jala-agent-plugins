"""Platform contracts simulated on the host; these are not native OS smoke tests."""

import io
import json
import os
from pathlib import Path
import subprocess
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch
import uuid

import test_agents_api as fixtures
import codex_setup
import manage
import opencode_setup
import runtime


class PlatformCompatibilityTests(fixtures.StateCase):
    def backend(self, platform, store):
        modules = {name: ModuleType(name) for name in ['keyring', 'keyring.backends', 'keyring.backends.SecretService', 'keyring.backends.Windows']}
        modules['keyring'].__path__ = []
        modules['keyring.backends'].__path__ = []
        modules['keyring.backends.SecretService'].Keyring = lambda: store
        modules['keyring.backends.Windows'].WinVaultKeyring = lambda: store
        return patch.dict(sys.modules, modules), patch('runtime.sys.platform', platform)

    def test_linux_secret_service_contract_save_rotate_and_forget(self):
        store = fixtures.MemorySecrets()
        store.priority = 5
        modules, platform = self.backend('linux', store)
        connection = runtime.Connections(self.home)
        with modules, platform:
            connection.save('one', 'https://one.example', fixtures.TEST_KEY)
            connection.save('one', 'https://one.example', fixtures.TEST_KEY + '_rotated')
            self.assertEqual(connection.load('one')['api_key'], fixtures.TEST_KEY + '_rotated')
            connection.forget('one')
        self.assertEqual(store.values, {})

    def test_linux_missing_service_and_locked_store_fail_without_plaintext_fallback(self):
        unavailable = SimpleNamespace(priority=0)
        modules, platform = self.backend('linux', unavailable)
        with modules, platform:
            with self.assertRaises(runtime.FelixError): runtime.native_keyring()
        store = fixtures.MemorySecrets()
        store.priority = 5
        modules, platform = self.backend('linux', store)
        with modules, platform, patch.object(store, 'get_password', side_effect=RuntimeError('keyring locked')):
            with self.assertRaises(runtime.FelixError):
                runtime.Connections(self.home).save('one', 'https://one.example', fixtures.TEST_KEY)
        self.assertFalse((self.home / 'connections/one.json').exists())
        self.assertEqual(store.values, {})

    def test_windows_vault_contract_uses_local_machine_persistence(self):
        store = fixtures.MemorySecrets()
        store.priority = 5
        modules, platform = self.backend('win32', store)
        with modules, platform:
            connection = runtime.Connections(self.home)
            connection.save('one', 'https://one.example', fixtures.TEST_KEY)
            self.assertEqual(connection.load('one')['api_key'], fixtures.TEST_KEY)
            connection.forget('one')
        self.assertEqual(store.persist, 'local machine')
        self.assertEqual(store.values, {})

    def windows_lock_os(self):
        return SimpleNamespace(name='nt', open=os.open, O_CREAT=os.O_CREAT, O_RDWR=os.O_RDWR, fdopen=os.fdopen)

    def test_windows_lock_initializes_and_releases_the_same_byte(self):
        api = ModuleType('msvcrt')
        api.LK_NBLCK, api.LK_UNLCK = 2, 0
        calls = []
        def locking(fd, mode, count):
            calls.append((mode, count, os.lseek(fd, 0, os.SEEK_CUR), os.fstat(fd).st_size))
        api.locking = locking
        with patch('runtime.os', self.windows_lock_os()), patch.dict(sys.modules, {'msvcrt': api}):
            with runtime.local_lock(self.home, 'windows-contract'):
                self.assertEqual(len(calls), 1)
        self.assertEqual(calls, [(2, 1, 0, 1), (0, 1, 0, 1)])

    def test_windows_busy_lock_never_enters_protected_operation(self):
        api = ModuleType('msvcrt')
        api.LK_NBLCK, api.LK_UNLCK = 2, 0
        calls = []
        def locking(fd, mode, count):
            calls.append(mode)
            raise OSError('busy')
        api.locking = locking
        with patch('runtime.os', self.windows_lock_os()), patch.dict(sys.modules, {'msvcrt': api}):
            with self.assertRaises(runtime.FelixError):
                with runtime.local_lock(self.home, 'windows-busy'):
                    self.fail('must not enter after failed lock')
        self.assertEqual(calls, [2])

    @unittest.skipIf(os.name == 'nt', 'POSIX-host check')
    def test_posix_host_lock_contention_and_release(self):
        with runtime.local_lock(self.home, 'posix-contract'):
            with self.assertRaises(runtime.FelixError):
                with runtime.local_lock(self.home, 'posix-contract'):
                    self.fail('must not enter while the lock is held')
        with runtime.local_lock(self.home, 'posix-contract'):
            pass

    def test_windows_credential_blob_boundary_preserves_existing_key(self):
        revision = str(uuid.UUID(int=0))
        overhead = len(json.dumps({'base_url': 'https://one.example/v1', 'api_key': '', 'revision': revision}).encode('utf-16-le'))
        count = (2560 - overhead) // 2
        key = 'x' * count
        with patch('runtime.sys.platform', 'win32'), patch('runtime.uuid.uuid4', return_value=uuid.UUID(int=0)):
            self.store.save('one', 'https://one.example', key)
            with patch.object(self.store, 'secret', side_effect=AssertionError('should not access credentials')):
                with self.assertRaisesRegex(runtime.FelixError, 'size limit'):
                    self.store.save('one', 'https://one.example', key + 'x')
        self.assertTrue(self.store.load('one')['api_key'] == key)

    def test_unicode_json_output_works_in_legacy_windows_encoding(self):
        buffer = io.BytesIO()
        stream = io.TextIOWrapper(buffer, encoding='cp1252')
        value = {'model_name': '助手 🦐'}
        with patch('manage.run', return_value=value), patch('manage.importlib.util.find_spec', return_value=object()), patch('sys.stdout', stream):
            result = manage.main(['operations'])
            stream.flush()
        self.assertEqual(result, 0)
        self.assertEqual(json.loads(buffer.getvalue().decode('cp1252')), value)

    def test_windows_preflight_reads_utf8_even_with_cp1252_locale(self):
        path = self.home / '配置' / 'client.jsonc'
        sources = [{'type': 'document', 'path': str(path), 'info': {'providers': {'felix-agent-one': {}}}}]
        script = 'import sys; sys.stdout.buffer.write(' + repr(json.dumps(sources, ensure_ascii=False).encode('utf-8')) + ')'
        original = subprocess.run
        def run(_command, **kwargs):
            return original([sys.executable, '-c', script], **kwargs)
        with patch('locale.getpreferredencoding', return_value='cp1252'), patch('locale.getencoding', return_value='cp1252', create=True), patch('opencode_setup.subprocess.run', side_effect=run):
            opencode_setup.check_config_sources('opencode.exe', dict(os.environ), path, 'felix-agent-one')

    def test_windows_npm_batch_shim_resolves_to_native_binary_without_shell(self):
        root = self.home / 'npm with spaces'
        native = root / 'node_modules/@opencode/cli/bin/opencode.exe'
        native.parent.mkdir(parents=True)
        native.write_bytes(b'fake executable: never run')
        with patch('opencode_setup.sys.platform', 'win32'), patch('opencode_setup.shutil.which', return_value=str(root / 'opencode.cmd')):
            self.assertEqual(opencode_setup.native_executable('opencode'), str(native))
        with patch('opencode_setup.sys.platform', 'win32'), patch('opencode_setup.shutil.which', return_value=str(root / 'other/opencode.cmd')):
            with self.assertRaisesRegex(runtime.FelixError, 'native opencode.exe'):
                opencode_setup.native_executable('opencode')

    def test_windows_explicit_native_path_and_missing_cli(self):
        native = str(self.home / 'folder with spaces/opencode.exe')
        with patch('opencode_setup.sys.platform', 'win32'), patch('opencode_setup.shutil.which', return_value=native):
            self.assertEqual(opencode_setup.native_executable(native), native)
        with patch('opencode_setup.sys.platform', 'win32'), patch('opencode_setup.shutil.which', return_value=None):
            with self.assertRaisesRegex(runtime.FelixError, 'not found'):
                opencode_setup.native_executable('opencode')

    def windows_file_os(self):
        return SimpleNamespace(name='nt', fdopen=os.fdopen, replace=os.replace, close=os.close, unlink=os.unlink, fsync=os.fsync, path=os.path)

    def test_windows_private_write_applies_user_sid_acl_before_replacement(self):
        destination = self.home / 'private.toml'
        calls = [subprocess.CompletedProcess([], 0, b'"example\\user","S-1-5-21-1234"'), subprocess.CompletedProcess([], 0, b'')]
        with patch('codex_setup.os', self.windows_file_os()), patch('codex_setup.subprocess.run', side_effect=calls) as run:
            codex_setup.private_write(destination, b'fake private config')
        acl = run.call_args_list[1].args[0]
        self.assertEqual(acl[0], 'icacls')
        self.assertEqual(acl[2:], ['/inheritance:r', '/grant:r', '*S-1-5-21-1234:F'])
        self.assertEqual(destination.read_bytes(), b'fake private config')

    def test_windows_acl_failure_preserves_destination_and_removes_temporary_file(self):
        destination = self.home / 'private.toml'
        destination.write_bytes(b'previous config')
        calls = [subprocess.CompletedProcess([], 0, b'"example\\user","S-1-5-21-1234"'), subprocess.CalledProcessError(1, 'icacls')]
        with patch('codex_setup.os', self.windows_file_os()), patch('codex_setup.subprocess.run', side_effect=calls):
            with self.assertRaises(subprocess.CalledProcessError):
                codex_setup.private_write(destination, b'new config')
        self.assertEqual(destination.read_bytes(), b'previous config')
        self.assertEqual(list(self.home.glob('.felix-codex-*')), [])


if __name__ == '__main__':
    unittest.main()
