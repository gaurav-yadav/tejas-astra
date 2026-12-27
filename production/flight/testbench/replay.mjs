// Offline command replay. The only executable and command vocabulary come from
// the local bench. A recording supplies data, never Lua, paths or shell input.
import {spawnSync} from "node:child_process";
import {createReadStream} from "node:fs";
import {stat,writeFile} from "node:fs/promises";
import {pathToFileURL} from "node:url";
import {parseArgs} from "node:util";
import {openChannel} from "./channel.mjs";
import {createTape,limits} from "./web/tape.mjs";

const usage = `node replay.mjs [--lua lua|luajit] [--json] [--sample] FILE
Verify FILE in a fresh Lua process. Use - to read a tape from stdin.
With --sample, write a new verified example to FILE or stream the tape to stdout (-).`;

function options(args) {
  const {values,positionals}=parseArgs({
    args, allowPositionals:true, strict:true,
    options:{lua:{type:"string"},json:{type:"boolean"},sample:{type:"boolean"},help:{type:"boolean"}}
  });
  if (values.help) return {help:true};
  if (positionals.length!==1 || !positionals[0]) throw Error(usage);
  if (values.lua!==undefined && !["lua","luajit"].includes(values.lua))
    throw Error("Choose --lua lua or --lua luajit.");
  if (values.sample && values.json && positionals[0]==="-")
    throw Error("Sample stdout contains the tape. Omit --json or choose an output file.");
  return {...values,file:positionals[0]};
}

async function readTape(path) {
  if (path!=="-") {
    const info=await stat(path);
    if (!info.isFile()) throw Error("Choose a regular file or - for stdin.");
    if (info.size>limits.bytes) throw Error("Tape exceeds 8 MiB.");
  }
  const stream=path==="-" ? process.stdin : createReadStream(path);
  const chunks=[];
  let n=0;
  for await (const part of stream) {
    n+=part.length;
    if (n>limits.bytes) throw Error("Tape exceeds 8 MiB.");
    chunks.push(part);
  }
  if (!n) throw Error("Empty recording.");
  return new TextDecoder("utf-8",{fatal:true}).decode(Buffer.concat(chunks,n));
}

function runtime(preferred) {
  for (const name of preferred ? [preferred] : ["luajit","lua"]) {
    const probe=spawnSync(name,["-v"],{timeout:3000,stdio:"ignore"});
    if (probe.status===0) return name;
  }
  throw Error("No working "+(preferred || "Lua runtime")+" on PATH.");
}

async function withDevice(lua,run) {
  const device=openChannel(lua);
  let signal;
  const cancel=received=>{signal=received; device.close();};
  process.once("SIGINT",cancel);
  process.once("SIGTERM",cancel);
  try {
    const catalog=[...await device.catalog(),...await device.catalog(true)];
    const reset=await device.read("reset");
    return await run(device,createTape(catalog,reset),catalog,Object.keys(reset).length);
  } catch (error) {
    if (signal) throw Error("Replay interrupted by "+signal);
    throw error;
  } finally {
    process.off("SIGINT",cancel);
    process.off("SIGTERM",cancel);
    device.close();
  }
}

// Called only with complete, validated packets or the fixed example below.
function line(packet) {
  if (packet.op==="release") return "release";
  if (packet.op==="select") return "select "+packet.ids.join(" ");
  if (packet.op!=="step") throw Error("Unexpected packet.");
  return ["step",packet.ticks,...packet.events.map(([id,value])=>id+":"+value)].join(" ");
}

async function sample(lua) {
  return withDevice(lua,async(device,api,catalog)=>{
    const ids=new Map(catalog.map(row=>[row.name,row.id]));
    function id(name) {
      if (!ids.has(name)) throw Error("Missing sample command "+name);
      return ids.get(name);
    }
    const press=name=>[[id(name),1],[id(name),0]];
    const step=(ticks,events=[])=>({op:"step",ticks,events});
    const packets=[
      step(1,press("cold")),step(24,press("start")),{op:"release"},step(48),
      {op:"select",ids:[id("centreRoute"),id("point4")]},
      step(12,[[id("throttle"),.5],[id("pitch"),-.25],...press("gear")]),
      {op:"release"},step(84),step(1,[...press("night"),[id("lampTest"),1]]),
      {op:"release"},step(48,press("shutdown")),step(72,press("start"))
    ];
    const rec=api.record();
    let ticks=0;
    for (const packet of packets) {
      ticks+=packet.ticks??0;
      rec.add(1000*ticks/24,packet,await device.read(line(packet)));
    }
    return rec.json();
  });
}

async function verify(lua,text,report) {
  return withDevice(lua,async(device,api,catalog,fields)=>{
    report.phase="validation";
    const clip=api.parse(text);
    Object.assign(report,{phase:"replay",packets:clip.frames.length,durationMs:clip.durationMs,
      fields,verified:0,ticks:0,selections:0,releases:0});
    api.verifyReset(await device.read("reset"));
    for (const [i,frame] of clip.frames.entries()) {
      const p=frame.packet;
      try {
        const actual=await device.read(line(p));
        try {api.verify(frame,actual);}
        catch (error) {report.phase="mismatch"; throw error;}
      } catch (error) {
        throw Error("Packet "+(i+1)+" of "+clip.frames.length+" · "+error.message);
      }
      report.ticks+=p.ticks??0;
      report.selections+=p.ids?.length??0;
      if (p.op==="release") report.releases++;
      report.verified++;
    }
    report.comparisons=fields*report.verified;
  });
}

async function main(args) {
  const report={scope:"offline",passed:false,phase:"arguments"};
  try {
    const opts=options(args);
    if (opts.help) return console.log(usage);
    report.action=opts.sample?"sample":"verify";
    report.phase="input";
    const input=opts.sample ? null : await readTape(opts.file);
    report.phase="device";
    const lua=report.lua=runtime(opts.lua);
    const text=opts.sample ? await sample(lua) : input;
    // Sample verification also uses a second, independent process.
    await verify(lua,text,report);
    if (opts.sample) {
      report.phase="output";
      if (opts.file==="-") return process.stdout.write(text);
      await writeFile(opts.file,text,{flag:"wx",mode:0o600});
    }
    report.phase="complete";
    report.passed=true;
    const summary="PASS "+lua+" · "+report.verified+" packets, "+report.comparisons+
      " field comparisons, "+report.ticks+" ticks, "+report.durationMs+" ms recorded";
    console.log(opts.json?JSON.stringify(report):summary);
  } catch (error) {
    report.error=error.message;
    process.exitCode=report.phase==="mismatch"?1:
      ["arguments","input","validation","output"].includes(report.phase)?2:3;
    if (args.includes("--json")) console.log(JSON.stringify(report));
    else console.error("FAIL "+report.phase+" · "+error.message);
  }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href===import.meta.url)
  await main(process.argv.slice(2));
