import assert from "node:assert/strict";
import { closeSync, mkdirSync, mkdtempSync, openSync, readFileSync, readdirSync, rmSync, rmdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { createRelay } from "./relay.mjs";

const dir = mkdtempSync(join(tmpdir(), "tejas-relay-"));
const path = join(dir, "pose.json");
const read = () => JSON.parse(readFileSync(path,"utf8"));
const low = {
  pitch:-1, roll:-1, yaw:-1, steer:-1, throttle:0, brake:0, trim:-1,
  gearTravel:0, canopyTravel:0, airbrakeTravel:0, light:0
};
const high = Object.fromEntries(Object.keys(low).map(key => [key,1]));
const zero = Object.fromEntries(Object.keys(low).map(key => [key,0]));
const relay = createRelay(dir);
try {
  for (const source of [null, {}, [], 0, "pose", Object.create(low)])
    assert.throws(() => relay.publish(source));
  assert.deepEqual(readdirSync(dir),[]);

  // A failed rename must leave no staging file and consume no sequence number.
  mkdirSync(path);
  assert.throws(() => relay.publish(low));
  assert.deepEqual(readdirSync(dir),["pose.json"]);
  rmdirSync(path);

  const first = {...low, left:"down", stage:2, other:Infinity, toJSON(){throw Error("unexpected serialization");}};
  assert.equal(relay.publish(first),1);
  assert.deepEqual(read(),{seq:1, active:true, state:low});
  for (const [key,min] of Object.entries(low)) {
    for (const value of [min-0.001,1.001,NaN,Infinity,-Infinity,"0",false,null,undefined])
      assert.throws(() => relay.publish({...low,[key]:value}),new RegExp(key));
  }
  assert.deepEqual(read(),{seq:1, active:true, state:low});

  // A direct overwrite or truncate would change the already open file too.
  const old = openSync(path,"r");
  try {
    assert.equal(relay.publish(high),2);
    assert.deepEqual(JSON.parse(readFileSync(old,"utf8")),{seq:1, active:true, state:low});
    assert.deepEqual(read(),{seq:2, active:true, state:high});
  } finally { closeSync(old); }

  const next = {...zero, pitch:-.6, gearTravel:.375, brake:.5, light:.75};
  const expected = {...next};
  assert.equal(relay.publish(next),3);
  next.pitch = 1;
  await sleep(1100);
  const idle = read();
  assert.ok(idle.seq > 3);
  assert.equal(idle.active,true);
  assert.deepEqual(idle.state,expected);
  const stopped = {seq:idle.seq+1, active:false, state:expected};
  assert.equal(relay.close(),stopped.seq);
  assert.equal(relay.close(),stopped.seq);
  assert.throws(() => relay.publish(low),/closed/);
  await sleep(1100);
  assert.deepEqual(read(),stopped);
  assert.deepEqual(readdirSync(dir),["pose.json"]);

  const empty = join(dir,"empty");
  mkdirSync(empty);
  createRelay(empty).close();
  assert.deepEqual(JSON.parse(readFileSync(join(empty,"pose.json"),"utf8")),
    {seq:1,active:false,state:zero});
  console.log("PASS 11 bounded pose fields, failed writes, atomic replacement, idle heartbeat and relay shutdown");
} finally {
  relay.close();
  rmSync(dir,{recursive:true,force:true});
}
