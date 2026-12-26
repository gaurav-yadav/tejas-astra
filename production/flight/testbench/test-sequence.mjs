// Offline display transitions. No aircraft procedure or elapsed engine time is implied.
import assert from "node:assert/strict";
import {openChannel} from "./channel.mjs";
const lab=openChannel(process.argv[2]);
try {
  const controls=await lab.catalog(true);
  const names=Object.fromEntries(controls.map(row=>[row.name,row.id]));
  const press=(name,ticks=1)=>lab.read("step "+ticks+" "+names[name]+":1 "+names[name]+":0");
  const ready=await lab.read("reset");
  const expect=(s,stage,count,power)=>{
    assert.deepEqual([s.stage,s.stageTick,s.panelPower],[stage,count,power]);
  };
  expect(ready,2,0,1);
  const cold=await press("cold");
  expect(cold,0,0,0);
  assert.equal(cold.hudPower,0);
  assert.deepEqual(await lab.read("step 192"),cold);
  expect(await press("start"),1,1,1);
  for(let t=2;t<=71;t++) {
    const row=await lab.read("step 1");
    expect(row,1,t,1);
    assert.equal(row.hudPower,0);
    if(t===19) assert.deepEqual(await lab.read("release"),row);
  }
  assert.deepEqual(await lab.read("step 1"),ready);
  expect(await press("shutdown"),3,1,1);
  for(let t=2;t<=47;t++) expect(await lab.read("step 1"),3,t,1);
  assert.deepEqual(await lab.read("step 1"),cold);
  for(const n of [1,17,70,71]) {
    expect(await press("start",n),1,n,1);
    expect(await press("panelPower"),0,0,0);
    assert.deepEqual(await lab.read("step 120"),cold);
  }
  assert.deepEqual(await press("start",192),ready);
  expect(await press("shutdown",30),3,30,1);
  expect(await press("start",16),1,16,1);
  expect(await press("shutdown",48),0,0,0);
  expect(await press("start",14),1,14,1);
  assert.deepEqual(await lab.read("reload"),ready);
  // A blackout in the regular preview retains page selections and test controls.
  const selected=await lab.read("step 1 9204:1 9204:0 3054:.5");
  await press("panelPower");
  assert.deepEqual(await press("panelPower"),selected);
  await press("cold");
  const booted=await press("start",72);
  assert.equal(booted.point,1);
  assert.equal(booted.throttle,.75);
  assert.deepEqual(await lab.read("reset"),ready);
  console.log("PASS 72 start and 48 shutdown ticks, interruptions, restart, selection reset and preserved controls");
} finally {lab.close();}
