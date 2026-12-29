// Bind first so a rejected local server cannot strand an aircraft copy.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {constants,copyFileSync,existsSync,lstatSync,mkdtempSync,readFileSync,realpathSync,rmdirSync,unlinkSync} from "node:fs";
import {join} from "node:path";

export const hash=path=>createHash("sha256").update(readFileSync(path)).digest("hex");

function isolatedFile(path) {
  const stat=lstatSync(path);
  assert.ok(stat.isFile() && stat.nlink===1,"Expected an unaliased regular file");
}

export function aircraft(root,args) {
  if (!args.includes("--v81")) {
    const log=join(root,"production/evidence/mk1-exterior/log/V80.json");
    return {original:join(root,"Tejas-Mk1.blend"),source:JSON.parse(readFileSync(log)).saved};
  }
  const flags=new Set(args);
  const permitted=new Set(["--studio","--v81","--test","--browser","--tour-test"]);
  assert.ok(flags.has("--studio") && args.length===flags.size && args.every(k=>permitted.has(k))
    && (!flags.has("--browser") || flags.has("--test"))
    && (!flags.has("--tour-test") || flags.has("--browser")),
    "Use --studio --v81, optionally with --test, --test --browser or --test --browser --tour-test");
  const original=join(root,"production/art/Tejas-Mk1/Tejas-Mk1-V81.blend");
  const manifest=join(root,"production/evidence/cockpit-08/manifest.json");
  for (const path of [original,manifest]) {
    isolatedFile(path);
    assert.equal(realpathSync(path),path,"Aliased V81 input");
  }
  const source=JSON.parse(readFileSync(manifest)).aircraft_sha256;
  assert.equal(typeof source,"string");
  assert.match(source,/^[a-f0-9]{64}$/);
  return {original,source,v81:true};
}

export function unchanged(copy,source,v81) {
  if (v81) isolatedFile(copy);
  return hash(copy)===source;
}

export async function prepare(base,original,source,startPreview,signal,v81=false) {
  if (v81) {
    assert.equal(original,join(base,"../../production/art/Tejas-Mk1/Tejas-Mk1-V81.blend"));
    assert.ok(base.endsWith("/.research/phase5"),"Expected Studio folder");
    assert.equal(realpathSync(base),base,"Aliased Studio folder");
    isolatedFile(original);
  }
  assert.equal(hash(original),source,v81?"Aircraft differs from C08 manifest":"Master differs from the V80 log");
  const dir=mkdtempSync(join(base,"session-"));
  const copy=join(dir,v81?"V81-live.blend":"V80-live.blend");
  let preview;
  let created=false;
  try {
    preview=await startPreview(dir);
    signal.throwIfAborted();
    if (v81) isolatedFile(original);
    copyFileSync(original,copy,constants.COPYFILE_EXCL);
    created=true;
    assert.ok(unchanged(copy,source,v81),"The preview copy differs from the approved aircraft");
    return {dir,copy,preview};
  } catch (error) {
    try {preview?.stop();} finally {
      if (created && existsSync(copy) && unchanged(copy,source,v81)) unlinkSync(copy);
      const pose=join(dir,"pose.json");
      if(existsSync(pose)) unlinkSync(pose);
      try {rmdirSync(dir);} catch {console.warn("Saved other files in",dir);}
    }
    throw error;
  }
}
