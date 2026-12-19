"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

require("./samples.js");
const { frame, preset } = globalThis.TejasSamples;
const numericFields = [
  "iasKt", "verticalSpeedFpm", "pitchDeg", "bankDeg", "altFt",
  "headingDeg", "rpmPct", "fuelKg"
];
const legs = ["nose", "left", "right"];
const gearValues = [null, "up", "down", "transit"];
const presetIds = ["level", "climb", "descent", "zero", "lost", "restored", "partial", "approach"];

function checkSample(sample, allowMissing) {
  assert.deepEqual(Object.keys(sample).sort(), [...numericFields, "gear"].sort());
  assert.ok(Object.isFrozen(sample));
  assert.ok(Object.isFrozen(sample.gear));
  assert.deepEqual(Object.keys(sample.gear).sort(), [...legs].sort());
  for (const field of numericFields) {
    const value = sample[field];
    assert.ok(Number.isFinite(value) || (allowMissing && value === null), field);
  }
  for (const field of ["iasKt", "rpmPct", "fuelKg"]) {
    if (sample[field] !== null) assert.ok(sample[field] >= 0, field);
  }
  if (sample.headingDeg !== null) {
    assert.ok(sample.headingDeg >= 0 && sample.headingDeg < 360);
  }
  for (const value of Object.values(sample.gear)) {
    assert.ok(gearValues.includes(value));
    if (!allowMissing) assert.notEqual(value, null);
  }
}

test("plain script exposes the same frozen API in browser and Node", () => {
  const source = readFileSync(path.join(__dirname, "samples.js"), "utf8");
  const browser = vm.createContext({});
  vm.runInContext("window = globalThis;", browser);
  vm.runInContext(source, browser);
  assert.ok(Object.isFrozen(globalThis.TejasSamples));
  assert.equal(typeof browser.window.TejasSamples.frame, "function");
  assert.equal(typeof browser.window.TejasSamples.preset, "function");
  assert.equal(browser.window.TejasSamples.frame(217).iasKt, frame(217).iasKt);
  assert.equal(browser.window.TejasSamples.preset("lost").gear.nose, null);
});

test("whole timeline and all presets match the exact frozen sample schema", () => {
  for (let f = 1; f <= 673; f++) {
    checkSample(frame(f), false);
  }
  for (const id of presetIds) {
    checkSample(preset(id), true);
  }
  assert.throws(() => { frame(1).gear.nose = "up"; }, TypeError);
  assert.throws(() => { preset("level").iasKt = 999; }, TypeError);
  assert.equal(preset("level").iasKt, 245);
});

test("frame clamps numeric values, supports subframes and rejects invalid input", () => {
  assert.deepEqual(frame(-100), frame(1));
  assert.deepEqual(frame(-Infinity), frame(1));
  assert.deepEqual(frame(1000), frame(673));
  assert.deepEqual(frame(Infinity), frame(673));
  assert.equal(frame(157).iasKt, 9);
  assert.ok(frame(157.5).iasKt > frame(157).iasKt);
  assert.ok(frame(157.5).iasKt < frame(158).iasKt);
  assert.throws(() => frame(NaN), TypeError);
  assert.throws(() => frame(undefined), TypeError);
  assert.throws(() => frame("25"), TypeError);
});

test("presets preserve the previous IAS/VSI fixtures and explicit per-field loss", () => {
  for (const [id, ias, vsi] of [
    ["level", 245, 0], ["climb", 286, 1500], ["descent", 312, -1000],
    ["zero", 0, 0], ["lost", null, null], ["restored", 268, 500]
  ]) {
    assert.equal(preset(id).iasKt, ias);
    assert.equal(preset(id).verticalSpeedFpm, vsi);
  }
  for (const field of numericFields) {
    assert.equal(preset("zero")[field], 0);
    assert.equal(preset("lost")[field], null);
    assert.ok(Number.isFinite(preset("restored")[field]));
  }
  assert.deepEqual(preset("lost").gear, { nose: null, left: null, right: null });
  assert.deepEqual(preset("partial").gear, { nose: "down", left: "transit", right: null });
  assert.equal(preset("partial").headingDeg, 0);
  assert.equal(preset("partial").verticalSpeedFpm, null);
  assert.equal(preset("partial").fuelKg, null);
  assert.ok(preset("partial").iasKt > 0);
  assert.ok(preset("approach").verticalSpeedFpm < 0);
  assert.deepEqual(preset("approach").gear, { nose: "down", left: "down", right: "down" });
  assert.throws(() => preset("unknown"), RangeError);
  assert.throws(() => preset("constructor"), RangeError);
});

test("montage has idle, taxi, lift, climb, descent, settle and parked readings", () => {
  const parked = frame(1);
  for (const f of [25, 73, 97, 145]) {
    assert.equal(frame(f).iasKt, 0);
    assert.equal(frame(f).verticalSpeedFpm, 0);
    assert.equal(frame(f).rpmPct, parked.rpmPct);
    assert.equal(frame(f).altFt, parked.altFt);
  }
  assert.ok(frame(169).iasKt > 0);
  assert.ok(frame(169).iasKt < frame(193).iasKt);
  assert.ok(frame(217).iasKt > frame(193).iasKt);
  assert.ok(frame(217).pitchDeg > 0);
  assert.ok(frame(217).verticalSpeedFpm > 0);
  assert.ok(frame(217).altFt > parked.altFt);
  assert.ok(frame(373).bankDeg > 0);
  assert.ok(frame(373).verticalSpeedFpm > 0);
  assert.equal(frame(397).verticalSpeedFpm, 0);
  assert.ok(frame(421).verticalSpeedFpm < 0);
  assert.ok(frame(421).pitchDeg < 0);
  assert.ok(frame(421).altFt < frame(397).altFt);
  assert.ok(frame(565).iasKt < frame(445).iasKt);
  assert.equal(frame(601).altFt, parked.altFt);
  assert.equal(frame(601).verticalSpeedFpm, 0);
  assert.ok(frame(625).iasKt < frame(601).iasKt);
  assert.equal(frame(657).iasKt, 0);
  assert.equal(frame(673).iasKt, 0);
  assert.equal(frame(673).rpmPct, parked.rpmPct);
  assert.equal(frame(673).altFt, parked.altFt);
  assert.ok(frame(673).fuelKg < parked.fuelKg);

  for (let f = 2; f <= 673; f++) {
    assert.ok(frame(f).fuelKg <= frame(f - 1).fuelKg, "fuel at " + f);
  }
  for (let f = 206; f <= 397; f++) {
    assert.ok(frame(f).altFt >= frame(f - 1).altFt, "climb at " + f);
  }
  for (let f = 398; f <= 601; f++) {
    assert.ok(frame(f).altFt <= frame(f - 1).altFt, "descent at " + f);
  }
});

test("heading increases clockwise through north without a long reverse turn", () => {
  assert.equal(frame(349).headingDeg, 348);
  assert.equal(frame(397).headingDeg, 359);
  assert.equal(frame(421).headingDeg, 6);
  assert.equal(frame(445).headingDeg, 10);
  let wraps = 0;
  let previous = frame(349).headingDeg;
  for (let f = 349.25; f <= 445; f += 0.25) {
    const heading = frame(f).headingDeg;
    const step = (heading - previous + 360) % 360;
    assert.ok(heading >= 0 && heading < 360);
    assert.ok(step < 0.25, "heading step at " + f);
    if (heading < previous) wraps++;
    previous = heading;
  }
  assert.equal(wraps, 1);
});

test("leg poses follow recorded support endpoints and symmetric return timing", () => {
  for (const [f, nose, main] of [
    [1, "down", "down"], [241, "down", "down"],
    [250, "down", "down"], [251, "down", "transit"],
    [264, "down", "transit"], [265, "transit", "transit"],
    [289, "transit", "transit"], [313, "transit", "transit"],
    [314, "transit", "up"], [316, "up", "up"],
    [337, "up", "up"], [469, "up", "up"],
    [490, "up", "up"], [491, "transit", "up"],
    [492, "transit", "up"], [493, "transit", "transit"],
    [517, "transit", "transit"], [541, "transit", "transit"],
    [542, "down", "transit"], [555, "down", "transit"],
    [556, "down", "down"], [565, "down", "down"],
    [601, "down", "down"], [673, "down", "down"]
  ]) {
    assert.deepEqual(frame(f).gear, { nose, left: main, right: main }, "frame " + f);
  }
  for (let f = 241; f <= 337; f += 0.5) {
    assert.deepEqual(frame(f).gear, frame(806 - f).gear, "mirrored frame " + f);
  }
});
