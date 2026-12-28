import {spawnSync} from "node:child_process";
import {constants,copyFileSync,existsSync,mkdtempSync,rmdirSync,unlinkSync} from "node:fs";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";
import {hash} from "../live3d/prepare.mjs";
import {motionMap} from "../testbench/motion-map.mjs";

export function verifyInventory(report,source) {
  assert.equal(report.source,source);
  assert.deepEqual(report.actions,[...motionMap.map(item=>item.action)].sort());
  assert.ok(motionMap.every(row=>row.edmArgument===null));
  const rows=Object.values(report.by_collection);
  const surface=report.visible_surface_totals;
  assert.equal(rows.reduce((n,c)=>n+c.objects,0),report.visible_surface_objects);
  assert.equal(rows.reduce((n,c)=>n+c.triangles,0),surface.evaluated_triangles);
  assert.equal(rows.reduce((n,c)=>n+c.without_uv,0),surface.no_uv_layer);
  assert.equal(Object.values(report.triangles_by_type).reduce((a,b)=>a+b,0),surface.evaluated_triangles);
  assert.equal(report.unpacked_file_images,0);
  assert.equal(report.linked_libraries,0);
  return {...report,actionNamesMatched:motionMap.length,edmArgumentsVerified:0,
    viewer:"UNVERIFIED",dcs:"UNVERIFIED",runtimeLODs:"UNVERIFIED"};
}

export function inventory(base,original,source,executable) {
  assert.equal(hash(original),source);
  const folder=mkdtempSync(join(base,"inventory-"));
  const copy=join(folder,"V80-live.blend");
  try {
    copyFileSync(original,copy,constants.COPYFILE_EXCL);
    const script=fileURLToPath(new URL("inspect-copy.py",import.meta.url));
    const result=spawnSync(executable,["--background","--factory-startup","--disable-autoexec",copy,
      "--python-exit-code","1","--python",script],{encoding:"utf8",timeout:120000,env:{...process.env,TMPDIR:folder+"/"}});
    if (result.status!==0) throw Error(result.stderr || result.stdout || result.error?.message);
    const line=result.stdout.split(/\r?\n/).find(s=>s.startsWith("TEJAS_INVENTORY "));
    assert.ok(line,"Missing Blender inventory");
    assert.equal(hash(copy),source,"Unexpected change to the inspected copy");
    return verifyInventory(JSON.parse(line.slice("TEJAS_INVENTORY ".length)),source);
  } finally {
    if (existsSync(copy) && hash(copy)===source) unlinkSync(copy);
    try {rmdirSync(folder);} catch {console.error("Additional inspection files retained");}
    assert.equal(hash(original),source);
  }
}
