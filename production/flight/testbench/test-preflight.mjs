// Mutate an in-memory directory listing so both Windows and case-insensitive
// Mac volumes can exercise invalid names. The checkout stays untouched.
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {inventory, preflight} from "./preflight.mjs";

const entries = inventory();
const initial = preflight(entries);
const base = "Tejas-Mk1/";
const scripts = base + "Cockpit/Scripts/";
const entry = base + "entry.lua";
const controls = scripts + "controls.lua";
const device = scripts + "device_init.lua";
const panel = scripts + "panel_state.lua";
const keyboard = base + "Input/Tejas-Mk1/keyboard/default.lua";

assert.deepEqual(initial.issues, []);
assert.equal(initial.passed, true);
assert.equal(initial.sourceReview, "PASS");
assert.match(initial.installation, /^BLOCKED/);
assert.match(initial.simulator, /^UNVERIFIED/);
assert.equal(initial.files.length, 9);
assert.equal(initial.references.length, 8);
for (const {path, sha256, bytes} of initial.files) {
  assert.ok(bytes > 0 && /^[0-9a-f]{64}$/.test(sha256), path);
  if (path !== entry && path !== device)
    assert.ok(initial.references.some(r => r.to === path), "Missing reference to " + path);
}

let failures = 0;
function reject(rows, code, path) {
  const report = preflight(rows);
  assert.equal(report.passed, false, path);
  assert.equal(report.sourceReview, "BLOCKED");
  assert.ok(report.issues.some(i => i.code === code && i.path === path),
    JSON.stringify({code, path, issues:report.issues}));
  failures++;
}
function change(path, fields) {
  assert.ok(entries.some(x => x.path === path), path);
  return entries.map(x => x.path === path ? {...x, ...fields} : x);
}
function replace(path, from, to) {
  const original = entries.find(x => x.path === path).bytes.toString();
  assert.ok(original.includes(from), "Fixture changed in " + path + " · " + from);
  return change(path, {bytes:Buffer.from(original.replace(from, to))});
}
for (const path of [entry, keyboard, panel]) reject(entries.filter(e => e.path !== path), "missing", path);
for (const path of ["Tejas-Mk1", base + "Cockpit", keyboard, controls]) {
  const wrong = path.toUpperCase();
  reject(change(path, {path:wrong}), "spelling", wrong);
  reject(change(path, {kind:"unsupported"}), "type", path);
}
for (const name of ["CON", "NUL.lua", "com4.tar.gz", "Lpt1.log", "AUX .txt", "tail.", "space ",
    "x:y", "a?b", "bad\\path", "x\x01y", "A".repeat(256)]) {
  const path = base + name;
  reject([...entries,{path, kind:"file"}], "windows-name", path);
}
for (const name of ["ENTRY.lua", "entry.lua.", "Entry.lua "]) {
  const path = base + name;
  reject([...entries, {path, kind:"file"}], "collision", path);
}
reject([...entries,{path:base + ".DS_Store", kind:"file"}], "extra", base + ".DS_Store");
reject([...entries,{path:base + "unused", kind:"directory"}], "extra", base + "unused");
reject(change(panel, {bytes:Buffer.from([0xff])}), "encoding", panel);
reject(change(panel, {bytes:Buffer.from("-- empty script")}), "content", panel);
reject(change(panel, {bytes:Buffer.from("x\0y")}), "content", panel);
reject(replace(entry, "current_mod_path", "other_root"), "reference", entry);
reject(replace(device, "script_path", "other_folder"), "reference", device);
reject(replace(entry, '"Tejas-Mk1"', '"Tejas-MK1"'), "reference", entry);
reject(replace(entry, '"/Input"', '"/input"'), "reference", entry);
reject(replace(entry, "_G.plugin_done()", "-- _G.plugin_done()"), "reference", entry);
reject(replace(device, '"controls.lua"', '"Controls.lua"'), "reference", device);
reject(replace(controls, '"state.lua"', '"../state.lua"'), "reference", controls);
reject(replace(controls, '"panel_state.lua"', '"missing.lua"'), "reference", controls);
reject(replace(controls, 'dofile(path .. "panel_state.lua")', 'dofile(dynamicPath)'), "reference", controls);
reject(replace(controls, 'dofile(path .. "panel_state.lua")', 'nil --[[dofile(path .. "panel_state.lua")]]'),
       "reference", controls);
const commented = replace(entry, "_G.plugin_done()", '-- dofile("no.lua")\n_G.plugin_done()');
assert.equal(preflight(commented).passed, true);
assert.deepEqual(preflight(), initial, "A test changed the source tree");

const path = fileURLToPath(new URL("./preflight.mjs", import.meta.url));
function cli(args) {
  return spawnSync(process.execPath, [path, "--json", ...args], {encoding:"utf8", timeout:10000});
}
const ok = cli([]);
assert.equal(ok.status, 0, ok.stderr);
assert.deepEqual(JSON.parse(ok.stdout), initial);
const invalid = cli(["--invalid"]);
assert.equal(invalid.status, 1);
assert.equal(JSON.parse(invalid.stdout).passed, false);
console.log("PASS source inventory, references, " + failures + " negative cases and JSON exit codes");
