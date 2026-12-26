import assert from "node:assert/strict";
import {plates,project,heading,sample,digit} from "./web/instruments.mjs";
import "../cockpit/instruments/samples.js";

for (const corners of Object.values(plates)) {
  for (const width of [290,576,940,1552]) {
    const m=project(corners,width);
    assert.equal(m.length,16);
    assert.ok(m.every(Number.isFinite));
    for (const [i,[x,y]] of [[0,0],[768,0],[768,768],[0,768]].entries()) {
      const p=m[3]*x+m[7]*y+m[15];
      const cx=(m[0]*x+m[4]*y+m[12])/p, cy=(m[1]*x+m[5]*y+m[13])/p;
      assert.ok(Math.abs(cx-corners[i][0]*width/1552)<1e-6);
      assert.ok(Math.abs(cy-corners[i][1]*width/1552)<1e-6);
    }
  }
}
const state={iasKt:200,headingDeg:359.95,nose:"transit",right:"down",left:"up",gear:1};
assert.equal(heading(state.headingDeg),"000°");
assert.equal(heading(null),"—");
assert.equal(digit(0),"0");
assert.equal(digit(null),"—");
assert.equal(sample(state,0,"manual").iasKt,200);
assert.equal(sample(state,0,"manual").gear.nose,"transit");
assert.deepEqual(sample(state,0,"lost"),TejasSamples.preset("lost"));
assert.equal(sample(state,0,"partial").gear.right,null);
assert.equal(sample(state,0,"partial").gear.left,"up");
assert.equal(sample(state,0,"zero").iasKt,0);
for(let frame=1;frame<=673;frame++) {
  const fixture=TejasSamples.frame(frame);
  assert.deepEqual(sample({...state,...fixture.gear},frame,"lost"),fixture);
}
console.log("H01 projection at four widths, display masks, rounding and all 673 frame sources passed");

import {hudModel} from "./web/hud.mjs";
const lost=hudModel(TejasSamples.preset("lost"));
assert.deepEqual(lost.tape,[]);
assert.deepEqual(lost.steps,[]);
assert.equal(lost.vsi,"—");
assert.equal(lost.hdg,"—");
assert.equal(hudModel(TejasSamples.preset("partial")).vsi,"—");
const zero=hudModel(TejasSamples.preset("zero"));
assert.equal(zero.hdg,"000°");
assert.equal(zero.vsi,"0");
assert.equal(zero.steps.find(s=>s.n===0).y,0);
assert.equal(zero.tape.find(t=>t.x===384).label,"000");
for (let i=0;i<3600;i++) {
  const hdg=i/10;
  const {tape,rotation,steps}=hudModel({headingDeg:hdg,pitchDeg:10,bankDeg:30});
  assert.ok(tape.length>=7 && tape.length<=8);
  assert.ok(tape.every(t=>t.x>=150 && t.x<=618 && Number(t.label)<360));
  assert.equal(steps.find(s=>s.n===0).y,140);
  assert.equal(steps.find(s=>s.n===10).y,0);
  assert.ok(Math.abs(rotation+Math.PI/6)<1e-8);
}
assert.equal(hudModel({headingDeg:359}).tape.find(t=>t.label==="000").x,397);
assert.equal(hudModel({headingDeg:1}).tape.find(t=>t.label==="000").x,371);
console.log("3,600 HUD headings, wrap, roll, pitch, zero and missing-data cases passed");
import {points,advance} from "./web/instruments.mjs";
assert.equal(points.length,5);
for (let i=0;i<points.length;i++) {
  assert.equal(advance(i,5),i);
  assert.equal(advance(i,-1),(i+4)%5);
  assert.equal(advance(i,1),(i+1)%5);
}
console.log("All five fictional test point selections wrap in both directions");
import {annunciator,missing} from "./web/lamps.mjs";
const panel=annunciator();
const power={panelPower:1,brightness:1,hudPower:1,hudLevel:1,canopyTravel:0,airbrakeTravel:0};
const status=(key,override={})=>panel.evaluate({...power,...override},TejasSamples.preset(key));
assert.deepEqual(missing(TejasSamples.preset("zero")),[]);
assert.deepEqual(missing(TejasSamples.preset("partial")),["verticalSpeedFpm","fuelKg","right"]);
assert.equal(status("zero").warning,false);
assert.equal(status("partial").canAck,true);
assert.equal(status("partial").indicators[2][0],"Gear moving · 1 unknown");
assert.equal(status("lost").indicators[2][0],"Gear —");
assert.equal(status("partial").canAck,true);
panel.acknowledge();
assert.equal(status("partial").noted,true);
assert.equal(status("partial").warning,false);
assert.equal(status("lost").canAck,true);
panel.acknowledge();
assert.equal(status("lost").canAck,false);
assert.equal(status("lost",{lampTest:1}).warning,true);
assert.equal(status("lost").warning,false);
assert.equal(status("restored").noted,false);
assert.equal(status("lost").warning,true);
panel.acknowledge();
assert.equal(status("lost",{panelPower:0,lampTest:1}).warning,false);
assert.equal(status("lost").canAck,true);
assert.equal(status("zero",{brightness:0}).indicators[0][0],"Displays dimmed");
assert.equal(status("zero",{hudPower:0}).indicators[0][0],"HUD off");
for (const [name,tone] of status("zero",{lampTest:1}).indicators)
  assert.notEqual(tone,"off",name);
console.log("Indication checks passed for partial and full data loss, acknowledgement, power and lamp test");
