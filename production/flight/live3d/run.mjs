// Launch an isolated copy. The original file is never passed to Blender.
import {spawn} from "node:child_process";
import {createHash} from "node:crypto";
import {accessSync, constants,copyFileSync,existsSync,mkdirSync,readFileSync,writeFileSync,unlinkSync,rmdirSync} from "node:fs";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {setTimeout as sleep} from "node:timers/promises";
import {once} from "node:events";
import {aircraft,checkPanel,hash,prepare,unchanged} from "./prepare.mjs";
import {startPreview} from "./stream.mjs";
import {drive} from "./drive.mjs";
import assert from "node:assert/strict";

const here=fileURLToPath(new URL(".",import.meta.url));
const root=fileURLToPath(new URL("../../../",import.meta.url));
const studio=process.argv.includes("--studio");
const base=join(root,".research",studio?"phase5":"phase4");
const args=process.argv.slice(2);
const {original,source,revision}=aircraft(root,args);
if (revision) checkPanel(root,source,revision);
const executable=process.env.TEJAS_BLENDER || "/Applications/Blender.app/Contents/MacOS/Blender";
const test=args.includes("--test") || args.includes("--viewport-test");
const background=args.includes("--test");
const minutes=Number(args.find(arg=>arg.startsWith("--minutes="))?.split("=")[1]||0);
assert.ok(Number.isSafeInteger(minutes) && minutes>=0 && minutes<=720);
if (args.includes("--sound-test")) {
  assert.ok(studio && test && args.includes("--browser") &&
    !args.includes("--glass-test") && !args.includes("--effects-test"),
    "Use --studio --test --browser --sound-test, optionally with the fuel study");
}
if (args.includes("--hold-test")) {
  assert.ok(args.includes("--tour-test") && minutes>0,"Use --tour-test --hold-test --minutes=N");
}
if (args.includes("--tour-test")) {
  assert.ok(studio && background && args.includes("--browser") &&
    !["--fuel-test","--glass-test","--effects-test","--sound-test"].some(flag=>args.includes(flag)),
    "Use --studio --test --browser --tour-test on its own");
}
if (args.includes("--fuel-test")) assert.ok(minutes && background);
if (minutes) assert.ok(studio && test && args.includes("--browser"));
const runs=Number(args.find(arg=>arg.startsWith("--rounds="))?.split("=")[1]||1);
assert.ok(Number.isSafeInteger(runs) && runs>=1 && runs<=10000);
assert.ok(existsSync(executable),"Set TEJAS_BLENDER to the Blender executable");
accessSync(executable,constants.X_OK);
mkdirSync(base,{recursive:true});
if (args.includes("--inventory")) {
  assert.ok(studio && args.length===2,"Use --studio --inventory on its own");
  const {inventory}=await import("../studio/inventory.mjs");
  writeFileSync(1,JSON.stringify(inventory(base,original,source,executable),null,2)+"\n");
  process.exit(0);
}
// Run the ownership and raster protocol checks before every studio test.
if (test && studio) await import("../studio/test-bridge.mjs");
let pixels;
if (args.includes("--verify-pixels")) {
  assert.ok(studio && test && !background && args.includes("--browser") && !minutes &&
    !args.includes("--sound-test") && !(args.includes("--glass-test") && args.includes("--effects-test")),
    "Use --studio --viewport-test --browser and one pixel suite");
  const {beginPixels}=await import("../studio/pixels.mjs");
  const suite=args.includes("--glass-test")?"glass":args.includes("--effects-test")?"effects":"panel";
  pixels=beginPixels(root,base,suite,source);
}
const startup=new AbortController();
const cancel=()=>startup.abort();
process.once("SIGINT",cancel);
process.once("SIGTERM",cancel);
const {dir,copy,preview}=await prepare(base,original,source,dir=>startPreview(dir,undefined,studio,revision),startup.signal,revision);
process.off("SIGINT",cancel);
process.off("SIGTERM",cancel);
let stopped=false, report;
function stop() {
  if (stopped) return;
  stopped=true;
  preview.stop();
}
const child=spawn(executable,[...(background?["--background"]:[]),
  "--factory-startup","--disable-autoexec",copy,"--python-exit-code","1","--python",
  join(here,"session.py"),"--",dir,...(studio?["--studio"]:[]),...(revision?["--"+revision.toLowerCase()]:[]),...(test?["--observe"]:[])],
  {stdio:["ignore",2,2],cwd:root,env:{...process.env,TMPDIR:dir+"/"}});
const exited=once(child,"exit");
process.once("SIGINT",stop);
process.once("SIGTERM",stop);
try {
  const deadline=Date.now()+60000;
  while (!existsSync(join(dir,"ready"))) {
    if (child.exitCode!==null || child.signalCode || Date.now()>deadline || stopped)
      throw Error("Blender preview failed to start. Check the Blender output above.");
    await sleep(100);
  }
  if (test) {
    let sample;
    const start=Date.now();
    for(let i=0;i<runs;i++) {
      const result=await drive(preview.base,dir);
      sample??=result.samples;
      // Compare the scene matrices for every subsequent pass.
      for(const [n,pose] of result.samples.entries()) assert.deepEqual(pose.metrics,sample[n].metrics);
      if (i%50===49) console.error("PASS",i+1,"rounds",new Date().toISOString());
    }
    const poses=Object.fromEntries(sample.map(row=>[row.name,row.metrics]));
    const matrix=(name,part)=>poses[name].transforms[part];
    assert.deepEqual(poses.neutral,poses.reset);
    assert.ok(poses.light.lamp>poses.neutral.lamp);
    for(const side of ["L","R"]) for(const edge of ["Inner","Outer"]) {
      const part="CTRL_TJ_"+edge+"Edge_"+side;
      assert.notDeepEqual(matrix("pitchUp",part),matrix("pitchDown",part));
      assert.deepEqual(matrix("pitchUp",part),matrix(side==="L"?"rollLeft":"rollRight",part));
    }
    for(const [pose,part] of [["yawRight","CTRL_TJ_FinRear"],["steerRight","CTRL_TJ_FrontCarrier"],
      ["canopy100","CTRL_TJ_Canopy"],["airbrake100","SM_TJ_AirBrake_L"],["gear50","CTRL_TJ_FrontSupport"],
      ["gear100","CTRL_TJ_MainSupport_R"]]) assert.notDeepEqual(matrix(pose,part),matrix("neutral",part));
    if (args.includes("--browser")) {
      const browser=spawn(process.execPath,[join(here,"../testbench/test-browser.mjs"),"--live3d"],{
        cwd:root,stdio:["ignore",2,2],
        env:{
          ...process.env,TEJAS_LOCAL_TEST:preview.base,TEJAS_OBSERVATIONS:dir,
          TEJAS_PIXEL_FOLDER:pixels?.folder || "",TEJAS_STUDIO:studio?"1":"0",
          TEJAS_AIRCRAFT:revision || "V80",
          TEJAS_HOLD:args.includes("--hold-test")?"1":"0",
          TEJAS_MINUTES:String(minutes),TEJAS_TOUR:args.includes("--tour-test")?"1":"0",
          TEJAS_SOUND:args.includes("--sound-test")?"1":"0",
          TEJAS_GLASS:args.includes("--glass-test")?"1":"0",
          TEJAS_EFFECTS:args.includes("--effects-test")?"1":"0",
          TEJAS_FUEL:args.includes("--fuel-test")?"1":"0"
        }
      });
      const [result]=await once(browser,"exit");
      assert.equal(result,0,"Browser path failed");
    }
    if (!background && (!studio || args.includes("--browser"))) {
      const ready=join(dir,"viewport.png");
      const deadline=Date.now()+10000;
      while (!existsSync(ready) && Date.now()<deadline) await sleep(100);
      assert.ok(existsSync(ready),"Viewport capture missing");
      copyFileSync(ready,join(base,"viewport.png"));
    }
    stop();
    report={source,background,runs,elapsedMs:Date.now()-start,
      samples:sample.map(({name,seq,state,metrics})=>({name,seq,state,lamp:metrics.lamp,
        matrices:createHash("sha256").update(JSON.stringify(metrics.transforms)).digest("hex")}))};
  } else {
    console.log("Open this page in your browser and keep it focused for input:\n"+preview.base+"/#cockpit");
    console.log(studio?"Choose a camera in the cockpit tab. Close this Blender copy to finish.":"Blender sidebar → Tejas for camera views. Close this Blender copy to finish.");
    if (process.platform==="darwin") spawn("/usr/bin/open",[preview.base+"/#cockpit"],{stdio:"ignore"}).on("error",console.warn);
  }
  const [code]=await exited;
  assert.equal(code,0,"Blender exited unexpectedly");
} finally {
  stop();
  if (test && child.exitCode===null) {
    const timeout=setTimeout(()=>child.kill("SIGTERM"),6000);
    await exited.finally(()=>clearTimeout(timeout));
  }
  // Remove only a known unchanged temporary copy, never a user's saved edit.
  if(child.exitCode!==null && existsSync(copy) && unchanged(copy,source,revision)) {
    unlinkSync(copy);
    for(const file of ["pose.json","effects.json","power.json","receipt.json","camera.json","displays.rgba","studio.json","snap.json","observed.json","ready","viewport.png"]) {
      if(existsSync(join(dir,file))) unlinkSync(join(dir,file));
    }
    if(test && existsSync(join(dir,"quit.blend"))) unlinkSync(join(dir,"quit.blend"));
    try {rmdirSync(dir);} catch {console.error("Kept additional files in",dir);}
  }
  assert.equal(hash(original),source,"Master changed during preview");
}
if (report) {
  const viewport=pixels?.verify();
  console.log(JSON.stringify({passed:true,...report,viewport},null,2));
}
