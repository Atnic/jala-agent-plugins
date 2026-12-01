// Optional integration fixture: real Felix server/engine, temporary Contacts and a fake Harness.
import fs from "node:fs/promises";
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

const cfg = await makeTestConfig("felix-plugin-contract-");
const keys: string[] = [];
for (const name of ["plugin-a", "plugin-b"]) {
  await createContactFromEditor(cfg, "api", name, { allowed_permissions: [] });
  keys.push((await changeFelixApiKey(cfg, name, "create")).api_key);
}
const engine = new FelixEngine(cfg, [], new FakeHarness());
await engine.boot();
const app = await startAppServer(cfg, engine, 0, { host: "127.0.0.1" });
// Python consumes this pipe privately; tests never print its credentials.
console.log("FIXTURE_READY:" + JSON.stringify({ base_url: `http://127.0.0.1:${app.port}/v1`, keys }));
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
