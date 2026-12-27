import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {fileURLToPath} from "node:url";

const script=fileURLToPath(new URL("./replay.mjs",import.meta.url));
const lua=process.argv[2]??"lua";
function run(args,input="",code=0) {
  const p=spawnSync(process.execPath,[script,"--lua",lua,...args],
    {input,encoding:"utf8",timeout:12000});
  assert.equal(p.status,code,p.error?.message??(p.stderr+p.stdout).slice(0,1000));
  assert.equal(p.stderr,"");
  return JSON.parse(p.stdout);
}
const doc=run(["--sample","-"]);
const field=(i,name)=>doc.frames[i].values[doc.fields.indexOf(name)];
assert.deepEqual(doc.frames.map((_,i)=>field(i,"stage")),[0,1,1,2,2,2,2,2,2,2,0,2]);
assert.equal(field(2,"stageTick"),24);
assert.equal(field(4,"centrePage"),5);
assert.equal(field(4,"point"),4);
assert.equal(field(5,"pitch"),-.25);
assert.equal(field(6,"pitch"),0);
assert.equal(field(7,"nose"),"up");
assert.equal(field(8,"lampTest"),1);
assert.equal(field(9,"lampTest"),0);
assert.equal(field(11,"point"),1);
assert.equal(field(11,"throttle"),.75);
const viaStdin=run(["--json","-"],JSON.stringify(doc));
assert.equal(viaStdin.passed,true);
assert.equal(viaStdin.verified,12);
assert.equal(viaStdin.ticks,290);
assert.equal(viaStdin.comparisons,12*doc.fields.length);
assert.equal(viaStdin.selections,2);
assert.equal(viaStdin.releases,3);
assert.equal(viaStdin.lua,lua);
const folder=mkdtempSync(join(tmpdir(),"tejas-replay-"));
try {
  const path=join(folder,"sample test.json");
  assert.equal(run(["--sample","--json",path]).action,"sample");
  assert.deepEqual(run(["--json",path]),viaStdin);
  assert.equal(run(["--sample","--json",path],"",2).phase,"output");
  assert.deepEqual(JSON.parse(readFileSync(path,"utf8")),doc);
  assert.equal(run(["--json",folder],"",2).phase,"input");
} finally {rmSync(folder,{recursive:true,force:true});}
assert.equal(run(["--json","--invalid"],"",2).phase,"arguments");
assert.equal(run(["--json","-"],Buffer.from([255]),2).phase,"input");
assert.equal(run(["--json","-"],"broken JSON",2).phase,"validation");
const bad=structuredClone(doc);
bad.frames[0].values[doc.fields.indexOf("stage")]=2;
bad.frames.at(-1).packet={op:"reset"};
const rejected=run(["--json","-"],JSON.stringify(bad),2);
assert.equal(rejected.phase,"validation");
assert.equal(rejected.verified,undefined); // A late invalid command blocks even packet one.
assert.match(rejected.error,/Frame 12/);
const wrong=structuredClone(doc);
wrong.frames[4].values[doc.fields.indexOf("point")]=2;
const mismatch=run(["--json","-"],JSON.stringify(wrong),1);
assert.equal(mismatch.passed,false);
assert.equal(mismatch.phase,"mismatch");
assert.equal(mismatch.verified,4);
assert.match(mismatch.error,/Packet 5 of 12.*point expected 2, got 4/);
console.log("PASS "+lua+" replay CLI, startup, selection, releases, file and stdin, invalid input and mismatch");
