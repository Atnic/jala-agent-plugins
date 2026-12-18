// Optional integration fixture: real Felix server/engine, temporary Contacts and a fake Harness.
import fs from "node:fs/promises";
import { writeFileSync } from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const root = process.argv[2]!;
const load = (file: string) => import(pathToFileURL(path.join(root, file)).href);
const { makeTestConfig } = await load("tests/helpers/workspace.ts");
const { FakeHarness } = await load("tests/helpers/fake-harness.ts");
const { FelixEngine } = await load("src/engine.ts");
const { startAppServer } = await load("src/server/app.ts");
const { createContactFromEditor } = await load("src/slices/contacts/index.ts");
const { changeFelixApiKey } = await load("src/slices/contacts/api-keys.ts");
const { parseAgentOutput } = await load("src/core/harness-common.ts");
const { parseClientToolHandoff } = await load("src/core/client-tools.ts");

const cfg = await makeTestConfig("felix-plugin-contract-");
const keys: string[] = [];
for (const name of ["plugin-a", "plugin-b"]) {
  await createContactFromEditor(cfg, "api", name, { allowed_permissions: [] });
  keys.push((await changeFelixApiKey(cfg, name, "create")).api_key);
}
const nativeMode = process.argv[3];
// Scripted mode pauses once per thread on the get_weather caller tool when a
// request declares it; resumed turns and every other turn reply "ok".
const pausedThreads = new Set<string>();
const scripted = nativeMode === "scripted" ? { run: async (input: any) => {
  const tools = input.sourceContext.clientTools ?? [];
  const tool = tools.find((candidate: any) => candidate.name === "get_weather");
  const threadKey = input.thread?.state?.thread_key ?? "";
  if (!tool || pausedThreads.has(threadKey)) {
    return { sessionId: "fake-session-id", exitCode: 0, success: true,
             parsed: { kind: "reply", text: "ok" }, logPath: "/dev/null" };
  }
  pausedThreads.add(threadKey);
  return { sessionId: "fake-session-id", exitCode: 0, success: true,
           parsed: parseClientToolHandoff(JSON.stringify({ type: "client_tool_calls",
             calls: [{ name: tool.name + "_client", arguments: { city: "Jakarta" } }] }), tools),
           logPath: "/dev/null" };
} } : null;
const harness = scripted ?? (["codex", "opencode"].includes(nativeMode) ? { run: async (input: any) => {
  const tools = input.sourceContext.clientTools;
  const marker = nativeMode === "codex" ? "FELIX_CODEX_TOOL_OK" : "FELIX_OPENCODE_TOOL_OK";
  let parsed;
  if (!input.event.text.includes(marker)) {
    const tool = tools.find((item: any) => item.name === (nativeMode === "codex" ? "exec_command" : "shell"));
    if (!tool) throw new Error("Expected native function tool");
    const name = (tool.namespace ? tool.namespace + "." : "") + tool.name + "_client";
    const args = nativeMode === "codex" ? { cmd: "printf " + marker, login: false, max_output_tokens: 100 }
      : { command: "printf " + marker };
    parsed = parseAgentOutput(JSON.stringify({ type: "client_tool_calls", calls: [{ name, arguments: args }] }), tools);
  } else {
    parsed = { kind: "reply", text: nativeMode === "codex" ? "FELIX_CODEX_SETUP_OK" : "FELIX_OPENCODE_SETUP_OK" };
  }
  return { sessionId: "native-contract-session", exitCode: 0, success: true, parsed, logPath: "/dev/null" };
} } : new FakeHarness());
const engine = new FelixEngine(cfg, [], harness);
await engine.boot();
const app = await startAppServer(cfg, engine, 0, { host: "127.0.0.1" });
const stats = { websocketUpgrades: 0, httpResponses: 0 };
const statsPath = path.join(cfg.WORKSPACE_DIR, "plugin-native-transport.json");
const saveStats = () => writeFileSync(statsPath, JSON.stringify(stats));
saveStats();
app.server.on("upgrade", (req: any) => {
  if (req.url?.split("?")[0] === "/v1/responses") { stats.websocketUpgrades++; saveStats(); }
});
app.server.on("request", (req: any) => {
  if (req.url?.split("?")[0] === "/v1/responses" && req.method === "POST") { stats.httpResponses++; saveStats(); }
});
// Python consumes this pipe privately; tests never print its credentials.
console.log("FIXTURE_READY:" + JSON.stringify({ base_url: `http://127.0.0.1:${app.port}/v1`, keys, stats_path: statsPath }));
let stopping = false;
async function stop() {
  if (stopping) return;
  stopping = true;
  await engine.drain(1000);
  await new Promise<void>(resolve => { app.server.close(() => resolve()); app.server.closeAllConnections(); });
  await fs.rm(path.dirname(cfg.WORKSPACE_DIR), { recursive: true, force: true });
  process.exit(0);
}
process.on("SIGTERM", stop);
process.on("SIGINT", stop);
