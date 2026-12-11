# scheduler — OpenCode plugin package

The one genuine OpenCode plugin in this repository. OpenCode has no
Claude-style lifecycle hooks, so this small TypeScript package registers
OpenCode hooks and forwards them to the existing Python scheduling core
(`../scripts/scheduler.py hook --engine opencode`) with synthesized
Claude-shaped payloads:

| OpenCode signal | Python hook event |
|---|---|
| prompt admission (`session.hook("prompt")`) | `UserPromptSubmit` (session join, tick interception) |
| `session.idle` / `session.execution.succeeded` | `Stop` |
| `session.execution.failed` / `session.execution.interrupted` | `StopFailure` / `Interrupt` |
| `session.deleted` | `SessionEnd` |

A periodic poll (default every 60s) replaces the native minute clocks other
hosts provide: it asks the Python core about due `opencode` schedules, and
the core coalesces missed occurrences to the latest one only, so catch-up
after downtime replays exactly one occurrence. Due work is dispatched with
`ctx.session.prompt`; idle ticks are never admitted to the model. There is
no CronCreate/PostToolUse binding in OpenCode — the poll itself is the
clock, recorded with the synthetic native id `opencode-tick`.

`package.json` `version` mirrors `../plugin.json` (enforced by
`../tests/test_opencode_package.py`); `id` is `scheduler` via
`Plugin.define` in `src/index.ts`. Dependencies are pinned to exact
versions (`@opencode/plugin` 2.5.1, `typescript` 5.9.3) for reproducible
loads and typechecks; `bun.lock` is committed.

## Loading

The verified loading path on OpenCode v2.0.29 is `.opencode/plugins/`
auto-load: copy `src/index.ts` into the project's `.opencode/plugins/`
as `scheduler.ts` and point it at the Python core with
`SESSION_SCHEDULER_HELPER` (see the root README for the exact commands).
`../tests/test_opencode_package.py` exercises only this auto-load path.

Config `plugins` entries for this package (string package dir, string
entrypoint file, and `{package}` object form, all probed on v2.0.29) did
not execute `setup()` — no `scheduler` plugin registered and no hook
receipt was recorded — so do not rely on the generated entry alone on
that version. A `bun install`ed copy could not be confirmed locally (the
install timed out), while auto-load works without a local
`node_modules`.

## Options

Passed through the object form of the `plugins` config entry (all optional):

- `helper` — path to `scheduler.py` (default: resolved relative to this
  package, falling back to `<location>/scheduler/scripts/scheduler.py`)
- `python` — interpreter used to run the helper (default `python3`, or
  `$SESSION_SCHEDULER_PYTHON`)
- `stateHome` — scheduler state directory (default `$SESSION_SCHEDULER_HOME`
  / platform default; passed as `--state-home`)
- `intervalMs` — poll interval in milliseconds (default `60000`)

The Python runtime must be installed once (`scheduler.py install-runtime`)
for scheduling to claim occurrences; without it the hooks fail open and
prompts pass through unchanged.
