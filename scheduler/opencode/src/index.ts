import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { existsSync } from "node:fs"
import { dirname, isAbsolute, resolve } from "node:path"
import { fileURLToPath } from "node:url"

// OpenCode has no Claude-style lifecycle hooks, so this package synthesizes
// the payloads the Python core's hook command already understands and spawns
// it with `--engine opencode`:
//   prompt admission  -> UserPromptSubmit (session join + tick interception)
//   session.idle / execution events -> Stop / StopFailure / Interrupt
//   session.deleted   -> SessionEnd
// A periodic poll replaces the native minute clocks other hosts provide:
// the Python hook coalesces missed occurrences to the latest one, so a poll
// after downtime replays exactly one occurrence, never a storm.

const ENGINE = "opencode"
const TICK_PREFIX = "Session Scheduler tick: "
const TICKER_NATIVE_ID = "opencode-tick"
const HOOK_TIMEOUT_MS = 15_000

interface HookResult {
  continue?: boolean
  stopReason?: string
  hookSpecificOutput?: { hookEventName?: string; additionalContext?: string }
  [key: string]: unknown
}

interface ScheduleJob {
  engine?: string
  session_id?: string
  key?: string
  prompt?: string
  native_id?: string | null
  running?: unknown
  [key: string]: unknown
}

function optionString(options: Record<string, unknown>, key: string): string | undefined {
  const value = options[key]
  return typeof value === "string" && value.length > 0 ? value : undefined
}

function optionNumber(options: Record<string, unknown>, key: string): number | undefined {
  const value = options[key]
  return typeof value === "number" && Number.isFinite(value) && value > 0 ? value : undefined
}

function resolveHelper(options: Record<string, unknown>, locationDirectory: string): string | undefined {
  const configured =
    optionString(options, "helper") ??
    optionString(options, "schedulerPath") ??
    process.env.SESSION_SCHEDULER_HELPER
  const packageDir = dirname(dirname(fileURLToPath(import.meta.url)))
  const candidates = [
    configured,
    resolve(packageDir, "../scripts/scheduler.py"),
    resolve(packageDir, "scripts/scheduler.py"),
    resolve(locationDirectory, "scripts/scheduler.py"),
    resolve(locationDirectory, "scheduler/scripts/scheduler.py"),
  ]
  for (const candidate of candidates) {
    if (!candidate) continue
    const path = isAbsolute(candidate) ? candidate : resolve(locationDirectory, candidate)
    if (existsSync(path)) return path
  }
  return undefined
}

// Run the Python core and parse its single-line JSON reply. Any failure
// (missing runtime, timeout, bad output) resolves to undefined so admission
// and dispatch fail open instead of breaking the host session.
function runPython(
  helper: string,
  python: string,
  stateHome: string | undefined,
  args: string[],
  stdin: string,
  timeoutMs: number,
): Promise<unknown> {
  return new Promise((resolvePromise) => {
    const prefix = stateHome ? ["--state-home", stateHome] : []
    const child = spawn(python, [helper, ...prefix, ...args], { stdio: ["pipe", "pipe", "pipe"] })
    let stdout = ""
    let settled = false
    const finish = (value: unknown) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      resolvePromise(value)
    }
    const timer = setTimeout(() => {
      child.kill("SIGKILL")
      finish(undefined)
    }, timeoutMs)
    child.on("error", () => finish(undefined))
    child.stdout.on("data", (chunk: Buffer) => {
      stdout += chunk.toString()
    })
    child.on("close", (code: number | null) => {
      if (code !== 0) return finish(undefined)
      try {
        finish(JSON.parse(stdout.trim() || "{}"))
      } catch {
        finish(undefined)
      }
    })
    child.stdin.on("error", () => {})
    child.stdin.end(stdin)
  })
}

export default Plugin.define({
  id: "scheduler",
  async setup(ctx) {
    const options = (ctx.options ?? {}) as Record<string, unknown>
    const helper = resolveHelper(options, ctx.location.directory)
    const python =
      optionString(options, "python") ?? process.env.SESSION_SCHEDULER_PYTHON ?? "python3"
    const stateHome = optionString(options, "stateHome") ?? process.env.SESSION_SCHEDULER_HOME
    const intervalMs = optionNumber(options, "intervalMs") ?? 60_000
    if (!helper) {
      console.warn("scheduler: scheduler.py not found; scheduled continuations are disabled")
    }

    const runHook = async (payload: Record<string, unknown>): Promise<HookResult | undefined> => {
      if (!helper) return undefined
      const result = await runPython(
        helper,
        python,
        stateHome,
        ["hook", "--engine", ENGINE],
        JSON.stringify(payload),
        HOOK_TIMEOUT_MS,
      )
      return result !== undefined && typeof result === "object" && result !== null
        ? (result as HookResult)
        : undefined
    }
    const runCommand = async (args: string[]): Promise<unknown> => {
      if (!helper) return undefined
      return runPython(helper, python, stateHome, args, "", HOOK_TIMEOUT_MS)
    }

    // Sessions whose next admitted prompt is our own dispatch; the prompt
    // hook must not feed that prompt back into tick detection.
    const dispatching = new Set<string>()

    const dispatchText = (context: Record<string, unknown>): string => {
      const saved = typeof context.saved_prompt === "string" ? context.saved_prompt : ""
      return (
        "A confirmed scheduled task is due in this session. " +
        "Execute exactly this saved prompt and report the outcome in this conversation:\n\n" +
        saved
      )
    }

    const poll = async (): Promise<void> => {
      const listed = await runCommand(["list"])
      if (!Array.isArray(listed)) return
      const jobs = listed.filter(
        (job): job is ScheduleJob =>
          typeof job === "object" && job !== null && (job as ScheduleJob).engine === ENGINE,
      )
      if (jobs.length === 0) return

      // Best effort: skip sessions OpenCode no longer has. Older hosts may
      // not answer list in this shape, in which case dispatch is attempted
      // and prompt errors are ignored below.
      let liveSessions: Set<string> | undefined
      try {
        const listSessions = ctx.session.list as unknown as () =>
          Promise<Array<{ id?: unknown; sessionID?: unknown }>>
        const sessions = await listSessions()
        if (Array.isArray(sessions)) {
          liveSessions = new Set(
            sessions
              .map((session) => session.id ?? session.sessionID)
              .filter((id): id is string => typeof id === "string"),
          )
        }
      } catch {
        liveSessions = undefined
      }

      for (const job of jobs) {
        const sessionID = typeof job.session_id === "string" ? job.session_id : undefined
        const key = typeof job.key === "string" ? job.key : undefined
        if (!sessionID || !key || job.running) continue
        if (liveSessions && !liveSessions.has(sessionID)) continue
        if (!job.native_id) {
          // There is no native minute clock to bind in OpenCode; this
          // plugin's poll is the clock, so record that synthetic identity.
          await runCommand([
            "bind",
            "--engine",
            ENGINE,
            "--session-id",
            sessionID,
            "--key",
            key,
            "--native-id",
            TICKER_NATIVE_ID,
          ])
        }
        const result = await runHook({
          session_id: sessionID,
          hook_event_name: "UserPromptSubmit",
          cwd: ctx.location.directory,
          prompt: `${TICK_PREFIX}${key}`,
        })
        const additional = result?.hookSpecificOutput?.additionalContext
        if (!additional) continue
        let context: Record<string, unknown>
        try {
          context = JSON.parse(additional) as Record<string, unknown>
        } catch {
          continue
        }
        dispatching.add(sessionID)
        try {
          await ctx.session.prompt({ sessionID, text: dispatchText(context) })
        } catch {
          dispatching.delete(sessionID)
        }
      }
    }

    const promptRegistration = await ctx.session.hook("prompt", async (event) => {
      try {
        const sessionID = String(event.sessionID)
        if (dispatching.delete(sessionID)) return
        const text = event.prompt.text
        const result = await runHook({
          session_id: sessionID,
          hook_event_name: "UserPromptSubmit",
          cwd: ctx.location.directory,
          prompt: text,
        })
        if (!result) return
        if (result.continue === false) {
          // The prompt hook has no rejection API; an idle or cancelled tick
          // must not reach the model as work. Replace it with a no-op note.
          if (text.trim().startsWith(TICK_PREFIX)) {
            event.prompt.text =
              "Session Scheduler maintenance tick with no work due. " +
              "Reply briefly that nothing is due and do not run any task."
          }
          return
        }
        const additional = result.hookSpecificOutput?.additionalContext
        if (additional) {
          event.prompt.text = `${text}\n\nSession Scheduler hook context (authoritative for this tick): ${additional}`
        }
      } catch (error) {
        console.warn("scheduler: prompt hook failed open", error)
      }
    })

    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          const data = (event as { data?: { sessionID?: unknown } }).data
          const sessionID = typeof data?.sessionID === "string" ? data.sessionID : undefined
          if (!sessionID) continue
          const eventName =
            event.type === "session.idle" || event.type === "session.execution.succeeded"
              ? "Stop"
              : event.type === "session.execution.failed"
                ? "StopFailure"
                : event.type === "session.execution.interrupted"
                  ? "Interrupt"
                  : event.type === "session.deleted"
                    ? "SessionEnd"
                    : undefined
          if (!eventName) continue
          await runHook({
            session_id: sessionID,
            hook_event_name: eventName,
            cwd: ctx.location.directory,
          })
        }
      } catch {
        // Aborted during unload, or the event stream ended; nothing to do.
      }
    })()

    const timer = setInterval(() => {
      void poll().catch(() => {})
    }, intervalMs)
    timer.unref?.()
    void poll().catch(() => {})

    return async () => {
      clearInterval(timer)
      controller.abort()
      try {
        await promptRegistration.dispose()
      } catch {
        // Registration may already be gone during host shutdown.
      }
    }
  },
})
