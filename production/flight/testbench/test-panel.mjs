import assert from "node:assert/strict";
import {openChannel} from "./channel.mjs";
const lab = openChannel(process.argv[2]), plain = openChannel(process.argv[2]);
try {
  const base = await lab.catalog();
  const extra = await lab.catalog(true);
  assert.equal(base.length, 24);
  assert.equal(extra.length, 7);
  assert.equal(new Set(base.concat(extra).map(r=>r.id)).size,31);
  const clean = await plain.read("reset");
  assert.equal(clean.brightness,undefined);
  await assert.rejects(plain.read("step 1 9001:1"),/error event/);
  const initial = await lab.read("reset");
  assert.equal(initial.panelPower,1);
  assert.equal(initial.brightness,.9);
  assert.equal(initial.lampTest,0);
  assert.equal(initial.iasKt,120);
  for (const line of ["step 1 3001:1 9002:.5","step 1 9001:1 9999:0","step 1 9052:1.001","step 1 9053:nan"]) {
    await assert.rejects(lab.read(line),/error event/);
    assert.deepEqual(await lab.read("step 1"), initial);
  }
  for (let i = -16; i <= 16; i++) {
    const value = i/16;
    const s = await lab.read("step 1 " + [3051,3052,3053,3054,9051,9052,9053].map(id => id+":"+value).join(" "));
    for (const k of ["brightness","flood","hudLevel"]) assert.equal(s[k],(1+value)/2);
    assert.equal(s.pitchDeg,15*value);
    assert.equal(s.bankDeg,45*value);
    assert.equal(s.headingDeg,(348+60*value)%360);
    assert.equal(s.altFt,3200+800*value);
    assert.equal(s.verticalSpeedFpm,1800*value);
    assert.equal(s.iasKt,220+100*value);
    assert.equal(s.rpmPct,77.5+22.5*value);
  }
  const off = await lab.read("step 9 9001:1 9001:1 9002:1 9003:1 9004:1");
  assert.deepEqual([off.panelPower,off.night,off.hudPower,off.lampTest],[0,1,0,1]);
  const relaxed=await lab.read("release");
  assert.deepEqual([relaxed.panelPower,relaxed.night,relaxed.hudPower,relaxed.lampTest],[0,1,0,0]);
  assert.equal(relaxed.bankDeg,0);
  assert.equal(relaxed.iasKt,320);
  assert.equal((await lab.read("step 1 9001:1")).panelPower,1);
  assert.deepEqual(await plain.read("step 1"),clean);
  assert.deepEqual(await lab.read("reload"),initial);
  console.log("33 display sweeps, switches, focus loss, protocol isolation and reset passed");
} finally {
  lab.close();
  plain.close();
}
