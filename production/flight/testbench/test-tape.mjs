import assert from "node:assert/strict";
import { createTape,limits } from "./web/tape.mjs";

const catalog=[
  {id:3,name:"gear",mode:"toggle",label:"Private label"},
  {id:15,mode:"hold"},{id:444,mode:"axis"},{id:570,mode:"select"},
  ...[9301,9302,9303].map(id=>({id,mode:"press"}))
];
const initial={rpmPct:65,throttle:0,nose:"down",brightness:.65};
const api=createTape(catalog,initial);
const reset={...initial};
const step={op:"step",ticks:1,events:[[3,1],[3,0],[444,-.5],[570,1],[570,0]]};
const select={op:"select",ids:[570,570]};
const release={op:"release"};
const state={...initial,throttle:.25,nose:"transit"};
const rec=api.record();
assert.throws(()=>rec.json(),/No device packets/);
assert.equal(rec.add(0,step,state),1);
const snapshot=rec.json();
assert.equal(rec.bytes,new TextEncoder().encode(snapshot).byteLength);
step.events[0][1]=0;
state.nose="up";
assert.equal(rec.json(),snapshot);
assert.equal(rec.add(2.7,select,state),2);
assert.equal(rec.add(2.8,release,state),3);
rec.add(4,{op:"step",ticks:2,events:[[9301,1],[9301,0],[9302,1],[9302,0],[9303,1],[9303,0]]},reset);
assert.equal(rec.durationMs,4);
const text=rec.json();
assert.equal(rec.bytes,new TextEncoder().encode(text).byteLength);
assert.ok(!text.includes("Private label"));
const doc=JSON.parse(text);
const clip=api.parse(text);
assert.deepEqual(api.parse(JSON.stringify(doc,null,2)),clip);
assert.deepEqual(createTape(catalog.toReversed(),{...initial}).parse(text),clip);
assert.equal(clip.durationMs,4);
assert.deepEqual(clip.frames.map(f=>f.at),[0,3,3,4]);
assert.equal(clip.frames[0].packet.events[0][1],1);
assert.deepEqual(clip.frames[1].packet,select);
assert.deepEqual(clip.frames[2].packet,release);
assert.equal(api.verifyReset(initial),true);
assert.equal(api.verifyReset({...initial,rpmPct:65+1e-8}),true);
assert.throws(()=>api.verifyReset(state),/Reset/);
assert.equal(api.verify(clip.frames[1],{...state,throttle:.25+9e-10}),true);
assert.throws(()=>api.verify(clip.frames[1],{...state,throttle:.25+2e-9}),/throttle/);
assert.throws(()=>api.verify(clip.frames[1],{...state,nose:"transit"}),/nose/);
assert.throws(()=>api.verify(clip.frames[1],{...state,sessionId:"no"}),/fields/);
assert.throws(()=>api.verify(clip.frames[1],{...state,throttle:NaN}),/throttle/);
assert.throws(()=>clip.frames.pop(),TypeError);
assert.throws(()=>clip.frames[0].packet.events[0][1]=0,TypeError);
assert.throws(()=>clip.frames[1].packet.ids.push(570),TypeError);
assert.throws(()=>clip.frames[1].values[0]=0,TypeError);

function reject(edit) {
  const bad=JSON.parse(text);
  edit(bad);
  assert.throws(()=>api.parse(JSON.stringify(bad)));
}
const invalid=[
  null,0,[],{}, {op:"open"},{op:"close"},{op:"reset"},{op:"reload"},
  {op:"release",id:42},{op:"release",events:[]},{op:"select",ids:[]},
  {op:"select",ids:[3]},{op:"select",ids:[570,999999]},
  {op:"select",ids:[570],ticks:1},{op:"select",ids:new Array(33).fill(570)},
  {op:"step",ticks:0,events:[]},{op:"step",ticks:193,events:[]},
  {op:"step",ticks:1.5,events:[]},{op:"step",events:[]},
  {op:"step",ticks:1,events:new Array(97).fill([3,0])},
  ...[null,[],[444],[444,1,0],[3,.5],[15,-1],[9301,-1],[570,.2],
    [444,1.01],[444,"0"],[444,false],[444,null],["3",1],[999999,1]]
    .map(bad=>({op:"step",ticks:1,events:[[3,1],bad]}))
];
for(const bad of invalid) {
  reject(d=>d.frames.at(-1).packet=bad);
  assert.throws(()=>rec.add(10,bad,reset));
}
assert.throws(()=>rec.add(10,{op:"step",ticks:1,events:[[444,Infinity]]},reset));
assert.throws(()=>rec.add(10,release,{...reset,nose:"missing"}));
assert.throws(()=>rec.add(10,release,{...reset,id:0}));
assert.throws(()=>rec.add(10,release,{...reset,brightness:Infinity}));
for(const ms of [-1,3,"4",Infinity,600001]) assert.throws(()=>rec.add(ms,release,reset));
assert.equal(rec.json(),text);
assert.equal(rec.count,4);
assert.equal(rec.durationMs,4);

reject(d=>d.session="abc");
reject(d=>d.version="next");
reject(d=>d.commands.push([555,"press","injected"]));
reject(d=>d.commands[0][2]="renamed");
reject(d=>d.fields.reverse());
reject(d=>d.reset[0]=1);
reject(d=>d.frames=[]);
reject(d=>d.frames[3].note="UI state");
reject(d=>d.frames[3].values.pop());
reject(d=>d.frames[3].values[0]=false);
reject(d=>d.frames[3].values[d.fields.indexOf("nose")]="other");
reject(d=>d.frames[3].values[d.fields.indexOf("nose")]=1);
for(const at of [-1,0,3.1,"4",null,600001]) reject(d=>d.frames[3].at=at);
for(const input of [null,{}, "","null","[]","...", text.replace('"op":"step"','"op":"reset","op":"step"'),
  text.replace('"frames":','"frames":[],"frames":'), text.replace('"reset":[0.65','"reset":[1e999'),
  text.replace('"version":','"__proto__":{},"version":')])
  assert.throws(()=>api.parse(input));
assert.deepEqual(api.parse(text),clip);
assert.throws(()=>createTape([...catalog,catalog[0]],initial));
assert.throws(()=>createTape(catalog,{...initial,nose:"invalid"}));
assert.throws(()=>createTape(catalog,{...initial,other:NaN}));

// Packet, duration and encoded byte budgets are independent. Rejection must
// leave the previous recording available and unchanged.
const small=createTape(catalog,{v:0});
const ceiling=small.record();
ceiling.add(0,{op:"step",ticks:192,events:new Array(96).fill([444,1])},{v:0});
ceiling.add(0,{op:"select",ids:new Array(32).fill(570)},{v:0});
for(let i=2;i<limits.packets;i++) ceiling.add(limits.durationMs,release,{v:0});
assert.equal(small.parse(ceiling.json()).frames.length,limits.packets);
assert.throws(()=>ceiling.add(limits.durationMs,release,{v:0}),/packet limit/);
const many=JSON.parse(ceiling.json());
many.frames.push(many.frames.at(-1));
assert.throws(()=>small.parse(JSON.stringify(many)),/packet count/);
const heavy=small.record();
const biggest={op:"step",ticks:1,events:new Array(96).fill([444,.12345678912345678])};
assert.throws(()=>{while(true) heavy.add(1,biggest,{v:1});},/size limit/);
assert.ok(heavy.bytes<=limits.bytes);
assert.equal(heavy.bytes,heavy.json().length);
assert.throws(()=>small.parse(" ".repeat(limits.bytes+1)),/size/);
assert.throws(()=>small.parse("é".repeat(limits.bytes/2+1)),/size/);
console.log("PASS replay round trip, reset and output comparison, packet validation, immutable capture and hard limits");
