import assert from "node:assert/strict";
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { startPreview } from "./stream.mjs";

const neutral = {
  pitch:0, roll:0, yaw:0, steer:0, throttle:0, brake:0, trim:0,
  gearTravel:0, canopyTravel:0, airbrakeTravel:0, light:0
};
const a = {...neutral, pitch:-.2, gearTravel:.5, light:1};
const b = {...neutral, throttle:.35, yaw:.1};

async function exercise(test) {
  const dir=mkdtempSync(join(tmpdir(),"tejas-stream-"));
  const target=join(dir,"pose.json");
  const read=()=>existsSync(target)?JSON.parse(readFileSync(target,"utf8")):null;
  try {await test(dir,read);}
  finally {rmSync(dir,{recursive:true,force:true});}
}

await exercise(async(dir,read)=>{
  let hooks, stops=0;
  const runner=await startPreview(dir,async(runtime,listeners)=>{
    assert.equal(runtime,undefined);
    hooks=listeners;
    return {base:"test",stop() {
      stops++;
      hooks.onClose("C");
      hooks.onState("late",a);
    }};
  });
  try {
    assert.equal(runner.base,"test");
    assert.equal(read(),null);
    assert.throws(()=>hooks.onState("bad",{pitch:1}),/Invalid preview field/);
    hooks.onState("A",a);
    hooks.onState("B",b);
    hooks.onState("observer",neutral);
    hooks.onClose("observer");
    assert.deepEqual(read(),{seq:1,active:true,state:a});
    hooks.onState("A",neutral);
    hooks.onState("A",a);
    assert.deepEqual(read(),{seq:3,active:true,state:a});
    hooks.onClose("A");
    hooks.onClose("A");
    hooks.onState("A",a);
    assert.deepEqual(read(),{seq:4,active:true,state:neutral});
    hooks.onState("B",b);
    hooks.onState("C",a);
    assert.deepEqual(read(),{seq:5,active:true,state:b});
    hooks.onClose("B");
    hooks.onState("C",a);
    assert.deepEqual(read(),{seq:7,active:true,state:a});
  } finally {runner.stop();}
  runner.stop();
  hooks.onState("D",b);
  hooks.onClose("C");
  assert.equal(stops,1);
  assert.deepEqual(read(),{seq:8,active:false,state:a});
});
await exercise(async(dir,read)=>{
  await assert.rejects(startPreview(dir,async(_,hooks)=>{
    hooks.onState("started",b);
    throw Error("Startup failed");
  }),/Startup failed/);
  assert.deepEqual(read(),{seq:2,active:false,state:b});
});
await exercise(async(dir,read)=>{
  const unused=await startPreview(dir,async()=>({base:"unused",stop(){}}));
  unused.stop();
  unused.stop();
  assert.deepEqual(read(),{seq:1,active:false,state:neutral});
});
console.log("PASS preview session ownership, neutral handoff, stale callbacks, startup failure and shutdown");

await exercise(async (dir,read)=>{
  let hooks;
  const session=await startPreview(dir,async(_,listeners)=>{
    hooks=listeners;
    return {base:"stub",stop(){}};
  },true);
  try {
    hooks.onState("owner",a,true);
    hooks.onState("shadow",b,true);
    assert.equal(hooks.studio.owns("owner"),true);
    hooks.onClose("owner");
    hooks.onState("shadow",b,false);
    assert.equal(hooks.studio.owns("shadow"),false);
    assert.deepEqual(read().state,neutral);
    hooks.onState("fresh",b,true);
    assert.equal(hooks.studio.owns("fresh"),true);
    assert.deepEqual(read().state,b);
  } finally {session.stop();}
});
console.log("PASS studio reserves pose, camera and screen ownership for one fresh tab");

if (process.argv.includes("--real")) await exercise(async(dir,read)=>{
  const {base,stop}=await startPreview(dir);
  async function post(data,status=200) {
    const res=await fetch(base+"/device",{
      method:"POST",headers:{Origin:base,"Content-Type":"application/json"},
      body:JSON.stringify(data),signal:AbortSignal.timeout(6000)
    });
    assert.equal(res.status,status);
    return res.json();
  }
  try {
    const first=await post({op:"open",panel:true});
    assert.equal(read()?.active,true,"bench server did not call onState on open");
    assert.deepEqual(read().state,neutral);
    const step={op:"step",ticks:24,events:[[3001,1],[3001,0],[3051,-.7],[3054,.5]]};
    await post({...step,id:first.id});
    const primary={...neutral,pitch:-.7,throttle:.75,gearTravel:.25};
    assert.deepEqual(read().state,primary);
    const second=await post({op:"open",panel:true});
    await post({...step,id:second.id,events:[[3053,.4]]});
    assert.deepEqual(read().state,primary);
    const before=read().seq;
    await post({id:first.id,op:"select",ids:[9125,9204]});
    assert.ok(read().seq>before);
    await post({id:first.id,op:"release"});
    assert.deepEqual(read().state,{...primary,pitch:0});
    await post({id:first.id,op:"reset"});
    assert.deepEqual(read().state,neutral);
    await post({...step,id:first.id});
    await post({id:first.id,op:"close"});
    assert.deepEqual(read().state,neutral);
    await post({...step,id:first.id},410);
    await post({id:second.id,op:"select",ids:[9202]});
    assert.deepEqual(read().state,{...neutral,yaw:.4});
    await post({id:second.id,op:"close"});
    assert.deepEqual(read().state,neutral);
  } finally {stop();stop();}
  assert.equal(read().active,false);
  console.log("PASS two loopback Lua sessions, panel selection, release, reset, transfer and shutdown");
});
