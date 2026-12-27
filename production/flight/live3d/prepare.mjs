// Bind first so a rejected local server cannot strand an aircraft copy.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {constants,copyFileSync,existsSync,mkdtempSync,readFileSync,rmdirSync,unlinkSync} from "node:fs";
import {join} from "node:path";

export const hash=path=>createHash("sha256").update(readFileSync(path)).digest("hex");

export async function prepare(base,original,source,startPreview,signal) {
  assert.equal(hash(original),source,"Master differs from the V80 log");
  const dir=mkdtempSync(join(base,"session-"));
  const copy=join(dir,"V80-live.blend");
  let preview;
  try {
    preview=await startPreview(dir);
    signal.throwIfAborted();
    copyFileSync(original,copy,constants.COPYFILE_EXCL);
    assert.equal(hash(copy),source,"The preview copy differs from V80");
    return {dir,copy,preview};
  } catch (error) {
    try {preview?.stop();} finally {
      if (existsSync(copy) && hash(copy)===source) unlinkSync(copy);
      const pose=join(dir,"pose.json");
      if(existsSync(pose)) unlinkSync(pose);
      try {rmdirSync(dir);} catch {console.warn("Saved other files in",dir);}
    }
    throw error;
  }
}
