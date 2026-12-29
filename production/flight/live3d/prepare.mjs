// Bind first so a rejected local server cannot strand an aircraft copy.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {constants,copyFileSync,existsSync,lstatSync,mkdtempSync,readFileSync,realpathSync,rmdirSync,unlinkSync} from "node:fs";
import {join} from "node:path";
import {releases} from "../studio/aircraft.mjs";

export const hash=path=>createHash("sha256").update(readFileSync(path)).digest("hex");

function isolatedFile(path) {
  const stat=lstatSync(path);
  assert.ok(stat.isFile() && stat.nlink===1,"Expected an unaliased regular file");
}

const approved = new Map(Object.entries(releases));

export function aircraft(root,args) {
  // A mistyped release must never fall through to the V80 camera set.
  const model=args.find(arg=>/^--v(?:$|[\d=.-])/i.test(arg));
  if (!model) {
    const log=join(root,"production/evidence/mk1-exterior/log/V80.json");
    return {original:join(root,"Tejas-Mk1.blend"),source:JSON.parse(readFileSync(log)).saved};
  }
  const revision=model.slice(2).toUpperCase();
  assert.ok(approved.has(revision) && model===model.toLowerCase(),"Unknown Studio aircraft");
  const flags=new Set(args);
  const permitted=new Set(["--studio",model,"--test","--browser","--tour-test"]);
  assert.ok(flags.has("--studio") && args.length===flags.size && args.every(k=>permitted.has(k))
    && (!flags.has("--browser") || flags.has("--test"))
    && (!flags.has("--tour-test") || flags.has("--browser")),
    `Use --studio ${model}, optionally with --test, --test --browser or --test --browser --tour-test`);
  const original=join(root,`production/art/Tejas-Mk1/Tejas-Mk1-${revision}.blend`);
  const manifest=join(root,"production/evidence",approved.get(revision),"manifest.json");
  for (const path of [original,manifest]) {
    isolatedFile(path);
    assert.equal(realpathSync(path),path,`Aliased ${revision} input`);
  }
  const source=JSON.parse(readFileSync(manifest)).aircraft_sha256;
  assert.equal(typeof source,"string");
  assert.match(source,/^[a-f0-9]{64}$/);
  return {original,source,revision};
}

export function checkPanel(root,source,revision) {
  assert.ok(approved.has(revision),"Unknown Studio aircraft");
  const folder=join(root,"production/evidence",approved.get(revision),"studio");
  const receipt=join(folder,"pilot.off.json");
  const image=join(folder,"pilot.off.webp");
  for (const file of [receipt,image]) {
    isolatedFile(file);
    assert.equal(realpathSync(file),file,"Aliased Studio panel");
  }
  const panel=JSON.parse(readFileSync(receipt));
  assert.ok(panel.source===source && panel.style==="off" && panel.view==="pilot",
    "Wrong "+revision+" panel source");
  assert.equal(hash(image),panel.webp,"Wrong "+revision+" panel image");
}

export function unchanged(copy,source,revision) {
  if (revision) isolatedFile(copy);
  return hash(copy)===source;
}

export async function prepare(base,original,source,startPreview,signal,revision=undefined) {
  if (revision) {
    assert.ok(approved.has(revision),"Unknown Studio aircraft");
    assert.equal(original,join(base,`../../production/art/Tejas-Mk1/Tejas-Mk1-${revision}.blend`));
    assert.ok(base.endsWith("/.research/phase5"),"Expected Studio folder");
    assert.equal(realpathSync(base),base,"Aliased Studio folder");
    isolatedFile(original);
  }
  assert.equal(hash(original),source,revision?`Aircraft differs from ${approved.get(revision)} manifest`:"Master differs from the V80 log");
  const dir=mkdtempSync(join(base,"session-"));
  const copy=join(dir,`${revision || "V80"}-live.blend`);
  let preview;
  let created=false;
  try {
    preview=await startPreview(dir);
    signal.throwIfAborted();
    if (revision) isolatedFile(original);
    copyFileSync(original,copy,constants.COPYFILE_EXCL);
    created=true;
    assert.ok(unchanged(copy,source,revision),"The preview copy differs from the approved aircraft");
    return {dir,copy,preview};
  } catch (error) {
    try {preview?.stop();} finally {
      if (created && existsSync(copy) && unchanged(copy,source,revision)) unlinkSync(copy);
      const pose=join(dir,"pose.json");
      if(existsSync(pose)) unlinkSync(pose);
      try {rmdirSync(dir);} catch {console.warn("Saved other files in",dir);}
    }
    throw error;
  }
}
