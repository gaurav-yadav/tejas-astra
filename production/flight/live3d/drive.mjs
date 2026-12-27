// Exercise the local browser adapter and verify what the preview received.
// A heartbeat may supersede a pose, but it must carry the same visual state.
import { readFile } from "node:fs/promises";
import { setTimeout as poll } from "node:timers/promises";
import { join } from "node:path";
import { performance } from "node:perf_hooks";

const axes = ["pitch", "roll", "yaw", "steer"];
const toggles = ["canopy", "airbrake", "gear", "light"];
const fields = [...axes, "throttle", "brake", "trim", "gearTravel", "canopyTravel", "airbrakeTravel", "light"];
const neutral = Object.fromEntries(fields.map(key => [key, 0]));
const sequence = [
  ["pitchUp", 1, {pitch:1}], ["pitchDown", 1, {pitch:-1}],
  ["rollLeft", 1, {roll:-1}], ["rollRight", 1, {roll:1}],
  ["yawLeft", 1, {yaw:-1}], ["yawRight", 1, {yaw:1}],
  ["steerRight", 1, {steer:1}],
  ["canopy100", 48, {canopyTravel:1}],
  ["airbrake100", 48, {airbrakeTravel:1}],
  ["gear50", 48, {gearTravel:0.5}], ["gear100", 48, {gearTravel:1}],
  ["combined", 96, {pitch:1, roll:1, yaw:1, canopyTravel:1, airbrakeTravel:1}],
  ["light", 48, {light:1}]
];

function verify(name, source, actual, expected) {
  for (const field of fields) {
    if (actual?.[field] !== expected[field])
      throw Error(name + " · " + source + " mismatch for " + field);
  }
}

// Atomic replacement changes the file inode. Reopen it when the previous
// sequence is still present. Only stale or missing files incur a retry.
async function waitFor(directory, file, minSeq, deadline, name) {
  const target = join(directory, file);
  while (performance.now() < deadline) {
    try {
      const data = JSON.parse(await readFile(target, "utf8"));
      if (Number.isSafeInteger(data?.seq) && data.seq >= minSeq) return data;
    } catch (error) {
      if (error.code !== "ENOENT" && !(error instanceof SyntaxError)) throw error;
    }
    // Retry twice per 24 Hz bench tick. Elapsed time never counts as a match.
    await poll(Math.min(1000 / 48, Math.max(0, deadline - performance.now())));
  }
  throw Error(name + " · timed out awaiting " + file + " at sequence " + minSeq);
}

export async function drive(base, directory) {
  if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(base) || new URL(base).origin !== base)
    throw Error("Expected the local bench origin");
  const samples = [];
  let id;
  async function post(packet) {
    const response = await fetch(base + "/device", {
      method:"POST", headers:{Origin:base, "Content-Type":"application/json"},
      body:JSON.stringify({id, ...packet}), redirect:"error", signal:AbortSignal.timeout(10000)
    });
    if (!response.ok) throw Error("Device " + packet.op + " failed with HTTP " + response.status);
    return response.json();
  }
  async function record(name, state, expected) {
    verify(name, "Lua", state, expected);
    const deadline = performance.now() + 10000;
    const pose = await waitFor(directory, "pose.json", (samples.at(-1)?.seq ?? 0) + 1, deadline, name);
    if (!pose.active) throw Error(name + " · relay inactive");
    verify(name, "relay", pose.state, state);
    const observed = await waitFor(directory, "observed.json", pose.seq, deadline, name);
    verify(name, "receiver", observed.state, state);
    if (!observed.metrics || typeof observed.metrics !== "object") throw Error(name + " · missing metrics");
    samples.push({name, seq:observed.seq,
      state:Object.fromEntries(fields.map(key => [key, observed.state[key]])), metrics:observed.metrics});
  }

  const opened = await post({op:"open", panel:true});
  id = opened.id;
  if (!id) throw Error("Missing device session");
  try {
    const commands = new Map(opened.catalog.map(row => [row.name, row.id]));
    for (const key of [...axes, ...toggles])
      if (!Number.isSafeInteger(commands.get(key))) throw Error("Missing command " + key);
    const switches = new Set();
    await record("neutral", opened.state, neutral);
    for (const [name, ticks, patch] of sequence) {
      const expected = {...neutral, ...patch};
      const events = axes.map(key => [commands.get(key), expected[key]]);
      for (const key of toggles) {
        const target = expected[key === "light" ? key : key + "Travel"] > 0;
        if (target === switches.has(key)) continue;
        if (target) switches.add(key);
        else switches.delete(key);
        events.push([commands.get(key), 1], [commands.get(key), 0]);
      }
      await record(name, await post({op:"step", ticks, events}), expected);
    }
    await record("reset", await post({op:"reset"}), neutral);
    return {passed:true, samples};
  } finally {
    await post({op:"close"});
  }
}
