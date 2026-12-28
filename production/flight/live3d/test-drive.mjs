// Local-only protocol test. The Lua device and atomic relay are real. The
// server transport and receiver are stand-ins, so this test needs no ports.
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { openChannel } from "../testbench/channel.mjs";
import { runtime } from "../testbench/serve.mjs";
import { createRelay } from "./relay.mjs";
import { drive } from "./drive.mjs";

const base = "http://127.0.0.1:23821";
const lua = openChannel(process.argv[2] ?? runtime().name);
const originalFetch = globalThis.fetch;
const id = "private-session";
const names = ["neutral","pitchUp","pitchDown","rollLeft","rollRight","yawLeft","yawRight",
  "steerRight","canopy100","airbrake100","gear50","gear100","combined","light","reset"];

async function exercise(fault) {
  const dir = mkdtempSync(join(tmpdir(),"tejas-drive-"));
  const relay = createRelay(dir);
  let count = 0, closed = false;
  globalThis.fetch = async (url, init) => {
    assert.equal(url,base + "/device");
    assert.equal(init.method,"POST");
    assert.equal(init.headers.Origin,base);
    assert.equal(init.headers["Content-Type"],"application/json");
    const packet = JSON.parse(init.body);
    const opening = packet.op === "open";
    if (opening) assert.deepEqual(packet,{op:"open",panel:true});
    else assert.equal(packet.id,id);
    if (packet.op === "close") {
      closed = true;
      return Response.json({});
    }
    if (fault === "http" && !opening) return Response.json("Expired",{status:410});
    const catalog = opening ? await lua.catalog() : null;
    if (opening) await lua.catalog(true);
    const line = packet.op === "step" ?
      ["step",packet.ticks,...packet.events.map(pair => pair.join(":"))].join(" ") : "reset";
    const state = await lua.read(line);
    count++;
    relay.publish(fault === "relay" ? {...state, brake:1} : state);
    function observe(advance) {
      if (advance) relay.publish(state); // Equivalent to a heartbeat before consumption.
      const {seq, state:pose} = JSON.parse(readFileSync(join(dir,"pose.json"),"utf8"));
      if (fault && Object.hasOwn(pose, fault)) pose[fault] = 1;
      const message = {seq, state:pose, metrics:{sample:count}};
      if (fault === "metrics") delete message.metrics;
      writeFileSync(join(dir,"pending"), JSON.stringify(message));
      renameSync(join(dir,"pending"),join(dir,"observed.json"));
    }
    // Alternate immediate, matching replies and a later, higher sequence.
    // On delayed replies the previous observed.json is deliberately stale.
    if (count % 2) observe(false);
    else setImmediate(() => observe(true));
    return Response.json(opening ? {id,catalog,state} : state);
  };
  try {
    const result = await drive(base, dir);
    assert.ok(result.passed);
    assert.deepEqual(result.samples.map(s => s.name), names);
    assert.equal(count, names.length);
    let last = 0;
    for (const [i, sample] of result.samples.entries()) {
      assert.equal(sample.metrics.sample, i + 1);
      assert.ok(sample.seq > last);
      assert.equal(Object.keys(sample.state).length, 11);
      last = sample.seq;
    }
    assert.deepEqual(result.samples.at(-1).state, result.samples[0].state);
    assert.equal(result.samples.find(s => s.name === "gear50").state.gearTravel, 0.5);
    assert.equal(result.samples.find(s => s.name === "combined").state.roll, 1);
    assert.ok(!JSON.stringify(result).includes(id) && !JSON.stringify(result).includes(dir));
  } finally {
    relay.close();
    rmSync(dir,{recursive:true,force:true});
    assert.ok(closed, "Driver did not close its own session");
  }
}

try {
  await assert.rejects(drive("https://example.invalid", ""), /local bench/);
  await exercise();
  for (const field of ["pitch","roll","yaw","steer","throttle","brake","trim","gearTravel",
                      "canopyTravel","airbrakeTravel","light"])
    await assert.rejects(exercise(field), new RegExp("receiver mismatch for " + field));
  await assert.rejects(exercise("relay"), /relay mismatch for brake/);
  await assert.rejects(exercise("metrics"), /missing metrics/);
  await assert.rejects(exercise("http"), /HTTP 410/);
  console.log("PASS 15 Lua poses, stale and newer sequences, all 11 field mismatches, missing metrics, session cleanup");
} finally {
  globalThis.fetch = originalFetch;
  lua.close();
}
