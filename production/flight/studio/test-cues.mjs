import assert from "node:assert/strict";
import {cues} from "../testbench/web/sound.mjs";
import {views,c08Views,c09Views,c10Views} from "../testbench/web/studio.mjs";

const device={gear:0,airbrake:0,canopy:0,light:0,gearTravel:0,airbrakeTravel:0,canopyTravel:0};
const power={battery:0,starter:0,lampTest:0,rpmPct:0,lowFuel:0};
const initial={device,power};
const quiet={rpm:0,outside:false,moving:false,latch:false,click:false,warning:false};
for (const view of [...views,...c08Views,...c09Views,...c10Views]) {
  const exterior=!["Pilot","Panel","HUD","Upper panel",...c08Views,...c09Views,...c10Views].includes(view);
  for (const position of ["auto","outside","seat"]) {
    const outside=position==="outside" || (position==="auto" && exterior);
    assert.deepEqual(cues(device,power,view,position),{...quiet,outside});
  }
}

const read=(prev,d={},p={})=>cues({...device,...d},{...power,...p},"Panel","auto",prev);
for (const key of ["gear","airbrake","canopy"]) {
  const travel=key+"Travel";
  let before=initial;
  for (const input of [1,0]) {
    for (let i=0;i<=96;i++) {
      const value=input ? i/96 : 1-i/96;
      const next={...device,[travel]:value,[key]:input};
      const result=read(before,next);
      assert.deepEqual(result,{...quiet,click:i===0,moving:i>0 && i<96,latch:i===96});
      before={device:next,power};
      assert.deepEqual(read(before,next),{...quiet,moving:i>0 && i<96});
    }
  }
}
// One motion may finish while another is still under way.
const simultaneous={device:{...device,gearTravel:.5,canopyTravel:.98},power};
assert.deepEqual(read(simultaneous,{gearTravel:.55,canopyTravel:1}),{...quiet,moving:true,latch:true});
assert.deepEqual(read(initial,{light:1}),{...quiet,click:true});
for (const name of ["battery","starter","lampTest"]) assert.deepEqual(read(initial,{},{[name]:1}),{...quiet,click:true});
assert.deepEqual(read(initial,{},{fuelLamp:1}),quiet);
assert.deepEqual(read(initial,{},{lowFuel:1}),{...quiet,warning:true});
assert.deepEqual(read(undefined,{},{lowFuel:1}),quiet);
assert.deepEqual(read({device,power:{...power,lowFuel:1}},{},{lowFuel:1}),quiet);
for (let i=0;i<=1000;i++) assert.equal(read(initial,{},{rpmPct:i/10}).rpm.toFixed(3),(i/1000).toFixed(3));
console.log("PASS camera mapping for",views.length+c08Views.length+c09Views.length+c10Views.length,"views, six travel directions, repeated frames, simultaneous travel, power, switches and warning edges");
