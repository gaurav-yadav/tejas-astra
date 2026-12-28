import assert from "node:assert/strict";
import {mkdtempSync,mkdirSync,writeFileSync,readFileSync,existsSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {spawnSync} from "node:child_process";
import {root} from "../testbench/channel.mjs";
import {beginPixels} from "./pixels.mjs";
import {verifyInventory} from "./inventory.mjs";

const folder=mkdtempSync(join(tmpdir(),"tejas-handoff-"));
try {
  const record=JSON.parse(readFileSync(join(root,"production/evidence/mac-studio-05/final/inventory.json")));
  const source=JSON.parse(readFileSync(join(root,"production/evidence/mk1-exterior/log/V80.json"))).saved;
  assert.equal(verifyInventory(record,source).actionNamesMatched,32);
  for (const change of [
    row=>row.actions.pop(),
    row=>row.actions[1]=row.actions[0],
    row=>row.source="wrong",
    row=>row.visible_surface_totals.evaluated_triangles++,
    row=>row.visible_surface_objects++,
    row=>row.visible_surface_totals.no_uv_layer++,
    row=>row.triangles_by_type.MESH++,
    row=>row.unpacked_file_images++,
    row=>row.linked_libraries++
  ]) {
    const bad=structuredClone(record);
    change(bad);
    assert.throws(()=>verifyInventory(bad,source),assert.AssertionError);
  }
  console.log("PASS recorded inventory and nine inconsistent inventory cases");

  const studio=join(folder,"production","flight","studio");
  mkdirSync(studio,{recursive:true});
  const check=join(studio,"test-pixels.py");
  writeFileSync(check,"# Placeholder for a missing capture test\n");
  writeFileSync(join(folder,"Panel.png"),"stale");
  const first=beginPixels(folder,folder,"panel",source);
  writeFileSync(join(first.folder,"Panel.png"),"other session");
  const next=beginPixels(folder,folder,"panel",source);
  assert.notEqual(first.folder,next.folder);
  assert.throws(()=>next.verify(),/No new frames/);
  writeFileSync(check,"# Changed during the run\n");
  assert.throws(()=>first.verify(),/checker changed/);
  for (const {folder:dir} of [first,next]) assert.equal(existsSync(join(dir,"report.json")),false);
  console.log("PASS stale, concurrent and interrupted comparisons cannot reuse a previous capture");

  const missing=join(folder,"missing");
  const run=spawnSync(process.execPath,[join(root,"production/flight/studio/doctor.mjs")],{
    cwd:folder,env:{...process.env,TEJAS_BLENDER:missing,TEJAS_CHROME:missing,TEJAS_PYTHON:missing},encoding:"utf8"});
  assert.equal(run.status,1);
  const {missing:needs}=JSON.parse(run.stdout);
  assert.ok(needs.studio.includes("blenderExecutable"));
  assert.ok(needs.automatedBrowser.includes("chromeExecutable"));
  assert.ok(["pillow","numpy"].every(key=>needs.viewportComparisons.includes(key)));
  assert.equal(needs.offlineBench.includes("blenderExecutable"),false);
  console.log("PASS missing Blender, Chrome and Python are reported per workflow");
} finally {
  rmSync(folder,{recursive:true,force:true});
}
