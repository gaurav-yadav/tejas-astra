import assert from "node:assert/strict";
import {assignments,calibrated,changes,decodeProfile,defaults,encodeProfile,validateTune} from "./web/controller.mjs";

const rows = [
  {id:3001,name:"gear",mode:"toggle",label:"Landing gear"},
  {id:3002,name:"canopy",mode:"toggle",label:"Canopy"},
  {id:3051,name:"pitch",mode:"axis",label:"Pitch"},
  {id:3054,name:"throttle",mode:"axis",label:"Throttle"},
  {id:3056,name:"wheelBrake",mode:"axis",label:"Wheel brakes"}
];
const pad = {axes:[0.625,-0.75],buttons:[{pressed:true},{pressed:false}]};
const neutral = defaults();
const signed = {...neutral,min:-0.6,centre:0.2,max:0.8,deadzone:0.1};
const idle = {...neutral,min:-0.5,max:0.5,flip:true,deadzone:0.2};
for (const single of [true,false]) {
  for (let i=-1000;i<=1000;i++) {
    assert.equal(calibrated(i/1000,neutral,single),i/1000);
    assert.equal(calibrated(i/1000,{...neutral,flip:true},single),(-i||0)/1000);
  }
}
assert.equal(calibrated(-0.6,signed,false),-1);
assert.equal(calibrated(0.11,signed,false),-0.014);
assert.equal(calibrated(0.12,signed,false),0);
assert.equal(calibrated(0.26,signed,false),0);
assert.equal(calibrated(0.53,signed,false),0.5);
assert.equal(calibrated(0.8,signed,false),1);
assert.equal(calibrated(-1,idle,true),1);
assert.equal(calibrated(-0.1,idle,true),0);
assert.equal(calibrated(0.3,idle,true),-1);
assert.equal(calibrated(0.5,idle,true),-1);
assert.equal(calibrated(0.8,idle,true),-1);
for (const invalid of [{centre:1},{centre:-1},{min:1},{max:1.01},{deadzone:-.1},
  {deadzone:.51},{flip:1},{max:NaN},{centre:Infinity},{deadzone:"0"},{unknown:2}])
  assert.throws(()=>validateTune({...neutral,...invalid},false));
assert.throws(()=>validateTune({...neutral,centre:.1},true));
assert.throws(()=>calibrated(NaN,signed,false));

const entries = [{id:3001,index:0},{id:3051,index:0,tune:signed},{id:3054,index:1,tune:idle}];
const encoded = encodeProfile(entries,rows,pad);
const mapping = assignments(entries,rows,pad);
assert.deepEqual(decodeProfile(encoded,rows,pad),mapping);
assert.equal(mapping[1].single,false);
assert.equal(mapping[2].single,true);
assert.equal(assignments([{...entries[2],id:3056}],rows,pad)[0].single,true);
const held = changes(mapping,pad,new Map());
assert.deepEqual(held.events,[[3051,0.676],[3054,1]]);
assert.deepEqual(changes(mapping,pad,held.next).events,[]);
pad.buttons[0].pressed=false;
const released = changes(mapping,pad,held.next);
assert.deepEqual(released.events,[[3001,0]]);
pad.buttons[0].pressed=true;
assert.deepEqual(changes(mapping,pad,released.next).events,[[3001,1]]);
assert.throws(()=>changes(mapping,{axes:[0],buttons:pad.buttons},held.next));
assert.throws(()=>changes(mapping,{axes:[0,0],buttons:[]},held.next));
assert.deepEqual(changes([{id:3051,index:0,axis:true,invert:true}],pad,new Map()).events,[[3051,-0.625]]);

const profile = JSON.parse(encoded);
for (const malformed of ["","null","{","[]","x".repeat(17000),JSON.stringify({...profile,version:2}),
  JSON.stringify({...profile,format:"no"}),JSON.stringify({...profile,buttons:3}),
  JSON.stringify({...profile,axes:3})])
  assert.throws(()=>decodeProfile(malformed,rows,pad));
for (const bad of [[],[null],[{}],[entries[0],entries[0]],[entries[1],{...entries[2],index:0}],
  [entries[0],{id:3002,index:0}],[{id:3001,index:"1"}],[{id:3001,index:-1}],
  [{id:3001,index:0.1}],[{id:3001,index:2}],[{id:9,index:0}],[{...entries[0],tune:neutral}],
  [{id:3051,index:0}],[{...entries[1],tune:{...signed,centre:1}}]])
  assert.throws(()=>decodeProfile(JSON.stringify({...profile,entries:bad}),rows,pad));
assert.throws(()=>assignments([entries[0],{id:3002,index:0}],rows,pad),/two assignments/);
assert.deepEqual(decodeProfile(encoded,rows,pad),mapping);
console.log("PASS signed and idle calibration, dead zones, flip, malformed profiles, conflicts, held buttons and missing inputs");
