// Record a reversible visual sweep. Each state comes from the same Lua device
// as the Mac bench. Freeze the speed-independent wheel loop for this test.
import {openChannel} from "../testbench/channel.mjs";
import { runtime } from "../testbench/serve.mjs";
import assert from "node:assert/strict";
const lua = process.argv[2] ?? runtime().name;
assert.ok(["lua", "luajit"].includes(lua), "Expected lua or luajit");
const device = openChannel(lua);
const sample=[];
try {
  const commands=await device.catalog();
  await device.catalog(true);
  const id=key=>commands.find(row=>row.name===key).id;
  let last=await device.read("reset");
  for(let i=0;i<=192;i++) {
    const t=Math.min(i,192-i);
    const events=[];
    const set=(key,value)=>events.push(id(key)+":"+value);
    const tap=key=>{set(key,1);set(key,0);};
    if(i===1 || i===97) tap("gear");
    if(i===25 || i===121) tap("canopy");
    if(i===37 || i===129) tap("airbrake");
    const wave=x=>Math.round(Math.sin(Math.PI*x)*1000)/1000;
    set("pitch",t<48?wave(t/24):0);
    set("roll",t>=48?wave((t-48)/24):0);
    set("yaw",wave(t/48));
    if(i!==0) last=await device.read("step 1 "+events.join(" "));
    sample.push({name:"frame"+String(i).padStart(3,"0"),state:last});
    assert.ok(Math.abs(last.gearTravel-t/96)<1e-8);
    for (const key of ["pitch","roll","yaw","canopyTravel","gearTravel"])
      assert.equal(last[key],sample[t].state[key]);
  }
  console.log(JSON.stringify({poses:sample}));
} finally {device.close();}
