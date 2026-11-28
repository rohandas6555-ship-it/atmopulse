import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import test from "node:test";

const ROOT = process.cwd();
const JS_DIR = join(ROOT, "static", "js");
const HTML_PATH = join(ROOT, "static", "index.html");

test("all ES6 frontend modules are modular and free of unsafe sinks", () => {
  const files = readdirSync(JS_DIR).filter((f) => f.endsWith(".js"));
  assert.ok(files.length >= 6, "Expected modular JS architecture");
  for (const file of files) {
    const code = readFileSync(join(JS_DIR, file), "utf8");
    const lines = code.split(/\r?\n/).length;
    assert.ok(lines <= 105, `${file} exceeds modular line cap (${lines})`);
    assert.ok(!code.includes("eval("), `Unsafe eval in ${file}`);
    assert.ok(!code.includes("innerHTML"), `Unsafe innerHTML in ${file}`);
    assert.ok(!code.includes("document.write"), `Unsafe document.write in ${file}`);
  }
});

test("api.js enforces AbortController timeout and exports all endpoints", () => {
  const api = readFileSync(join(JS_DIR, "api.js"), "utf8");
  assert.ok(api.includes("AbortController"));
  for (const fn of ["fetchAirQuality", "fetchActionPlan", "fetchExposure", "fetchImpact"]) {
    assert.ok(api.includes(`export function ${fn}`), `Missing export ${fn}`);
  }
});

test("index.html includes WCAG landmarks, lang attribute, and canvas role", () => {
  const html = readFileSync(HTML_PATH, "utf8");
  assert.match(html, /<html[^>]+lang="/);
  assert.ok(html.includes("<main"));
  assert.ok(html.includes('role="img"'));
});
