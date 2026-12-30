import assert from "node:assert/strict";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {linkSync,mkdirSync,mkdtempSync,realpathSync,symlinkSync,writeFileSync,readdirSync,rmSync,existsSync} from "node:fs";
import {aircraft,checkPanel,prepare,hash,unchanged} from "./prepare.mjs";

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
  for (const model of ["--v9000","--v83x","--v82.1","--V83","--v","--v=83"]) {
    assert.throws(()=>aircraft(folder,["--studio",model]),/Unknown/);
  }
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
  const cabin=join(plane,"Tejas-Mk1-V83.blend");
  const cabinReceipt=join(folder,"production/evidence/cockpit-10");
  const latest=["--studio","--v83"];
  assert.throws(()=>aircraft(folder,latest),{code:"ENOENT"});
  mkdirSync(cabinReceipt);
  writeFileSync(cabin,"cabin model");
  const newerDigest=hash(cabin);
  const record=join(cabinReceipt,"manifest.json");
  writeFileSync(record,JSON.stringify({aircraft_sha256:newerDigest}));
  assert.throws(()=>aircraft(folder,[...latest,"--v82"]),/Use --studio/);
  assert.throws(()=>aircraft(folder,["--v83"]),/Use --studio/);
  assert.throws(()=>aircraft(folder,[...latest,"--tour-test"]),/Use --studio/);
  assert.deepEqual(aircraft(folder,latest),{original:cabin,source:newerDigest,revision:"V83"});
  await assert.rejects(prepare(base,cabin,digest,start,signal,"V83"),/manifest/);
  await assert.rejects(prepare(base,newer,newerDigest,start,signal,"V83"));
  const preview=await prepare(base,cabin,newerDigest,start,signal,"V83");
  assert.equal(preview.copy,join(preview.dir,"V83-live.blend"));
  assert.ok(unchanged(preview.copy,newerDigest,"V83"));
  assert.ok(!unchanged(preview.copy,digest,"V83"));
  const panelDir=join(cabinReceipt,"studio");
  mkdirSync(panelDir);
  const plate=join(panelDir,"pilot.off.webp");
  const meta=join(panelDir,"pilot.off.json");
  writeFileSync(plate,"V83 panel");
  writeFileSync(meta,JSON.stringify({source:newerDigest,style:"off",view:"pilot",webp:hash(plate)}));
  checkPanel(folder,newerDigest,"V83");
  assert.throws(()=>checkPanel(folder,digest,"V83"),/panel source/);
  writeFileSync(plate,"V82 panel");
  assert.throws(()=>checkPanel(folder,newerDigest,"V83"),/panel image/);
  for (const [revision,folderName,prior] of [["V84","cockpit-12","v83"],["V85","cockpit-14","v84"],["V86","cockpit-17","v85"],["V87","cockpit-19","v86"],["V88","cockpit-21","v87"],["V89","cockpit-23","v88"],["V90","cockpit-25","v89"],["V91","cockpit-27","v90"],["V92","cockpit-29","v91"],["V93","cockpit-31","v92"]]) {
    const station=join(plane,"Tejas-Mk1-"+revision+".blend");
    const stationReceipt=join(folder,"production/evidence",folderName);
    const chosen=["--studio","--"+revision.toLowerCase()];
    assert.throws(()=>aircraft(folder,chosen),{code:"ENOENT"});
    mkdirSync(stationReceipt);
    writeFileSync(station,"revised control groups "+revision);
    const stationDigest=hash(station);
    writeFileSync(join(stationReceipt,"manifest.json"),JSON.stringify({aircraft_sha256:stationDigest}));
    assert.throws(()=>aircraft(folder,["--"+revision.toLowerCase()]),/Use --studio/);
    assert.throws(()=>aircraft(folder,[...chosen,"--"+prior]),/Use --studio/);
    assert.deepEqual(aircraft(folder,[...chosen,"--test","--browser","--tour-test"]),
      {original:station,source:stationDigest,revision});
    await assert.rejects(prepare(base,station,newerDigest,start,signal,revision),/manifest/);
    const latestCopy=await prepare(base,station,stationDigest,start,signal,revision);
    assert.equal(latestCopy.copy,join(latestCopy.dir,revision+"-live.blend"));
    assert.ok(unchanged(latestCopy.copy,stationDigest,revision));
    assert.ok(!unchanged(latestCopy.copy,newerDigest,revision));
    const frames=join(stationReceipt,"studio");
    mkdirSync(frames);
    const image=join(frames,"pilot.off.webp");
    writeFileSync(image,revision+" panel");
    writeFileSync(join(frames,"pilot.off.json"),JSON.stringify({
      source:stationDigest,style:"off",view:"pilot",webp:hash(image)
    }));
    checkPanel(folder,stationDigest,revision);
    assert.throws(()=>checkPanel(folder,newerDigest,revision),/panel source/);
  }
  linkSync(record,join(folder,"alias-manifest"));
  assert.throws(()=>aircraft(folder,latest),/unaliased/);
  linkSync(model,join(folder,"alias"));
  assert.throws(()=>aircraft(folder,flags),/unaliased/);
  console.log("PASS V81, V82, V83, V84, V85, V86, V87, V88, V89, V90, V91, V92 and V93 Studio flags, manifest, isolation, aliases and edits");
  console.log("PASS rejected start, interrupted start, preserved edit and unchanged original");
} finally {rmSync(folder,{recursive:true,force:true});}
