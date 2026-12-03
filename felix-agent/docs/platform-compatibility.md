# Platform compatibility checks — 2026-12-03

Checks ran locally on macOS arm64. No Linux/Windows VM, container, hosted runner or remote machine was used. Tests with simulated platform APIs are **not native Linux or Windows verification**.

| Platform | Evidence | Still requires a native machine |
| --- | --- | --- |
| macOS | Existing native credential-store discovery and live client checks; current Python suite and controlled Felix/Codex/OpenCode runs | Other macOS/client releases |
| Linux | Simulated Secret Service selection and save/rotate/delete contract; missing/locked backend fails without a plaintext fallback. POSIX file-lock contention/release ran on the macOS host. | Real D-Bus/Secret Service access, Linux locks, runtime bootstrap, browser launch and native clients |
| Windows | Simulated WinVault selection/local-machine persistence, generic-credential size boundary, user-SID ACL invocation and failure preservation, byte-lock admission/release. Legacy-codepage tests use real Python subprocesses on macOS. Native-executable resolution is tested with fixture paths. | Actual Credential Manager, NTFS ACL enforcement, Windows locking, bootstrap, browser launch and native client execution |

## Compatibility changes

- CLI JSON uses ASCII escapes, preserving Unicode labels when redirected through a legacy Windows encoding such as `cp1252`.
- Native OpenCode configuration-source output is decoded explicitly as UTF-8, preserving non-ASCII paths even when the host locale would otherwise select `cp1252`.
- On Windows, the launcher resolves an npm `.cmd`/`.bat` shim to its installed native `opencode.exe` when available. It never sends prompts through a batch-command shell; otherwise it requests an explicit native executable path.
- Windows rejects an oversized credential before accessing or replacing the previous credential. The limit applies to the complete URL/key/revision JSON encoded as UTF-16, not just the API key. Shorter credentials continue through the same native-store workflow.

Windows' generic credential blob is limited to 2,560 bytes by [Microsoft's CREDENTIALW contract](https://learn.microsoft.com/en-us/windows/win32/api/wincred/ns-wincred-credentialw). The installed `keyring.backends.Windows.WinVaultKeyring` writes its password as UTF-16 and does not split blobs; its source was inspected locally. This size check is source-backed, not a native Windows measurement.

Latest validation: **91 tests passed** with the source-backed local suite enabled, including **13 platform-contract tests** and native Codex 0.171.0 / OpenCode 2.3.2 runs on macOS.

## Reproduce the local contracts

```sh
PYTHONPATH=felix-agent/scripts:felix-agent/tests python3 -m unittest test_platform_compatibility -v
```

The contract suite uses disposable fake credentials and temporary files. It does not read real Linux or Windows credentials. Full native Linux/Windows acceptance remains unverified under the requested local-only/no-VM constraint.
