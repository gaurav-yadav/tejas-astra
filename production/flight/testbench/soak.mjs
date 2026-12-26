// Exercise a persistent Lua device with repeatable 24 Hz input, loss of focus,
// reset and periodic cold reload. No browser or simulator required.
import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { openChannel } from "./channel.mjs";
import "../cockpit/instruments/samples.js";

const seconds = Number(process.argv[2] ?? 30);
assert.ok(Number.isFinite(seconds) && seconds >= 1 && seconds <= 7200);
const session = openChannel(process.argv[3] ?? "lua");
const panel = process.argv.includes("--panel");
const start = performance.now();
const deadline = start + 1000 * seconds;
const fps = 24;
let frame = 0, cycles = 0, reloads = 0, requests = 0, checks = 0;
let minHeap = Infinity, maxHeap = 0, worstMs = 0, totalMs = 0, late = 0;
let lastLog = start;
const log = (status) => console.log(JSON.stringify({
  status, panel, runtime: process.argv[3] ?? "lua", utc: new Date().toISOString(), elapsedSeconds: +((performance.now() - start) / 1000).toFixed(2),
  frame, cycles, reloads, requests, checks, late, worstMs: +worstMs.toFixed(2),
  meanMs: +(totalMs / requests).toFixed(3), minHeapKiB: Math.round(minHeap), maxHeapKiB: Math.round(maxHeap)
}));
function verify(actual, expected) {
  for (const [key, value] of Object.entries(expected)) {
    assert.equal(actual[key], value, "cycle " + cycles + " frame " + frame + " " + key +
      " expected " + value + ", got " + actual[key]);
    checks++;
  }
}
async function read(line) {
  const before = performance.now();
  const result = await session.read(line);
  const duration = performance.now() - before;
  worstMs = Math.max(worstMs, duration);
  totalMs += duration;
  if (duration > 1000 / fps) late++;
  requests++;
  return result;
}
async function heap() {
  const k = Number(await session.request("heap"));
  assert.ok(Number.isFinite(k) && k > 0 && k < 1024, "unexpected Lua heap after collection");
  minHeap = Math.min(minHeap, k);
  maxHeap = Math.max(maxHeap, k);
}
try {
  if (panel) await session.catalog(true);
  const initial = await read("reset");
  verify(initial, { nose: "down", left: "down", right: "down", canopyTravel: 0, airbrakeTravel: 0 });
  await heap();
  log("started");
  let due = start;
  while (performance.now() < deadline) {
    // Avoid running a burst of catch-up frames if the host sleeps.
    if (due > performance.now()) await sleep(Math.min(deadline, due) - performance.now());
    if (performance.now() >= deadline) break;
    due = Math.max(due + 1000 / fps, performance.now());
    frame++;
    const axis = ((frame + cycles) % 17 - 8) / 8;
    // 96 steps to stow, then reverse for 96. Simultaneous independent controls.
    let line = "step 1 3052:" + axis;
    if (frame === 1 || frame === 97) line += " 3001:1 3001:0";
    if (frame === 1 || frame === 49) line += " 3002:1 3002:0";
    if (frame === 97 || frame === 121) line += " 3003:1 3003:0";
    if (frame === 155) line += " 3005:1";
    if (panel) {
      line += " 3051:" + (-axis) + " 3054:" + axis + " 9051:" + axis;
      if (frame === 72 || frame === 101) line += " 9001:1 9001:0";
      if (frame === 9 || frame === 151) line += " 9002:1 9002:0";
      if (frame === 155) line += " 9004:1";
    }
    const data = await read(line);
    if (panel) verify(data, {
      brightness:(axis+1)/2, panelPower:Number(frame < 72 || frame >= 101),
      night:Number(frame >= 9 && frame < 151), lampTest:Number(frame >= 155 && frame <= 170),
      iasKt:220 + 100 * axis, rpmPct:77.5 + 22.5 * axis, altFt:3200 - 800 * axis,
      bankDeg:45 * axis, pitchDeg:-15 * axis || 0, verticalSpeedFpm:-1800 * axis || 0
    });
    const sample = globalThis.TejasSamples.frame(frame <= 96 ? 241 + frame : 469 + frame - 96);
    verify(data, { ...sample.gear, roll: axis, brake: frame >= 155 && frame <= 170 ? 1 : 0 });
    if (frame === 48) verify(data, { canopyTravel: 1, gearTravel: .5 });
    if (frame === 96) verify(data, { canopyTravel: 0, gearTravel: 1 });
    if (frame === 120) verify(data, { airbrakeTravel: 1 });
    if (frame === 152) verify(data, { airbrakeTravel: 0 });
    if (frame === 170) {
      const released = await read("release");
      verify(released, { brake: 0, roll: 0, gear: 0 });
      if (panel) verify(released, { lampTest:0, bankDeg:0, pitchDeg:0, brightness:(axis+1)/2 });
    }
    if (frame === 192) {
      verify(data, { gearTravel: 0, frontDoor: 1, frontLeaf: 0, mainLeaf: 0 });
      cycles++;
      frame = 0;
      const cold = cycles % 10 === 0;
      if (cold) reloads++;
      verify(await read(cold ? "reload" : "reset"), initial);
      await heap();
    }
    if (performance.now() - lastLog >= 300000) {
      lastLog = performance.now();
      log("running");
    }
  }
  verify(await read("reset"), initial);
  await heap();
  log("passed");
} catch (error) {
  log("failed");
  throw error;
} finally {
  session.close();
}
