import assert from "node:assert/strict";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {linkSync,mkdirSync,mkdtempSync,realpathSync,symlinkSync,writeFileSync,readdirSync,rmSync,existsSync} from "node:fs";
import {aircraft,prepare,hash,unchanged} from "./prepare.mjs";

const folder=mkdtempSync(join(realpathSync(tmpdir()),"preview-prepare-"));
try {
  const original=join(folder,"original");
  writeFileSync(original,"fixture");
  const source=hash(original);
  const abort=new AbortController();
  await assert.rejects(prepare(folder,original,source,async dir=>{
    assert.deepEqual(readdirSync(dir),[]);
    throw Error("Simulated server bind failure");
  },abort.signal),/bind failure/);
  assert.deepEqual(readdirSync(folder),["original"]);
  let stopped=false;
  await assert.rejects(prepare(folder,original,source,async dir=>{
    abort.abort();
    return {stop(){stopped=true;writeFileSync(join(dir,"pose.json"),"{}");}};
  },abort.signal),{name:"AbortError"});
  assert.equal(stopped,true);
  assert.deepEqual(readdirSync(folder),["original"]);
  let other;
  await assert.rejects(prepare(folder,original,source,async dir=>{
    other=join(dir,"V80-live.blend");
    writeFileSync(other,"User change");
    return {stop(){}};
  },new AbortController().signal),{code:"EEXIST"});
  assert.ok(existsSync(other));
  assert.equal(hash(original),source);
  assert.throws(()=>aircraft(folder,["--studio","--v9000"]),/Unknown/);
  assert.throws(()=>aircraft(folder,["--studio","--v81","--v82"]),/Use --studio/);
  const flags=["--studio","--v81"];
  for (const args of [["--v81"],[...flags,"--inventory"],[...flags,"--browser"],
                      [...flags,"--test","--tour-test"],[...flags,"--v81"]]) {
    assert.throws(()=>aircraft(folder,args),/Use --studio --v81/);
  }
  const plane=join(folder,"production/art/Tejas-Mk1");
  const evidence=join(folder,"production/evidence/cockpit-08");
  const base=join(folder,".research/phase5");
  for (const dir of [plane,evidence,base]) mkdirSync(dir,{recursive:true});
  const model=join(plane,"Tejas-Mk1-V81.blend");
  const manifest=join(evidence,"manifest.json");
  const log=join(folder,"production/evidence/mk1-exterior/log");
  mkdirSync(log,{recursive:true});
  writeFileSync(join(log,"V80.json"),JSON.stringify({saved:source}));
  for (const args of [[],["--studio"],["--studio","--inventory"]]) {
    assert.deepEqual(aircraft(folder,args),{original:join(folder,"Tejas-Mk1.blend"),source});
  }
  assert.throws(()=>aircraft(folder,flags),{code:"ENOENT"});
  writeFileSync(model,"fixture");
  assert.throws(()=>aircraft(folder,flags),{code:"ENOENT"});
  writeFileSync(manifest,JSON.stringify({aircraft_sha256:[source]}));
  assert.throws(()=>aircraft(folder,flags),/string/);
  writeFileSync(manifest,JSON.stringify({aircraft_sha256:source}));
  const input=aircraft(folder,flags);
  for (const options of [["--test"],["--test","--browser"],["--test","--browser","--tour-test"]]) {
    assert.deepEqual(aircraft(folder,[...flags,...options]),input);
  }
  const signal=new AbortController().signal;
  const start=async ()=>({stop(){}});
  await assert.rejects(prepare(folder,model,input.source,start,signal,input.revision));
  writeFileSync(model,"changed");
  await assert.rejects(prepare(base,model,input.source,start,signal,input.revision),/manifest/);
  writeFileSync(model,"fixture");
  assert.deepEqual(readdirSync(base),[]);
  const {copy,dir}=await prepare(base,input.original,input.source,start,signal,input.revision);
  assert.ok(dir.startsWith(join(base,"session-")));
  assert.equal(copy,join(dir,"V81-live.blend"));
  assert.ok(unchanged(copy,source,input.revision));
  writeFileSync(copy,"edit");
  assert.equal(unchanged(copy,source,input.revision),false);
  assert.equal(hash(model),source);
  for (const alias of [linkSync,symlinkSync]) {
    rmSync(copy);
    alias(model,copy);
    assert.throws(()=>unchanged(copy,source,input.revision),/unaliased/);
  }
  const newer=join(plane,"Tejas-Mk1-V82.blend");
  const receipt=join(folder,"production/evidence/cockpit-09");
  const opts=["--studio","--v82"];
  assert.throws(()=>aircraft(folder,opts),{code:"ENOENT"});
  mkdirSync(receipt);
  writeFileSync(newer,"unique aircraft");
  const digest=hash(newer);
  writeFileSync(join(receipt,"manifest.json"),JSON.stringify({aircraft_sha256:digest}));
  assert.throws(()=>aircraft(folder,["--v82"]),/Use --studio --v82/);
  assert.throws(()=>aircraft(folder,[...opts,"--inventory"]),/Use --studio --v82/);
  assert.deepEqual(aircraft(folder,opts),{original:newer,source:digest,revision:"V82"});
  await assert.rejects(prepare(base,newer,digest,start,signal,"V81"));
  await assert.rejects(prepare(base,newer,source,start,signal,"V82"),/manifest/);
  const current=await prepare(base,newer,digest,start,signal,"V82");
  assert.equal(current.copy,join(current.dir,"V82-live.blend"));
  assert.ok(unchanged(current.copy,digest,"V82"));
  assert.notEqual(current.dir,dir);
  assert.ok(!unchanged(current.copy,source,"V82"));
  linkSync(model,join(folder,"alias"));
  assert.throws(()=>aircraft(folder,flags),/unaliased/);
  console.log("PASS V81 and V82 Studio flags, manifest, isolation, aliases and edits");
  console.log("PASS rejected start, interrupted start, preserved edit and unchanged original");
} finally {rmSync(folder,{recursive:true,force:true});}
