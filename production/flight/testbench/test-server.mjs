import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { start } from "./serve.mjs";
const { base, stop } = await start();
const url = base + "/device";
const headers = { Origin: base, "Content-Type": "application/json" };
const post = async (data, status = 200) => {
  const res = await fetch(url, { method: "POST", headers, body: JSON.stringify(data) });
  assert.equal(res.status, status, JSON.stringify(data));
  return res.json();
};
try {
  assert.match(base, /^http:\/\/127\.0\.0\.1:\d+$/);
  const home = await fetch(base);
  assert.match(await home.text(), /Input bench/);
  assert.match(home.headers.get("content-security-policy"), /frame-ancestors 'none'/);
  for (const path of ["/app.mjs", "/timeline.mjs", "/recorder.mjs", "/tape.mjs", "/devices.mjs", "/controller.mjs", "/controller.css", "/bench.css", "/faces.js", "/samples.js", "/gear.webp",
    "/cockpit.mjs", "/cockpit.css", "/instruments.mjs", "/pilot.webp", "/hud.mjs", "/lamps.mjs", "/forward.webp"]) {
    const asset = await fetch(base + path);
    assert.equal(asset.status, 200, path);
    assert.ok((await asset.arrayBuffer()).byteLength > 100);
  }
  for (const path of ["/entry.lua", "/README.md", "/../Tejas-Mk1.blend", "/device?op=open"]) {
    assert.equal((await fetch(base + path)).status, 404);
  }
  const video = await fetch(base + "/cycle.mp4", { headers: { Range:"bytes=0-31" } });
  assert.equal(video.status, 206);
  assert.equal((await video.arrayBuffer()).byteLength, 32);
  assert.equal((await fetch(base + "/cycle.mp4", { headers: { Range:"bytes=5-1" } })).status, 416);
  assert.equal((await fetch(url, {method:"POST", headers:{...headers, Origin:"null"},body:"{}"})).status,403);
  assert.equal((await fetch(url, {method:"POST", headers,body:"x".repeat(9000)})).status,413);
  const a = await post({op:"open"}), b = await post({op:"open"});
  assert.notEqual(a.id, b.id);
  const step = {id:a.id, op:"step", ticks:96, events:[[3001,1],[3001,0]]};
  const up = await post(step);
  assert.equal(up.nose,"up");
  assert.deepEqual(await post({...step, id:b.id, events:[]}), b.state);
  for (const bad of [{op:"other"}, {ticks:1.5}, {ticks:0}, {ticks:193}, {events:[[9999,1]]},
                     {events:[[3001,.5]]}, {events:[[3051,"1"]]}, {events:[[3051,1.1]]}, {events:"step 1"}])
    await post({...step,...bad},400);
  assert.deepEqual(await post({...step, events:[]}), up);
  assert.deepEqual(await post({op:"reload",id:a.id}), a.state);
  const lab=await post({op:"open",panel:true});
  assert.equal(lab.panel.length,32);
  assert.equal(lab.catalog.length,24);
  const bezel={op:"select",id:lab.id,ids:[9113,9205]};
  await post({...bezel,id:b.id},400);
  for (const ids of [[],[9113,9001],[9113,3051],["9113"],Array(33).fill(9201)])
    await post({...bezel,ids},400);
  const pages=await post(bezel);
  assert.deepEqual([pages.leftPage,pages.centrePage,pages.point],[3,5,5]);
  assert.deepEqual(await post({op:"reset",id:lab.id}),lab.state);
  const mix={...step,id:lab.id,events:[[9051,-.5],[9002,1],[3001,1]]};
  await post({...mix,events:[...mix.events,[9001,.25]]},400);
  assert.deepEqual(await post({...mix,events:[]}),lab.state);
  await post({...mix,id:b.id},400);
  const result=await post(mix);
  assert.deepEqual([result.night,result.brightness,result.nose],[1,.25,"up"]);
  assert.deepEqual(await post({id:lab.id,op:"reload"}),lab.state);
  for (const {id} of [a,b,lab]) {
    await post({op:"close",id});
    await post({op:"reset",id},410);
  }
  console.log("PASS local assets, video ranges, request checks, two isolated Lua sessions and reconnect");
  if (process.argv.includes("--idle")) {
    // Cross the real 30-minute idle limit with one active tab and one idle tab.
    const idle = await post({op:"open"});
    const active = await post({op:"open"});
    const held = await post({...step,id:active.id});
    assert.equal(held.nose, "up");
    console.log(new Date().toISOString(), "Started expiry check");
    for (let minute = 1; minute <= 32; minute++) {
      await sleep(60000);
      assert.deepEqual(await post({...step,id:active.id,events:[],ticks:1}), held);
      if (minute % 5 === 0) console.log(new Date().toISOString(), minute, "active device retained");
    }
    await post({op:"release",id:idle.id},410);
    const replacement = await post({op:"open"});
    assert.deepEqual(replacement.state,idle.state);
    assert.notEqual(replacement.id,idle.id);
    assert.deepEqual(await post({...step,id:active.id,events:[],ticks:1}),held);
    for (const id of [replacement.id,active.id]) await post({op:"close",id});
    console.log(new Date().toISOString(), "PASS idle expiry, fresh device and active session isolation");
  }
} finally { stop(); }
