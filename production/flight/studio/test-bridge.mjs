// Exercise the real loopback server, Lua tabs and on-disk bridge in isolation.
import assert from "node:assert/strict";
import {once} from "node:events";
import {existsSync, mkdtempSync, readFileSync, writeFileSync, unlinkSync, readdirSync, rmSync} from "node:fs";
import {request} from "node:http";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {startPreview} from "../live3d/stream.mjs";
import {views,c08Views,c09Views,c10Views,c12Views,c14Views,c17Views,c19Views,c21Views,c23Views,c25Views,c27Views,c29Views,c31Views,detailViews} from "../testbench/web/studio.mjs";

// Distinguish all seven tiles in the five-square RGBA atlas, including all bytes.
const size = 5 * 256 * 256 * 4;
const a = Buffer.alloc(size);
for (let i=0; i<size; i++) a[i] = (i % 251 + Math.floor(3*i/size)) % 256;
const b = Buffer.from(a);
b[0] ^= 255;
b[size-1] ^= 255;

async function exercise(enabled,revision) {
  const dir = mkdtempSync(join(tmpdir(),"tejas-studio-http-"));
  const path = name => join(dir,name);
  const json = name => JSON.parse(readFileSync(path(name),"utf8"));
  const screen = () => readFileSync(path("displays.rgba"));
  const checkScreen = expected => assert.ok(screen().equals(expected), "Unexpected display bytes");
  let preview, upload;
  try {
    preview = await startPreview(dir, undefined, enabled, revision);
    const {base} = preview;
    assert.match(base,/^http:\/\/127\.0\.0\.1:\d+$/);
    // The full browser run also checks the active image dimensions and decode.
    for(const id of ["V81","V82","V83","V84","V85","V86","V87","V88","V89","V90","V91","V92","V93"]) {
      const endpoint=base+"/pilot-"+id.toLowerCase()+".webp";
      if(id!==revision) assert.equal((await fetch(endpoint,{method:"HEAD"})).status,404);
    }
    async function post(route, body, headers, status) {
      const response = await fetch(base + route, {
        method:"POST", body, headers:{Origin:base,...headers},
        signal:AbortSignal.timeout(5000), redirect:"error"
      });
      const message = await response.json();
      assert.equal(response.status,status,route + " expected HTTP " + status + ", got " + response.status);
      return message;
    }
    const device = (packet,status=200,headers={}) => post("/device",JSON.stringify(packet),
      {"Content-Type":"application/json",...headers},status);
    const open = () => device({op:"open",panel:true});
    const close = id => device({op:"close",id});
    const view = (id,name,status,headers) => device({op:"view",view:name,id},status,headers);
    const binary = id => ({"Content-Type":"application/octet-stream","X-Session":id});
    const displays = (id,data,status=200,headers={}) => post("/displays",data,{...binary(id),...headers},status);
    const first = await open();
    const roll = first.catalog.find(row=>row.name==="roll").id;
    const step = (id,value) => device({op:"step",id,ticks:1,events:[[roll,value]]});
    await step(first.id,0.5);
    assert.equal(json("pose.json").state.roll,0.5);
    if (!enabled) {
      assert.equal(first.studio,undefined);
      await view(first.id,"Panel",400);
      await displays(first.id,a,404);
      await close(first.id);
      assert.equal(json("pose.json").state.roll,0);
      assert.deepEqual(readdirSync(dir),["pose.json"]);
      return;
    }

    const second = await open();
    const power=(id,action,value=1,status=200)=>device({id,op:"power",action,value},status);
    await power(second.id,"cold",1,403);
    const fx=(id,key,value,status=200)=>device({id,op:"effects",key,value},status);
    await fx(second.id,"nav",1,403);
    for(const pair of [["unknown",0],["sky",3],["rim",.3],["nav",2],["beacon",-1],["glow",true],[["nav"],1],["reset",0]])
      await fx(first.id,...pair,400);
    assert.equal((await fx(first.id,"sky",2)).sky,2);
    assert.equal((await fx(first.id,"nav",1)).sky,2);
    assert.equal(json("effects.json").nav,1);
    assert.equal((await fx(first.id,"reset",1)).sky,0);
    assert.equal(json("effects.json").nav,0);
    for (const [action,value] of [["tick",.3],["tick",-1],["battery",null],["bad",1],["cold",2],
      ["progress",1.01],["review",.5],["check",.5],["progress",-.1]])
      await power(first.id,action,value,400);
    assert.equal((await power(first.id,"cold")).battery,0);
    assert.equal((await power(first.id,"starter")).accepted,0);
    await power(first.id,"battery");
    assert.equal((await power(first.id,"starter")).phase,2);
    for (let i=0;i<12;i++) await power(first.id,"tick",.25);
    assert.equal(json("power.json").phase,2);
    assert.equal((await power(first.id,"progress",.5)).rpmPct,27.5);
    assert.equal((await power(first.id,"progress")).checkState,1);
    assert.equal((await power(first.id,"check")).checkState,2);
    const ack=(request,faces)=>writeFileSync(path("receipt.json"),JSON.stringify({request,faces,grips:6,lamps:5}));
    const receiptId=json("power.json").request;
    assert.ok(receiptId>0);
    ack(receiptId-1,6);
    assert.equal((await power(first.id,"tick",0)).link,undefined);
    ack(receiptId,2);
    assert.equal((await power(first.id,"tick",0)).link,-1);
    ack(receiptId,6);
    assert.equal((await power(first.id,"tick",0)).link,1);
    assert.equal((await power(first.id,"check")).checkState,3);
    assert.equal(json("power.json").phase,3);
    assert.equal((await power(first.id,"shutdown")).phase,5);
    assert.notEqual(first.id,second.id);
    assert.equal(first.studio,true);
    assert.equal(second.studio,false);
    assert.equal(first.revision,revision);
    assert.equal(second.revision,undefined);
    assert.equal((await step(second.id,-1)).roll,-1);
    assert.equal(json("pose.json").state.roll,0.5);
    let serial=0;
    const expected = new Map([
      ["V81",c08Views],["V82",[...c08Views,...c09Views]],
      ["V83",[...c08Views,...c09Views,...c10Views]],
      ["V84",[...c08Views,...c09Views,...c10Views,...c12Views]],
      ["V85",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views]],
      ["V86",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views]],
      ["V87",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views]],
      ["V88",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views,...c21Views]],
      ["V89",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views,...c21Views,...c23Views]],
      ["V90",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views,...c21Views,...c23Views,...c25Views]],
      ["V91",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views,...c21Views,...c23Views,...c25Views,...c27Views]],
      ["V92",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views,...c21Views,...c23Views,...c25Views,...c27Views,...c29Views]],
      ["V93",[...c08Views,...c09Views,...c10Views,...c12Views,...c14Views,...c17Views,...c19Views,...c21Views,...c23Views,...c25Views,...c27Views,...c29Views,...c31Views]]
    ]);
    for (const name of detailViews) {
      const allowed = expected.get(revision)?.includes(name);
      await view(first.id,name,allowed ? 200 : 400);
      if (allowed) assert.deepEqual(json("camera.json"),{view:name,serial:++serial});
      await view(second.id,name,400);
    }
    for (const name of views) {
      await view(first.id,name);
      assert.deepEqual(json("camera.json"),{view:name,serial:++serial});
    }
    await displays(first.id,a);
    checkScreen(a);
    await displays(first.id,a);
    checkScreen(a);
    await displays(first.id,b);
    checkScreen(b);
    for (const name of ["pilot","unknown","",["Pilot"],{},null,17,undefined])
      await view(first.id,name,400);
    await view(first.id,"Chase",403,{Origin:"null"});
    await view(second.id,"Panel",400);
    await displays(second.id,a,403);
    await displays("unknown",a,403);
    await displays(first.id,a,403,{Origin:"null"});
    await displays(first.id,a,403,{"Content-Type":"application/json"});
    await post("/displays",a,{"Content-Type":"application/octet-stream"},403);
    for (const bad of [Buffer.alloc(0),a.subarray(0,size-1),Buffer.alloc(size+1)])
      await displays(first.id,bad,400);
    for (const file of ["camera.json","displays.rgba"]) {
      const res=await fetch(base+"/"+file);
      assert.equal(res.status,404);
      await res.text();
    }
    assert.deepEqual(json("camera.json"),{view:views.at(-1),serial});
    checkScreen(b);

    assert.deepEqual(json("camera.json"),{view:views.at(-1),serial});
    assert.equal(json("pose.json").state.roll,0.5);
    checkScreen(b);

    // Ensure an upload accepted before handoff cannot overwrite the new tab.
    upload=request(base+"/displays",{method:"POST",headers:{
      ...binary(first.id),Origin:base,"Content-Length":size,Expect:"100-continue"
    },signal:AbortSignal.timeout(5000)});
    const response=once(upload,"response");
    const started=once(upload,"continue");
    upload.flushHeaders();
    await started;
    upload.write(a.subarray(0,128));
    await close(first.id);
    assert.equal(json("pose.json").state.roll,0);
    assert.equal(existsSync(path("displays.rgba")),false);
    assert.deepEqual(json("camera.json"),{view:"Pilot",serial:++serial});
    await view(first.id,"Chase",410);
    await displays(first.id,a,403);
    assert.equal((await step(second.id,0.75)).roll,0.75);
    assert.equal(json("pose.json").state.roll,0);
    await view(second.id,"Panel",400);
    await close(second.id);
    assert.equal(existsSync(path("power.json")),false);
    assert.equal(existsSync(path("effects.json")),false);
    const next=await open();
    assert.equal((await power(next.id,"tick",0)).phase,3);
    assert.equal((await power(next.id,"check")).link,undefined);
    assert.ok(json("power.json").request>receiptId);
    unlinkSync(path("receipt.json"));
    assert.equal(next.studio,true);
    assert.notEqual(next.id,first.id);
    await view(next.id,"Panel");
    // Reuse the previous owner's last image to exercise the cleared cache.
    await displays(next.id,b);
    checkScreen(b);
    upload.end(a.subarray(128));
    const [late]=await response;
    late.resume();
    assert.equal(late.statusCode,409);
    assert.deepEqual(json("camera.json"),{view:"Panel",serial:++serial});
    checkScreen(b);
    await close(next.id);
    assert.equal(existsSync(path("displays.rgba")),false);
    assert.deepEqual(json("camera.json"),{view:"Pilot",serial:++serial});
    assert.deepEqual(readdirSync(dir).sort(),["camera.json","pose.json"]);
  } finally {
    upload?.destroy();
    await preview?.stop();
    rmSync(dir,{recursive:true,force:true});
  }
}

await exercise(true);
await exercise(true,"V81");
await exercise(true,"V82");
await exercise(true,"V83");
await exercise(true,"V84");
await exercise(true,"V85");
await exercise(true,"V86");
await exercise(true,"V87");
await exercise(true,"V88");
await exercise(true,"V89");
await exercise(true,"V90");
await exercise(true,"V91");
await exercise(true,"V92");
await exercise(true,"V93");
await exercise(false);
console.log("PASS studio HTTP · " + views.length + " cameras plus "+ c08Views.length +" on V81 and "+c09Views.length+" more on V82 and "+c10Views.length+" on V83 and "+c12Views.length+" on V84 and "+c14Views.length+" on V85 and "+c17Views.length+" on V86 and "+c19Views.length+" on V87 and "+c21Views.length+" on V88 and "+c23Views.length+" on V89 and "+c25Views.length+" on V90 and "+c27Views.length+" on V91 and "+c29Views.length+" on V92 and "+c31Views.length+" on V93, exact RGBA bytes, malformed requests, origin, " +
  "tab isolation, stale upload, fresh owner and ordinary preview");
