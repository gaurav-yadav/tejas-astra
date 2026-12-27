// Compare long deterministic streams from independent Lua processes.
// The digest contains rounded readbacks only, never the interpreter banner.
import {spawnSync} from "node:child_process";
import {createHash} from "node:crypto";
import assert from "node:assert/strict";
import {root} from "../testbench/channel.mjs";

const count=24*60*120;
const profile=[];
for(let n=0;n<count;n++) {
  const index=n%(24*600);
  const command=new Map([[0,"cold"],[8,"battery"],[18,"lampTest"],[48,"starter"],
    [710,"shutdown"],[720,"powerDown"],[802,"running"],[1050,"shutdown"],
    [1210,"starter"]]).get(index);
  const throttle=n<2 ? 0 : Math.round((1+Math.sin(n/121))*500)/1000;
  profile.push(n===1 ? "review 0 0" : command ? command+" 1 0" : "tick "+1/24+" "+throttle);
}
const input=profile.join("\n")+"\n";
const binaries=process.argv.length>2 ? process.argv.slice(2) : ["lua"];
const results=[];
for (const lua of binaries) {
  const args=lua.endsWith("luajit")?["-joff"]:[];
  const result=spawnSync(lua,[...args,"production/flight/studio/power-driver.lua"],{
    cwd:root,input,encoding:"utf8",timeout:120000,maxBuffer:96*1024*1024});
  if(result.error) throw result.error;
  assert.equal(result.status,0,result.stderr);
  const digest=createHash("sha256");
  const phases=Array(6).fill(0);
  let low=0,empty=0,rows=0;
  for(const line of result.stdout.trim().split("\n")) {
    const values=Object.fromEntries(line.split(" ").map(pair=>pair.split("=")));
    assert.equal(values.accepted,"1");
    assert.ok(Number(values.fuelPct)>=0 && Number(values.fuelPct)<=100);
    assert.ok(Number(values.rpmPct)>=0 && Number(values.rpmPct)<=100);
    phases[Number(values.phase)]++;
    low+=Number(values.lowFuel);
    if(!Number(values.fuelPct)) empty++;
    for(const name of Object.keys(values).sort()) digest.update(name+"="+Number(values[name]).toFixed(6)+" ");
    rows++;
  }
  assert.equal(rows,count);
  assert.ok(phases.every(n=>n>0) && low>0 && empty>0);
  const report={rows,phases,low,empty,sha256:digest.digest("hex")};
  if(results.length) assert.deepEqual(report,results[0].report);
  results.push({runtime:lua.split("/").at(-1),report});
}
console.log(JSON.stringify({passed:true,clock:"24 Hz synthetic profile, accelerated",results},null,2));
