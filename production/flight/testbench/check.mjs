import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import "../cockpit/instruments/samples.js";
import {preflight} from "./preflight.mjs";

const root = fileURLToPath(new URL("../../../", import.meta.url));
const flight = "production/flight";
const lab = flight + "/cockpit/instruments";
const bench = flight + "/testbench";
const legs = ["nose", "left", "right"];
const presets = ["level", "climb", "descent", "zero", "lost", "restored", "partial", "approach"];
const checks = [];

function run(command, args, input = "", timeout = 30000) {
  const result = spawnSync(command, args, { cwd: root, input, encoding: "utf8", timeout });
  if (result.error) throw result.error;
  if (result.status !== 0) {
    throw new Error([command + " exited " + (result.signal || result.status),
      result.stdout, result.stderr].join("\n").trim());
  }
  return result.stdout.trim();
}

// Preflight reads the exact on-disk names without executing the candidate.
function packageFiles() {
  const report = preflight();
  assert.ok(report.passed, JSON.stringify(report.issues));
  return report.files.length+" source files, "+report.references.length+" local references. "+report.installation;
}

function check(name, test) {
  try {
    checks.push({ name, status: "PASS", detail: test() });
  } catch (error) {
    checks.push({ name, status: "FAIL", detail: error.message });
  }
}

function replay(lua, args) {
  const archive = new URL("../../evidence/mac-visual-r45/link-check.json", import.meta.url);
  const { samples, mismatch, legs_vs_indications: changes } = JSON.parse(readFileSync(archive, "utf8"));
  assert.equal(samples, 673, "r45 sample count");
  assert.deepEqual(mismatch, [], "unresolved r45 mismatches");
  assert.equal(changes[0][0], 1, "missing initial state");
  let last = 0;
  const input = [changes.length];
  for (const [at, pose] of changes) {
    assert.ok(Number.isInteger(at) && at > last && at <= samples, "invalid transition at " + at);
    input.push([at, ...legs.map(leg => pose[leg])].join(" "));
    last = at;
  }
  input.push(samples, "");
  const output = run(lua, [...args, flight + "/testbench/replay.lua"], input.join("\n"));
  const rows = output.split(/\r?\n/).map(line => line.split("\t"));
  assert.equal(rows.length, samples + presets.length, "unexpected replay length");
  function checkGear(actual, expected, label) {
    assert.equal(actual.length, legs.length, label + " leg count");
    legs.forEach((leg, i) => {
      const want = expected[leg] ?? "-";
      assert.equal(actual[i], want, label + " " + leg + " expected " + want + ", got " + actual[i]);
    });
  }
  for (let i = 1; i <= samples; i++) {
    const [id, ...gear] = rows[i - 1];
    assert.equal(id, String(i), "frame sequence");
    checkGear(gear, globalThis.TejasSamples.frame(i).gear, "frame " + i);
  }
  presets.forEach((preset, i) => {
    const [id, speed, climb, ...gear] = rows[samples + i];
    assert.equal(id, preset, "preset order");
    const expected = globalThis.TejasSamples.preset(id);
    for (const [key, value] of [["iasKt", speed], ["verticalSpeedFpm", climb]]) {
      const want = expected[key];
      const matches = want === null ? value === "-" :
        value !== "" && Math.abs(Number(value) - want) < 1e-7;
      assert.ok(matches, id + " " + key + " expected " + want + ", got " + value);
    }
    checkGear(gear, expected.gear, id);
  });
  return samples + " frames, " + samples * legs.length + " leg comparisons, " +
    presets.length + " airspeed, vertical speed and gear presets";
}

check("Module layout", packageFiles);
check("Preflight negative cases", () => run(process.execPath, [bench + "/test-preflight.mjs"]));
check("Session format", () => run(process.execPath, [bench + "/test-tape.mjs"]));
check("Controller configuration", () => run(process.execPath, [bench + "/test-controller.mjs"]));
check("Luacheck with Lua 5.1 globals", () => run("luacheck", [
  "--no-config", "--no-default-config", "--no-cache", "--no-color", "--codes",
  "--std", "lua51", flight
]).split("\n").at(-1));
check("Cockpit fixtures", () => run(process.execPath, [bench + "/test-instruments.mjs"]));
check("Display fixtures", () => {
  const tap = run(process.execPath, ["--test", "--test-reporter=tap", lab + "/test-samples.cjs"]);
  const passed = Number(tap.match(/^# pass (\d+)$/m)?.[1]);
  assert.ok(passed >= 7 && /^# skipped 0$/m.test(tap), "Incomplete display suite\n" + tap);
  return passed + " tests passed";
});

const runtimes = ["luajit", "lua"].filter(name =>
  spawnSync(name, ["-v"], { cwd: root, timeout: 5000 }).error?.code !== "ENOENT");
if (!runtimes.length) checks.push({ name: "Lua runtime", status: "FAIL", detail: "Need luajit or lua on PATH" });
if (!runtimes.includes("luajit")) {
  checks.push({ name: "LuaJIT", status: "SKIP", detail: "No standalone luajit on PATH" });
}
for (const lua of runtimes) {
  const args = lua === "luajit" ? ["-joff"] : [];
  check(lua + " readings", () => {
    const version = run(lua, [...args, "-e", "print(jit and jit.version or _VERSION)"]);
    return version + " · " + run(lua, [...args, lab + "/test-readings.lua"]);
  });
  check(lua + " replay against display fixtures", () => replay(lua, args));
  check(lua + " profile consistency", () => run(lua, [...args, bench + "/profiles.lua"]));
  check(lua + " module callbacks", () => run(lua, [...args, bench + "/test-module.lua"]));
  check(lua + " shared panel callbacks", () => run(lua, [...args, bench + "/panel.lua"]));
  check(lua + " display transitions", () => run(process.execPath, [bench + "/test-sequence.mjs", lua]));
  check(lua + " cockpit panel", () => run(process.execPath, [bench + "/test-panel.mjs", lua]));
  check(lua + " session CLI", () => run(process.execPath, [bench + "/test-replay.mjs", lua]));
  const target = runtimes.find(runtime => runtime !== lua) || lua;
  check(lua + " session to " + target, () => run(process.execPath, [bench + "/test-portability.mjs", lua, target]));
  check(lua + " combined playback", () => run(process.execPath, [bench + "/test-motion.mjs", lua]));
}

if (runtimes.length) check("Action inventory", () => run(process.execPath, [
  bench + "/test-map.mjs", runtimes[0], ...(process.argv.includes("--v80") ? ["--v80"] : [])
]));
if (process.argv.includes("--ui")) {
  check("Local server", () => run(process.execPath, [bench + "/test-server.mjs"]));
  check("Interactive cockpit", () => run(process.execPath, [bench + "/test-browser.mjs", "--cockpit"], "", 120000));
  check("Record and replay", () => run(process.execPath, [bench + "/test-browser.mjs", "--replay"], "", 120000));
  check("Delayed release and drawing stall", () => run(process.execPath, [bench + "/test-browser.mjs", "--stalled-frames"], "", 120000));
  check("Recording files", () => run(process.execPath, [bench + "/test-browser.mjs", "--files"], "", 120000));
  check("Display startup", () => run(process.execPath, [bench + "/test-browser.mjs", "--startup"], "", 120000));
  check("Panel hit areas", () => run(process.execPath, [bench + "/test-browser.mjs", "--clicks"], "", 120000));
  check("Binding calibration", () => run(process.execPath, [bench + "/test-browser.mjs", "--lab"], "", 120000));
  check("Chrome interaction", () => run(process.execPath, [bench + "/test-browser.mjs"], "", 120000));
}
const passed = !checks.some(c => c.status === "FAIL");
const pending = ["DCS module loading and controls", "EDM and ModelViewer", "Live readings and reload"];
if (process.argv.includes("--json")) {
  console.log(JSON.stringify({ scope: "offline", passed, checks, windowsUntested: pending }, null, 2));
} else {
  console.log("Tejas Mk1 · Mac bench · Offline tests");
  for (const c of checks) console.log(c.status, c.name, "·", c.detail);
  console.log("UNTESTED on Windows · " + pending.join(" · "));
}
process.exitCode = passed ? 0 : 1;
