// Rerun the Lua display transitions against an independent tick schedule.
import assert from "node:assert/strict";
import {setTimeout as sleep} from "node:timers/promises";
import {openChannel} from "./channel.mjs";
const seconds=Number(process.argv[2]??30), runtime=process.argv[3]??"lua";
assert.ok(Number.isFinite(seconds) && seconds>0 && seconds<=7200);
const lab=openChannel(runtime), start=performance.now();
let cycles=0, clicks=0, samples=0, late=0, slowest=0, last=start;
const log=status=>console.log(JSON.stringify({status,utc:new Date().toISOString(),runtime,
  seconds:Math.round((performance.now()-start)/1000),cycles,clicks,samples,late,slowest:+slowest.toFixed(3)}));
try {
  await lab.catalog(true);
  const initial=await lab.read("reset");
  const commands=new Map([[1,9301],[7,9302],[25,9001],[31,9302],[107,9204],[119,9303],[133,9302],[210,9303]]);
  log("started");
  let tick=0,due=start;
  while(performance.now()<start+seconds*1000) {
    await sleep(Math.max(0,due-performance.now()));
    due=Math.max(performance.now(),due+1000/24);
    tick++;
    const id=commands.get(tick);
    if(id) clicks++;
    const before=performance.now();
    const output=await lab.read("step 1"+(id?" "+id+":1 "+id+":0":""));
    const ms=performance.now()-before;
    slowest=Math.max(slowest,ms);
    if(ms>1000/24) late++;
    const [stage,count]=tick<7?[0,0]:tick<25?[1,tick-6]:tick<31?[0,0]:
      tick<102?[1,tick-30]:tick<119?[2,0]:tick<133?[3,tick-118]:
      tick<204?[1,tick-132]:tick<210?[2,0]:tick<257?[3,tick-209]:[0,0];
    assert.deepEqual([output.stage,output.stageTick,output.point,output.panelPower,output.hudPower],
      [stage,count,tick>=107 && tick<133?4:1,Number(stage!==0),Number(stage===2)],"tick "+tick);
    if (tick===49) assert.deepEqual(await lab.read("release"),output);
    if (tick===257) {
      cycles++;
      tick=0;
      assert.deepEqual(await lab.read(cycles%10?"reset":"reload"),initial);
    }
    samples++;
    if(performance.now()-last>=300000) {log("running");last=performance.now();}
  }
  assert.deepEqual(await lab.read("reload"),initial);
  log("passed");
} catch (e) {log("failed");throw e;}
finally {lab.close();}
