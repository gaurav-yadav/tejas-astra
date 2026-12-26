import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { openChannel, driver, root } from "./channel.mjs";
import { batch, archiveFrame, angleFraction, difference, displaySample } from "./web/timeline.mjs";
import "../cockpit/instruments/samples.js";

const lua = process.argv[2] ?? "lua";
const session = openChannel(lua);
const { frame, preset } = globalThis.TejasSamples;
const legs = ["left", "nose", "right"];
let samples = 0;

try {
  const archive = name => JSON.parse(readFileSync(
    new URL("../../evidence/mac-visual-r45/" + name + ".json", import.meta.url), "utf8"));
  const canopy = archive("canopy-check").keyed;
  const angles = Object.entries(archive("scrub-clean").visual_angles_degrees);
  assert.equal(canopy.length, 248);
  assert.equal(angles.length, 38);
  for (const [f, angle] of canopy)
    assert.ok(Math.abs(angleFraction("canopy", f) * 79 - angle) < .001, "canopy at " + f);
  for (const [f, values] of angles) {
    for (const index of [4,5])
      assert.ok(Math.abs(angleFraction("airbrake", Number(f)) * 50 - values[index]) < .001, "brake at " + f);
  }
  console.log("248 canopy and 76 brake angles match the archived r45 study");
  const rows = await session.catalog();
  const byName = Object.fromEntries(rows.map(row => [row.name, row]));
  const initial = await session.read("reset");
  assert.match(difference(1, {...initial, nose:"up"}, frame(1).gear), /nose expected down/);
  for (const stride of [1, 4, 7, 192]) {
    let state = await session.read("reload");
    assert.deepEqual(state, initial);
    let f = 1;
    while (true) {
      const current = frame(f);
      assert.equal(difference(f, state, current.gear), "");
      for (const leg of legs) assert.equal(state[leg], current.gear[leg], leg + " at " + f);
      if (f === 73 || f === 97) assert.equal(state.canopyTravel, 1);
      if (f === 145) assert.equal(state.canopyTravel, 0);
      if (f === 601 || f === 625) assert.equal(state.airbrakeTravel, 1);
      if (f === 657) assert.equal(state.airbrakeTravel, 0);
      for (const [key, value] of Object.entries(state)) {
        if (!legs.includes(key)) assert.ok(value >= 0 && value <= 1, key + " outside review range");
      }
      samples++;
      if (f === 673) break;
      const { ticks, events } = batch(f, stride, byName);
      const pairs = events.map(([id, value]) => id + ":" + value);
      state = await session.read(["step", ticks, ...pairs].join(" "));
      f += ticks;
    }
    assert.deepEqual(state, initial);
  }
  const up = await session.read("step 96 3001:1 3001:0");
  assert.deepEqual(displaySample(preset("lost"), up), preset("lost"));
  assert.deepEqual(displaySample(preset("partial"), up).gear, {nose:"up", left:"up", right:null});
  assert.deepEqual(displaySample(preset("zero"), up).gear, frame(337).gear);
  assert.equal(archiveFrame("gear", up), 337);
  assert.equal(archiveFrame("canopy", up), 25);
  assert.equal(archiveFrame("airbrake", up), 577);
  for (const command of ["step 0", "step 193", "step 1 3002:1 9999:1", "step 1 3051:nan",
                         "step 1 3001:0.5", "step 1 3052:1.001", "not-a-command"]) {
    await assert.rejects(session.request(command), /error (step|event)/);
    assert.deepEqual(await session.read("step 1"), up, "non-atomic " + command);
  }
  for (const ticks of [1, 24, 48, 72, 95, 96]) {
    await session.read("reset");
    const mid = await session.read("step " + ticks + " 3001:1 3001:0");
    assert.ok(Math.abs(mid.gearTravel - ticks / 96) < 1e-10);
    const back = await session.read("step " + ticks + " 3001:1 3001:0");
    assert.deepEqual(back, initial);
  }
  await session.read("step 24 3002:1 3002:0 3003:1 3003:0 3005:1 3051:0.5 3054:0.5");
  const released = await session.read("release");
  assert.equal(released.pitch, 0);
  assert.equal(released.brake, 0);
  assert.equal(released.throttle, .75);
  assert.equal(released.canopyTravel, .5);
  assert.equal(released.airbrakeTravel, 1);
  assert.deepEqual(await session.read("reset"), initial);
  const cold = spawnSync(lua, [driver], { cwd: root, input: "step 1\n", encoding: "utf8" });
  assert.equal(cold.status, 0, cold.stderr);
  assert.equal(cold.stdout.trim(), await session.request("step 1"), "process restart");
  console.log(samples + " pose checks over four playback strides, seven invalid packets and independent reset");
} finally {
  session.close();
}
