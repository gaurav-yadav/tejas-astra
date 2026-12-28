import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
const cli=fileURLToPath(new URL("./run.mjs",import.meta.url));
function run(args,code=0,env=process.env) {
  const r=spawnSync(process.execPath,[cli,...args,"--json"],{encoding:"utf8",env,timeout:30000});
  assert.equal(r.status,code,r.stderr || r.stdout);
  return code===2 ? r.stderr : JSON.parse(r.stdout);
}
const all=["input","systems","displays","motion"];
const checkPlan=(paths,expected)=>{
  const result=run(["--plan",...paths.flatMap(p=>["--changed",p])]);
  assert.deepEqual(Object.keys(result.plan),expected);
};
checkPlan(["production\\flight\\testbench\\web\\controller.mjs"],["input"]);
checkPlan(["studio/systems.lua","./production/flight/testbench/web/hud.mjs"],["systems","displays"]);
checkPlan(["production/flight/cockpit/instruments/samples.js"],["displays","motion"]);
checkPlan(["testbench/driver.lua"],all);
checkPlan(["unknown"],all);
assert.match(run(["--lua","node"],2),/Expected lua/);
assert.match(run(["studio/test-browser.mjs"],2),/Unknown suite/);
assert.match(run(["--write"],2),/Unknown option/);
assert.match(run(["input","--changed","module"],2),/Select suites/);
const emptyPath=Object.fromEntries(Object.entries(process.env).filter(([k])=>k.toUpperCase()!=="PATH"));
const missing=run(["systems"],1,{...emptyPath,PATH:""});
assert.equal(missing.failed,2);
assert.equal(missing.suites[0].tests[0].detail,"Cannot find lua on PATH");
const timed=run(["systems","--timeout-ms","1"],1);
assert.ok(timed.suites[0].tests.some(t=>t.detail==="Timed out after 1 ms"));
const actual=run([]);
assert.equal(actual.total,17);
assert.equal(actual.passed,true);
assert.deepEqual(actual.suites.map(x=>x.name),all);
console.log("PASS routing, CLI restrictions, missing Lua, timeout and",actual.total,"offline checks in",actual.wallMs,"ms");
