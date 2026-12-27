import assert from "node:assert/strict";
import {appendFileSync,writeFileSync} from "node:fs";
import {root} from "./channel.mjs";

export async function recording({click,js,until,shot,call,sleep,key},minutes=0) {
  assert.ok(Number.isInteger(minutes) && minutes>=0 && minutes<=180);
  const base=root+".research/phase3-ui/recording-"+Date.now(), start=performance.now();
  let packets=0;
  const log=(status,rounds)=>appendFileSync(base+".jsonl",JSON.stringify({status,rounds,packets,
    utc:new Date().toISOString(),seconds:Math.round((performance.now()-start)/1000)})+"\n");
  console.log(base);
  log("started",0);
  await js(`window.q=s=>document.querySelector(s);
    window.box=q("#recorder");
    window.load=text=>{
      const src=new DataTransfer();
      src.items.add(new File([text],"session.json",{type:"application/json"}));
      q("#tapeFile").files=src.files;
      q("#tapeFile").dispatchEvent(new Event("change"));
    };
    // Read the generated download locally without opening a system dialog.
    const original=URL.createObjectURL;
    URL.createObjectURL=blob=>{window.saved=blob.text();return original(blob)};
    HTMLAnchorElement.prototype.click=function(){window.downloadName=this.download}`);
  const phase=name=>until("box.dataset.phase==="+JSON.stringify(name));
  const stage=name=>until("q('#stageLabel').textContent==="+JSON.stringify(name));
  const passed=()=>until("box.dataset.result==='passed'",15000);
  const play=async()=>{await click("#playTape"); await phase("playing");};
  for (let i=0;i<Math.max(1,minutes);i++) {
    const width=[1440,1100,820,680,390,320][i%6];
    await call("Emulation.setDeviceMetricsOverride",{width,height:1210,deviceScaleFactor:1,mobile:false});
    await click("#tapeLive");
    await until("document.activeElement.id==='record'");
    await click("#record");
    await phase("recording");
    assert.ok(await js("q('#cycle').disabled && q('#reset').disabled && q('#pitSource').disabled"));
    await click('[data-tab="bindings"]');
    await js(`window.pads=[{index:0,connected:true,id:"Temporary gamepad",axes:[.65,.3],buttons:[]}];
      Object.defineProperty(navigator,"getGamepads",{configurable:true,value:()=>pads})`);
    await click("#scan");
    await js('q("#map3051").value="0"; q("#map3054").value="1"');
    await click("#enablePad");
    await until("q('#pitch').textContent!=='0%'");
    await js("pads[0].connected=false");
    await until("q('#pitch').textContent==='0%' && q('#padStatus').textContent.includes('disconnected')");
    await click("#tapeLive");
    await until("!q('#cockpit').hidden && document.activeElement.id==='stopTape'");
    await click("#cold");
    await stage("Cold");
    await click("#start");
    await stage("Starting");
    if (!i) await shot("recording",1440,1210);
    await stage("Ready");
    await key("KeyL",true);
    await key("KeyL",false);
    await until("q('#switch-light').getAttribute('aria-pressed')==='true'");
    // Accept the toggle just before Pause, then a selection just before blur.
    // Both must reach Lua and the recording ahead of their release packets.
    await js("q('#switch-light').click(); q('#pause').click()");
    await until("!q('#step').hidden && q('#switch-light').getAttribute('aria-pressed')==='false'",1000);
    await js("q('#hot-point-3').click(); window.dispatchEvent(new Event('blur'))");
    await until("q('#routeFix').textContent.includes('LAKE')");
    await click("#step");
    await sleep(100);
    await click("#pause");
    await js("q('#switch-light').click(); window.dispatchEvent(new Event('blur'))");
    await until("q('#switch-light').getAttribute('aria-pressed')==='true'");
    // Stop within the same browser task. The last toggle must survive.
    await js("q('[data-lab=night]').click(); q('#stopTape').click()");
    await phase("idle");
    assert.ok(await js("q('[data-lab=night]').getAttribute('aria-pressed')==='true' && !q('#playTape').disabled"));
    await click("#saveTape");
    const text=await js("saved"), data=JSON.parse(text);
    assert.equal(await js("downloadName"),"tejas-session.json");
    assert.ok(data.frames.some(row=>row.packet.op==="select"));
    assert.equal(data.frames.at(-1).packet.op,"release");
    assert.ok(!text.includes('"id"'));
    assert.ok(!text.includes("Temporary gamepad"));
    assert.ok(data.frames.some(row=>row.packet.events?.some(([id])=>id===3051)));
    if (!i) writeFileSync(base+".json",text);
    await click("#reset");
    await until("q('#switch-light').getAttribute('aria-pressed')==='false'");
    await js("load(window.awaitedText="+JSON.stringify(text)+")");
    await until("q('#tapeMessage').textContent.startsWith('Loaded')");
    await play();
    assert.ok(await js("q('#pause').disabled && q('#hot-point-4').disabled && q('#switch-light').disabled"));
    await key("KeyG",true);
    await key("KeyG",false);
    await click("#hot-point-4");
    if (!i) await shot("replaying",1440,1210);
    await passed();
    packets+=data.frames.length;
    assert.ok(await js(`!q("#step").hidden && q("#switch-gear").getAttribute("aria-pressed")==="false" &&
      q("#switch-light").getAttribute("aria-pressed")==="true" && q("[data-lab=night]").getAttribute("aria-pressed")==="true" &&
      q("#routeFix").textContent.includes("LAKE")`));
    if (!i) {
      await shot("matched",1440,1210);
      await shot("matched-mobile",320,1020);
    }
    await play();
    if(i%2) await click("#stopTape");
    else await js('window.dispatchEvent(new Event("blur"))');
    await phase("idle");
    assert.ok(await js("q('#tapeMessage').textContent.includes('stopped')"));
    await js("load('{')");
    await until("box.dataset.result==='error'");
    assert.ok(await js("!q('#playTape').disabled && !q('#reset').disabled"));
    // A valid file with a wrong expected value must fail only on comparison.
    await js(`{
      const bad=JSON.parse(awaitedText);
      bad.frames[0].values[bad.fields.indexOf("night")]=42;
      load(JSON.stringify(bad));
    }`);
    await until("q('#tapeMessage').textContent.startsWith('Loaded')");
    await click("#playTape");
    await until("box.dataset.result==='error' && q('#tapeMessage').textContent.includes('night expected 42')");
    assert.ok(await js("document.body.dataset.online==='true' && !q('#reset').disabled && !q('#pause').disabled"));
    if (!i) await shot("mismatch",1100,1100);
    await click("#reset");
    await stage("Ready");
    await until("!q('#switch-gear').disabled");
    if(i%5===0) log("running",i+1);
    if(minutes) await sleep(Math.max(0,60000*(i+1)-(performance.now()-start)));
  }
  log("passed",minutes||1);
  console.log("PASS recording, save, load, verification, interruption, invalid files, divergent output and recovery");
}
