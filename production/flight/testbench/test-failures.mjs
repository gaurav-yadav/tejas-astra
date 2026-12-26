// Confirm common defects produce real failures. All edits stay in a disposable copy.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { root } from "./channel.mjs";

const flight = "production/flight/";
const pkg = flight + "module/Tejas-Mk1/";
const bench = flight + "testbench/";
const archive = "production/evidence/mac-visual-r45/";
const scratch = join(root, ".research");
mkdirSync(scratch, { recursive: true });
const tmp = mkdtempSync(join(scratch, "phase1-defects-"));
function check(expect) {
  const run = spawnSync(process.execPath, [bench + "check.mjs", "--json"], {
    cwd: tmp, encoding: "utf8", timeout: 30000
  });
  assert.equal(run.status, expect ? 1 : 0, run.stderr + run.stdout);
  const { passed, checks } = JSON.parse(run.stdout);
  assert.equal(passed, !expect);
  if (expect) {
    const failures = checks.filter(c => c.status === "FAIL").map(c => c.name + " " + c.detail);
    assert.match(failures.join("\n"), expect);
  }
}
function inject(label, file, before, after, expected) {
  const path = join(tmp, file);
  const original = readFileSync(path, "utf8");
  assert.ok(original.includes(before), label + " fixture changed");
  writeFileSync(path, original.replace(before, after));
  try { check(expected); } finally { writeFileSync(path, original); }
  console.log("Detected " + label);
}

try {
  for (const rel of [pkg, bench, ...["samples.js","test-samples.cjs","readings.lua","test-readings.lua"]
    .map(name => flight + "cockpit/instruments/" + name),
    ...["link-check.json","scrub-clean.json","canopy-check.json","wing-check.json"].map(name => archive + name),
    "production/evidence/mk1-exterior/log/V80.json"]) {
    cpSync(join(root,rel), join(tmp,rel), {recursive:true});
  }
  check();
  inject("missing registration terminator", pkg + "entry.lua", "_G.plugin_done()", "",
    /missing profile path/);
  inject("duplicate command ID", pkg + "Cockpit/Scripts/command_defs.lua", "3002,", "3001,",
    /duplicate command ID/);
  inject("stale keyboard profile", pkg + "Input/Tejas-Mk1/keyboard/default.lua",
    'key = "G"', 'key = "C"', /out of date profile/);
  inject("reversed rudder", pkg + "Cockpit/Scripts/state.lua",
    'pair("yawRight", "yawLeft"', 'pair("yawLeft", "yawRight"', /yaw expected -1, got 1/);
  inject("lost nose transition", bench + "pose.lua", "264, 316", "265, 316", /nose expected transit/);
  inject("incorrect closing angle", bench + "web/timeline.mjs", "121,19,", "121,40,", /canopy at/);
  inject("missing motion link", bench + "motion-map.mjs", '"noseTravel"', '"wheelsMissing"', /GearRetract_FrontSupport/);
  inject("inverted climb", bench + "replay.lua", "7.62,", "-7.62,", /climb verticalSpeedFpm/);
  inject("accidental global", bench + "replay.lua", "local convert", "unexpected = 1\nlocal convert", /W111/);
  inject("wrong display speed", pkg + "Cockpit/Scripts/panel_state.lua", "120 + input.throttle", "122 + input.throttle",
    /cockpit panel/);
  inject("reversed HUD ladder", bench + "web/hud.mjs", "d.pitchDeg-n", "n-d.pitchDeg",
    /Cockpit fixtures/);
  inject("broken point wrapping", bench + "web/instruments.mjs", "index+step", "index-step",
    /Cockpit fixtures/);
  check();
  console.log("PASS twelve independent failures, clean baseline before and after");
} finally {
  rmSync(tmp, {recursive:true, force:true});
}
