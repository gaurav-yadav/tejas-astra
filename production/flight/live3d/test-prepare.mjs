import assert from "node:assert/strict";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {mkdtempSync,writeFileSync,readdirSync,rmSync,existsSync} from "node:fs";
import {prepare,hash} from "./prepare.mjs";

const folder=mkdtempSync(join(tmpdir(),"preview-prepare-"));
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
  console.log("PASS rejected start, interrupted start, preserved edit and unchanged original");
} finally {rmSync(folder,{recursive:true,force:true});}
