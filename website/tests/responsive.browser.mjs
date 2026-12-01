// Node 22+ and an installed Chrome/Chromium; no browser package or download.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { basename, dirname, join, resolve } from "node:path";
import { setTimeout as delay } from "node:timers/promises";
import { contrast } from "./theme-contrast.mjs";

const base = new URL(process.argv[2] || "http://127.0.0.1:3317");
assert.ok(!base.username && !base.password && !base.search && !base.hash);
assert.ok(base.protocol === "https:" || (base.protocol === "http:" && ["localhost", "127.0.0.1", "[::1]"].includes(base.hostname)));
assert.ok(process.env.CHROME_PATH, "Set CHROME_PATH to an installed Chrome/Chromium executable");
const profile = await mkdtemp(join(tmpdir(), "seclume-responsive-"));
const child = spawn(process.env.CHROME_PATH, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--no-default-browser-check", "--disable-background-timer-throttling", "about:blank"], { stdio: "ignore", windowsHide: true });
let socket;
let sequence = 0;
const pending = new Map();
function command(method, params = {}, sessionId) {
  const id = ++sequence;
  return new Promise((accept, reject) => {
    const timer = setTimeout(() => { pending.delete(id); reject(new Error(`CDP timeout: ${method}`)); }, 15000);
    pending.set(id, { accept, reject, timer });
    socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
}
try {
  child.on("error", () => {});
  let endpoint;
  for (let attempt = 0; attempt < 120; attempt++) {
    try {
      const [port, path] = (await readFile(join(profile, "DevToolsActivePort"), "utf8")).trim().split(/\r?\n/);
      endpoint = `ws://127.0.0.1:${Number(port)}${path}`;
      break;
    } catch { await delay(250); }
  }
  assert.ok(endpoint, "Chrome did not expose its temporary debugging endpoint");
  socket = new WebSocket(endpoint);
  await once(socket, "open");
  socket.addEventListener("message", event => {
    const message = JSON.parse(event.data);
    const item = pending.get(message.id);
    if (!item) return;
    pending.delete(message.id);
    clearTimeout(item.timer);
    if (message.error) item.reject(new Error("CDP command failed"));
    else item.accept(message.result);
  });
  const { targetId } = await command("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await command("Target.attachToTarget", { targetId, flatten: true });
  const send = (method, params) => command(method, params, sessionId);
  await send("Page.enable");
  async function evaluate(expression) {
    const result = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    assert.ok(!result.exceptionDetails, "Browser evaluation failed");
    return result.result.value;
  }
  for (const width of [360, 390, 768, 1024, 1280]) {
    await send("Emulation.setDeviceMetricsOverride", { width, height: 1000, deviceScaleFactor: 1, mobile: false });
    for (const path of ["/", "/playground", "/company/about", "/legal/privacy"]) {
      const response = await fetch(new URL(path, base), { signal: AbortSignal.timeout(15000) });
      assert.equal(response.status, 200, `${path}: expected HTTP 200`);
      await response.body.cancel();
      await send("Page.navigate", { url: new URL(path, base).href });
      await delay(1500);
      await evaluate("document.fonts.ready.then(() => true)");
      const state = await evaluate(`(${function () {
        const visible = node => node.getClientRects().length && getComputedStyle(node).visibility !== "hidden" && !node.closest('[aria-hidden="true"]');
        const targets = [...document.querySelectorAll('button,a,[role="button"],summary')].filter(visible).filter(node => !node.matches('.skip-link') && !node.closest('p'));
        const short = targets.filter(node => { const box = node.getBoundingClientRect(); return box.height < 43.5 || box.width < 43.5; });
        const heads = [...document.querySelectorAll('th')].map(node => ({ ink: getComputedStyle(node).color, ground: getComputedStyle(document.body).backgroundColor }));
        return { width: innerWidth, hasMain: !!document.querySelector('main#main-content'), overflow: document.documentElement.scrollWidth > innerWidth, shortTargets: short.length, heads, modelContainsOriginals: [...document.querySelectorAll('[data-flow-panel="model"]')].some(node => /Chinedu Okafor|0803 123 4567|22334455667/.test(node.textContent)) };
      }.toString()})()`);
      assert.equal(state.hasMain, true, `${path}: main content missing`);
      assert.equal(state.overflow, false, `${width} ${path}: horizontal overflow`);
      assert.equal(state.shortTargets, 0, `${width} ${path}: targets smaller than 44px`);
      assert.equal(state.modelContainsOriginals, false, "Illustrated Upstream contains originals");
      const hex = rgb => "#" + rgb.match(/\d+/g).slice(0, 3).map(value => Number(value).toString(16).padStart(2, "0")).join("");
      for (const head of state.heads) assert.ok(contrast(hex(head.ink), hex(head.ground)) >= 4.5, "Table heading contrast");
      console.log(`PASS ${width}px ${path}: no overflow; targets >=44px; illustrated Upstream safe`);
    }
  }
} finally {
  if (socket?.readyState === WebSocket.OPEN) {
    try { await command("Browser.close"); } catch { /* Browser may close before acknowledging. */ }
    socket.close();
  }
  child.kill();
  for (const item of pending.values()) clearTimeout(item.timer);
  // Delete only this run's freshly allocated directory directly under the OS temp root.
  assert.equal(resolve(dirname(profile)), resolve(tmpdir()));
  assert.ok(basename(profile).startsWith("seclume-responsive-"));
  await delay(500);
  await rm(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
