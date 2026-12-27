// Round-trip a real browser download via a fresh tab session and the offline
// verifier. The browser profile, including all test files, is disposable.
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {appendFileSync,existsSync,mkdirSync,readFileSync,writeFileSync} from "node:fs";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {root} from "./channel.mjs";

export async function files({click,js,until,call,sleep,key,profile,shot},minutes=0) {
  assert.ok(Number.isInteger(minutes) && minutes>=0 && minutes<=180);
  const base=root+".research/phase3-ui/files-"+Date.now();
  const start=performance.now();
  let packets=0, comparisons=0;
  function report(status,rounds) {
    appendFileSync(base+".jsonl",JSON.stringify({status,utc:new Date().toISOString(),
      rounds,packets,comparisons,seconds:Math.round((performance.now()-start)/1000)})+"\n");
  }
  async function load(path) {
    const {root:doc}=await call("DOM.getDocument");
    const {nodeId}=await call("DOM.querySelector",{nodeId:doc.nodeId,selector:"#tapeFile"});
    await call("DOM.setFileInputFiles",{nodeId,files:[path]});
  }
  const ready=async()=>{
    await until("document.body?.dataset.online==='true' && !document.querySelector('#cockpit').hidden");
    await js("window.q=s=>document.querySelector(s)");
  };
  const verdict=()=>until("q('#recorder').dataset.result==='passed'",18000);
  const cli=fileURLToPath(new URL("./replay.mjs",import.meta.url));
  function verify(args) {
    const run=spawnSync(process.execPath,[cli,"--json",...args],{encoding:"utf8",timeout:12000});
    assert.equal(run.status,0,run.error?.message || run.stdout || run.stderr);
    const result=JSON.parse(run.stdout);
    assert.equal(result.passed,true);
    return result;
  }
  console.log(base);
  report("started",0);
  await ready();
  for(let i=0;i<Math.max(1,minutes);i++) {
    const folder=join(profile,"clips-"+i);
    mkdirSync(folder);
    await call("Browser.setDownloadBehavior",{behavior:"allow",downloadPath:folder});
    await click("#record");
    await until("q('#recorder').dataset.phase==='recording'");
    await click("#hot-point-5");
    await until("q('#routeFix').textContent.includes('BAY')");
    await key("ArrowLeft",true);
    await until("q('#roll').textContent==='-100%'");
    await click("#stopTape");
    await until("q('#roll').textContent==='0%' && !q('#saveTape').disabled");
    await key("ArrowLeft",false);
    await click("#saveTape");
    const path=join(folder,"tejas-session.json");
    const deadline=performance.now()+5000;
    while (!existsSync(path) && performance.now()<deadline) await sleep(50);
    const text=readFileSync(path,"utf8"), data=JSON.parse(text);
    const check=verify([path]);
    assert.equal(check.verified,data.frames.length);
    assert.equal(data.frames.at(-1).packet.op,"release");
    packets+=check.verified;
    comparisons+=check.comparisons;
    if(!i) writeFileSync(base+".json",text);
    // Reload is intentional. No browser state should survive.
    await js("window.previousSession=true");
    await call("Page.reload",{ignoreCache:true});
    await sleep(350);
    await until("window.previousSession===undefined");
    await ready();
    assert.ok(await js("q('#playTape').disabled && q('#saveTape').disabled"));
    await load(path);
    await until("!q('#playTape').disabled");
    // Reject a late bad command. The good clip and device must both survive.
    data.frames.at(-1).packet={op:"reset"};
    const malformed=join(folder,"bad.json");
    writeFileSync(malformed,JSON.stringify(data));
    await load(malformed);
    await until("q('#tapeMessage').textContent.includes('invalid packet')");
    assert.ok(await js("q('#routeStrip').hidden && !q('#playTape').disabled"));
    await click("#playTape");
    await verdict();
    assert.ok(await js("q('#routeFix').textContent.includes('BAY') && q('#roll').textContent==='0%'"));
    const sample=join(folder,"sample.json");
    const example=verify(["--sample",sample]);
    await load(sample);
    await until("q('#tapeMessage').textContent.startsWith('Loaded')");
    await click("#playTape");
    await verdict();
    assert.ok(await js("q('#stageLabel').textContent==='Ready' && q('#pitThrottleRead').textContent==='75%'"));
    packets+=example.verified;
    comparisons+=example.comparisons;
    if (!i) await shot("sample-replayed",1440,1220);
    if (i%5===0) report("running",i+1);
    if (minutes) await sleep(Math.max(0,(i+1)*60000-(performance.now()-start)));
  }
  report("passed",minutes||1);
  console.log("PASS real JSON download, CLI verification, reload, failed import recovery and CLI sample in Chrome");
}
