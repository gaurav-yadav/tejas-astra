import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { openChannel } from "../testbench/channel.mjs";
import { runtime } from "../testbench/serve.mjs";
import { scenarios } from "./scenarios.mjs";

const lua = process.argv[2] ?? runtime().name;
const script = fileURLToPath(new URL("./scenarios.mjs", import.meta.url));
const run = spawnSync(process.execPath, [script, ...process.argv.slice(2)], {encoding:"utf8", timeout:15000});
assert.equal(run.status, 0, run.stderr);
const result = JSON.parse(run.stdout);
assert.deepEqual(result, await scenarios(lua), "Fresh process and imported generator must match");

const names = [
  "neutral", "pitchUp", "pitchDown", "rollLeft", "rollRight", "yawLeft", "yawRight",
  "steerLeft", "steerRight", "light", "combined",
  "gear0", "gear25", "gear50", "gear75", "gear100", "gearReverse75", "gearReverse50", "gearReverse25", "gearReverse0",
  "canopy0", "canopy25", "canopy50", "canopy75", "canopy100",
  "airbrake0", "airbrake25", "airbrake50", "airbrake75", "airbrake100",
  "trimUp", "wheelBrake", "throttle", "reset"
];
assert.deepEqual(result.poses.map(p => p.name), names);
const states = Object.fromEntries(result.poses.map(({name, state}) => [name, state]));
const {neutral} = states;
const channel = openChannel(lua);
try {
  const commands = await channel.catalog();
  await channel.catalog(true);
  assert.deepEqual(neutral, await channel.read("reset"));
  for (const [name, state] of Object.entries(states))
    assert.deepEqual(Object.keys(state).sort(), Object.keys(neutral).sort(), name + " raw fields");

  // Check button poses against the corresponding independent axis inputs.
  for (const [axis, positive, negative] of [
    ["pitch","pitchUp","pitchDown"], ["roll","rollRight","rollLeft"],
    ["yaw","yawRight","yawLeft"], ["steer","steerRight","steerLeft"]
  ]) {
    const {id} = commands.find(row => row.name === axis && row.mode === "axis");
    for (const [name, sign] of [[positive,1],[negative,-1]]) {
      assert.equal(states[name][axis], sign, name);
      assert.deepEqual(states[name], await channel.read("step 1 " + id + ":" + sign), name + " axis parity");
      assert.deepEqual(await channel.read("release"), neutral);
    }
  }
} finally {
  channel.close();
}

function expect(name, changes) {
  assert.deepEqual(states[name], {...neutral, ...changes}, name);
}
for (const field of ["pitch","roll","yaw","steer","brake","trim","throttle","canopy","gear","light","airbrake"])
  assert.equal(neutral[field], 0, field + " neutral");
expect("light", {light:1});
expect("combined", {
  pitch:1, roll:1, yaw:1, canopy:1, canopyTravel:1, airbrake:1, airbrakeTravel:1,
  pitchDeg:15, bankDeg:45, verticalSpeedFpm:1800, altFt:4000, headingDeg:48
});
expect("trimUp", {trim:1, pitchDeg:3});
expect("wheelBrake", {brake:1});
expect("throttle", {throttle:1, iasKt:320, rpmPct:100});
expect("reset", {});

for (const percent of [0,25,50,75,100]) {
  for (const name of ["canopy", "airbrake"])
    expect(name + percent, {[name]:Number(percent>0), [name+"Travel"]:percent/100});
  const forward = states["gear"+percent];
  assert.equal(forward.gear, Number(percent>0));
  assert.equal(forward.gearTravel, percent/100);
  const label = percent === 0 ? "down" : percent === 100 ? "up" : "transit";
  for (const leg of ["nose","left","right"]) assert.equal(forward[leg], label);
  if (percent < 100) assert.deepEqual(states["gearReverse"+percent], {...forward, gear:0});
}
// Independent quarter samples from the recorded study's frame spans.
for (const [percent, nose, main, door, frontLeaf, mainLeaf] of [
  [0,0,0,1,0,0], [25,1/52,15/64,1,17/24,7/15], [50,25/52,39/64,1,1,23/30],
  [75,49/52,63/64,1,1,0], [100,1,1,0,0,0]
]) {
  const pose = states["gear"+percent];
  for (const [field, want] of Object.entries({noseTravel:nose, mainTravel:main, frontDoor:door, frontLeaf, mainLeaf}))
    assert.ok(Math.abs(pose[field]-want)<1e-10, "gear"+percent+" "+field);
}
assert.deepEqual(states.gearReverse0, neutral);
console.log("PASS", lua, names.length, "raw poses, axis parity, gear and door reversals, trim, brakes, throttle and reset");
