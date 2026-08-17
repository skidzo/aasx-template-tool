import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";

const [outputPath, screenshotPath, packagePath, expectedSubmodel, expectedDocumentation] = process.argv.slice(2);
if (![outputPath, screenshotPath, packagePath, expectedSubmodel, expectedDocumentation].every(Boolean)) {
  throw new Error("usage: node capture_package_explorer_blazor.mjs OUTPUT.json SCREENSHOT.png PACKAGE.aasx EXPECTED-SM EXPECTED-DOC");
}

const targets = await (await fetch("http://127.0.0.1:9223/json")).json();
const page = targets.find((item) => item.type === "page");
if (!page) throw new Error("no page target");
const socket = new WebSocket(page.webSocketDebuggerUrl);
const pending = new Map();
const events = [];
let nextId = 1;
socket.onmessage = (event) => {
  const message = JSON.parse(event.data);
  if (message.id && pending.has(message.id)) {
    pending.get(message.id)(message);
    pending.delete(message.id);
  } else if (message.method) {
    events.push(message);
  }
};
await new Promise((resolve, reject) => {
  socket.onopen = resolve;
  socket.onerror = reject;
});
function call(method, params = {}) {
  const id = nextId++;
  socket.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve) => pending.set(id, resolve));
}
await call("Page.enable");
await call("Runtime.enable");
await call("Log.enable");
await call("Network.enable");
await call("Page.navigate", { url: "http://127.0.0.1:5055" });
await new Promise((resolve) => setTimeout(resolve, 12000));

const evaluated = await call("Runtime.evaluate", {
  expression: `JSON.stringify({
    title: document.title,
    text: document.body.innerText,
    errorVisible: getComputedStyle(document.querySelector("#blazor-error-ui")).display !== "none"
  })`,
  returnByValue: true,
});
const pageState = JSON.parse(evaluated.result.result.value);
const screenshot = await call("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
writeFileSync(screenshotPath, Buffer.from(screenshot.result.data, "base64"));

const errors = events
  .filter((item) =>
    item.method === "Runtime.exceptionThrown" ||
    item.method === "Inspector.targetCrashed" ||
    (item.method === "Log.entryAdded" && item.params.entry.level === "error") ||
    (item.method === "Runtime.consoleAPICalled" && item.params.type === "error"))
  .map((item) => ({ method: item.method, params: item.params }));
const failedRequests = events
  .filter((item) => item.method === "Network.loadingFailed" && !item.params.canceled)
  .map((item) => ({
    url: item.params.url,
    errorText: item.params.errorText,
    type: item.params.type,
  }));
const identifiersVisible = {
  targetSubmodel: pageState.text.includes(expectedSubmodel),
  documentationSubmodel: pageState.text.includes(expectedDocumentation),
};
const passed =
  !pageState.errorVisible &&
  errors.length === 0 &&
  failedRequests.length === 0 &&
  identifiersVisible.targetSubmodel &&
  identifiersVisible.documentationSubmodel;

const evidence = {
  schemaVersion: "1.0",
  generatedAt: new Date().toISOString(),
  surface: {
    id: "eclipse-aaspe-package-explorer-blazor-linux",
    repositoryRevision: "839507a6549707b5293db9e6ad2b5c67987bb408",
    runtime: "BlazorExplorer net8.0 / headless Chromium",
    scope: "Linux Blazor fork surface; not the upstream Windows desktop build",
  },
  subject: {
    path: packagePath,
    sha256: createHash("sha256").update(readFileSync(packagePath)).digest("hex"),
  },
  check: {
    state: passed ? "passed" : "failed",
    title: pageState.title,
    errorVisible: pageState.errorVisible,
    identifiersVisible,
    runtimeErrors: errors,
    failedRequests,
    screenshot: screenshotPath,
  },
};
writeFileSync(outputPath, JSON.stringify(evidence, null, 2) + "\n");
process.stdout.write(JSON.stringify({ state: evidence.check.state, outputPath, screenshotPath }) + "\n");
socket.close();
if (!passed) process.exitCode = 1;
