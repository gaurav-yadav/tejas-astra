// Only reviewed local tests. A changed path is a routing hint, never an executable.
import {execFile} from "node:child_process";
import {existsSync} from "node:fs";
import {dirname, join, posix} from "node:path";
import {fileURLToPath} from "node:url";
import {parseArgs, promisify} from "node:util";

const execute = promisify(execFile);
const clock = () => Math.round(performance.now());
const jobs = {
  input: ["testbench/test-controller.mjs", "testbench/test-tape.mjs",
          "testbench/profiles.lua", "testbench/test-module.lua", "testbench/test-preflight.mjs"],
  systems: ["studio/test-systems.lua", "studio/test-cues.mjs", "testbench/test-sequence.mjs"],
  displays: ["testbench/test-instruments.mjs", "studio/test-views.mjs",
             "cockpit/instruments/test-readings.lua", "cockpit/instruments/test-samples.cjs",
             "testbench/panel.lua", "testbench/test-panel.mjs"],
  motion: ["live3d/test-scenarios.mjs", "testbench/test-map.mjs", "testbench/test-motion.mjs"]
};
const all = Object.keys(jobs);
const channel = new Set(["testbench/test-sequence.mjs", "testbench/test-panel.mjs", ...jobs.motion]);
const usage = `node run.mjs [--plan] [--json] [--lua lua|luajit] [--timeout-ms 15000]
             [input systems displays motion | --changed PATH [--changed PATH ...]]`;

function affected(raw) {
  if (!raw.trim()) throw Error("Empty changed path");
  const path = posix.normalize(raw.replaceAll("\\","/")).replace(/^production\/flight\//,"");
  const own = all.filter(k => jobs[k].includes(path));
  if (own.length) return own;
  if (/^(module\/Tejas-Mk1\/Input\/|testbench\/(preflight|web\/(controller|devices|recorder|tape))\.)/.test(path))
    return ["input"];
  if (/^(studio\/(systems|power-driver)|testbench\/web\/(power(-link)?|sound(-controls)?))\./.test(path))
    return ["systems"];
  if (/^testbench\/web\/studio\./.test(path)) return ["systems","displays"];
  if (/^testbench\/web\/(hud|instruments|lamps|mirror|cockpit)\./.test(path)) return ["displays"];
  if (/^cockpit\/instruments\//.test(path)) return ["displays","motion"];
  if (/^(motion\/|live3d\/|testbench\/(archive|motion-map|web\/timeline)\.)/.test(path))
    return ["motion"];
  return all; // Shared Lua host, device and unknown paths use the full set.
}

async function main() {
  const {values:v,positionals} = parseArgs({allowPositionals:true, options:{
    plan:{type:"boolean"}, json:{type:"boolean"}, help:{type:"boolean"},
    changed:{type:"string",multiple:true}, lua:{type:"string",default:"lua"},
    "timeout-ms":{type:"string",default:"15000"}
  }});
  if (v.help) return console.log(usage);
  const timeout = Number(v["timeout-ms"]);
  if (!Number.isInteger(timeout) || timeout<1 || timeout>600000)
    throw Error("Use a per-test timeout of 1 to 600000 ms");
  if (!["lua","luajit"].includes(v.lua)) throw Error("Expected lua or luajit");
  if (v.changed && positionals.length) throw Error("Select suites or changed paths, not both");
  for (const key of positionals) if (!all.includes(key)) throw Error("Unknown suite "+key);
  const routes = v.changed?.map(path => ({path, suites:affected(path)}));
  const requested = routes ? routes.flatMap(row=>row.suites) : positionals.length ? positionals : all;
  const names = all.filter(name => requested.includes(name));
  const plan = Object.fromEntries(names.map(key => [key,jobs[key]]));
  if (v.plan) {
    if (v.json) return console.log(JSON.stringify({lua:v.lua, timeout, routes, plan},null,2));
    for (const row of routes || []) console.log(row.path,"→",row.suites.join(", "));
    for (const k of names) console.log(k,"·",jobs[k].join(", "));
    return;
  }

  let cwd = dirname(fileURLToPath(import.meta.url));
  while (!existsSync(join(cwd,"production/flight/testbench/channel.mjs"))) {
    if (cwd===dirname(cwd)) throw Error("Cannot locate the Tejas project");
    cwd=dirname(cwd);
  }
  const start = clock();
  async function run(file) {
    const lua = file.endsWith(".lua");
    const args = lua && v.lua==="luajit" ? ["-joff"] : [];
    args.push("production/flight/"+file);
    if (channel.has(file)) args.push(v.lua);
    const begin = clock();
    try {
      await execute(lua ? v.lua : process.execPath, args, {cwd,timeout,killSignal:"SIGKILL",windowsHide:true});
      return {file,ms:clock()-begin,status:"PASS"};
    } catch (e) {
      const missing = e.code==="ENOENT" || /spawn(?:Sync)? (lua|luajit) ENOENT/.test(e.stderr);
      const detail = missing ? "Cannot find "+v.lua+" on PATH" :
        e.killed ? "Timed out after "+timeout+" ms" :
        (e.stderr?.trim() || e.stdout?.trim() || e.message).slice(0,1200);
      return {file,ms:clock()-begin,status:"FAIL",detail};
    }
  }
  // At most four test entry points at once, with stable report order.
  const suites = await Promise.all(names.map(async name=>{
    const begin=clock(), tests=[];
    for (const file of jobs[name]) tests.push(await run(file));
    return {name,ms:clock()-begin,tests};
  }));
  const tests=suites.flatMap(x=>x.tests), failed=tests.filter(x=>x.status==="FAIL").length;
  const report={passed:!failed, total:tests.length, failed, wallMs:clock()-start, lua:v.lua, routes, suites};
  process.exitCode=failed ? 1 : 0;
  if (v.json) return console.log(JSON.stringify(report,null,2));
  for (const suite of suites) {
    console.log(suite.name,"·",suite.ms+" ms");
    for (const t of suite.tests) console.log(" ",t.status,t.file,t.ms+" ms",t.detail || "");
  }
  console.log(tests.length-failed+"/"+tests.length,"passed in",report.wallMs,"ms ·",v.lua);
}

main().catch(e=>{console.error(e.message+"\n"+usage); process.exitCode=2;});
