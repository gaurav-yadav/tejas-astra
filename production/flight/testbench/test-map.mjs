import assert from "node:assert/strict";
import { createReadStream } from "node:fs";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { motionMap } from "./motion-map.mjs";
import { archive } from "./archive.mjs";
import { openChannel, root } from "./channel.mjs";

const evidence = new URL("../../evidence/", import.meta.url);
const json = async file => JSON.parse(await readFile(new URL(file, evidence), "utf8"));
const reference = await json("mac-visual-r45/scrub-clean.json");
const master = await json("mk1-exterior/log/V80.json");
const inspector = archive();
assert.equal(inspector.samples.length, 38);
assert.equal(inspector.samples.find(s => s.frame === 421).recorded.SurfaceReview_InnerEdge_R, 6);
assert.equal(inspector.samples.find(s => s.frame === 121).recorded.Canopy, 19);
assert.equal(inspector.samples.find(s => s.frame === 289).legs.nose, "transit");
const legibles = motionMap.map(row => row.action);
assert.equal(new Set(legibles).size, master.preserved.actions);
assert.deepEqual(legibles.slice().sort(), Object.keys(reference.actions).sort());
assert.equal(motionMap.filter(row => row.review === "exclude").length, 2);
assert.ok(motionMap.every(row => row.edmArgument === null));
const session = openChannel(process.argv[2] ?? "lua");
try {
  const defaults = await session.read("reset");
  for (const row of motionMap) {
    if (row.signal !== null) assert.ok(Object.hasOwn(defaults, row.signal), row.action);
  }
} finally {
  session.close();
}
const match = motionMap.filter(row => row.signal).length;
if (process.argv.includes("--v80")) {
  // Read the packed file only. Match complete ID strings in the exact recorded save.
  // Blender writes a sequence of independent Zstandard frames, so use streaming zstd.
  const hash = createHash("sha256");
  for await (const bytes of createReadStream(root + "Tejas-Mk1.blend")) hash.update(bytes);
  assert.equal(hash.digest("hex"), master.saved, "root differs from V80");
  const proc = spawn("zstd", ["-dc", "Tejas-Mk1.blend"], { cwd: root, stdio: ["ignore", "pipe", "inherit"] });
  const done = once(proc, "close");
  const remaining = new Map(legibles.map(name => [name, Buffer.from("AC" + name + "\0")]));
  let tail = Buffer.alloc(0);
  for await (const chunk of proc.stdout) {
    const data = Buffer.concat([tail, chunk]);
    if (data.includes("AC")) {
      for (const [key, name] of remaining) if (data.includes(name)) remaining.delete(key);
    }
    tail = data.subarray(-128);
  }
  const [code] = await done;
  assert.equal(code, 0, "zstd could not decode V80");
  assert.deepEqual([...remaining.keys()], [], "V80 action names missing");
  console.log("V80 hash and " + legibles.length + " action name strings verified read-only");
}
console.log(legibles.length + " action labels accounted for, " + match + " linked to preview signals, 0 EDM assignments");
