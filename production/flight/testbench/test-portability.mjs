// Round-trip complete recordings through independent Lua processes. An explicit
// seed and fixed review ticks make a failing round reproducible without Chrome.
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {setTimeout as sleep} from "node:timers/promises";
import {appendFileSync, mkdirSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {openChannel, root} from "./channel.mjs";
import {createTape} from "./web/tape.mjs";

const [from="lua",to=from,length="0"]=process.argv.slice(2);
const minutes=Number(length);
assert.ok([from,to].every(runtime=>["lua","luajit"].includes(runtime)));
assert.ok(Number.isInteger(minutes) && minutes>=0 && minutes<=180);
const cli=fileURLToPath(new URL("./replay.mjs",import.meta.url));
const start=performance.now();
let packets=0,ticks=0,comparisons=0,rounds=0;
const logFile=root+".research/phase3-replay/"+from+"-"+to+"-"+Date.now()+".jsonl";
function log(status) {
  if (!minutes) return;
  appendFileSync(logFile,JSON.stringify({status,utc:new Date().toISOString(),from,to,
    rounds,packets,ticks,comparisons,seconds:Math.round((performance.now()-start)/1000)})+"\n");
}

async function exercise(seed) {
  const device=openChannel(from);
  let x=seed;
  const next=n=>{
    x=(Math.imul(1664525,x)+1013904223)>>>0;
    return Math.floor(n*x/4294967296);
  };
  try {
    const catalog=[...await device.catalog(),...await device.catalog(true)];
    const names=new Set(catalog.map(row=>row.name));
    assert.equal(names.size,catalog.length);
    const controls=catalog.filter(row=>row.mode!=="select");
    const select=catalog.filter(row=>row.mode==="select");
    const held=new Set();
    const state=await device.read("reset");
    const rec=createTape(catalog,state).record();
    let tick=0;
    function event(row) {
      names.delete(row.name);
      if (row.mode==="axis") return [row.id,(next(2001)-1000)/1000];
      if (held.delete(row.id)) return [row.id,0];
      held.add(row.id);
      return [row.id,1];
    }
    for (let i=0;i<1200;i++) {
      let packet, line;
      if (i===1199 || (i>0 && i%43===0)) {
        packet={op:"release"};
        line="release";
        held.clear();
      } else if (i%11===1) {
        const ids=Array.from({length:i===1?32:1+next(4)},()=>{
          const row=select[next(select.length)];
          names.delete(row.name);
          return row.id;
        });
        packet={op:"select",ids};
        line="select "+ids.join(" ");
      } else {
        const events=i===0 ? catalog.map(event) :
          Array.from({length:i%101===0?96:next(7)},()=>event(controls[next(controls.length)]));
        const n=i%103===0 ? 192 : 1+next(6);
        tick+=n;
        packet={op:"step",ticks:n,events};
        line="step "+n+" "+events.map(e=>e.join(":")).join(" ");
      }
      rec.add(1000*tick/24,packet,await device.read(line));
    }
    assert.equal(names.size,0);
    const reply=spawnSync(process.execPath,[cli,"--json","--lua",to,"-"],
      {input:rec.json(),encoding:"utf8",timeout:25000});
    assert.equal(reply.status,0,"Seed "+seed+" · "+(reply.error?.message || reply.stderr || reply.stdout));
    const out=JSON.parse(reply.stdout);
    assert.equal(out.lua,to);
    assert.equal(out.passed,true);
    assert.equal(out.verified,rec.count);
    assert.equal(out.ticks,tick);
    assert.equal(out.comparisons,rec.count*Object.keys(state).length);
    packets+=rec.count;
    ticks+=tick;
    comparisons+=out.comparisons;
    rounds++;
  } finally {device.close();}
}
if (minutes) {
  mkdirSync(root+".research/phase3-replay",{recursive:true});
  console.log(logFile);
}
log("started");
for(let i=0;i<Math.max(1,minutes);i++) {
  await exercise(i+1);
  if(minutes) {
    if (i%5===0) log("running");
    await sleep(Math.max(0,(i+1)*60000-(performance.now()-start)));
  }
}
log("passed");
console.log("PASS "+from+" → "+to+" · "+rounds+" rounds, "+packets+" packets, "+ticks+" ticks, "+comparisons+" comparisons");
