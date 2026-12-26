import assert from "node:assert/strict";
import {appendFileSync} from "node:fs";
import {root} from "./channel.mjs";

export async function calibration({click,js,until,shot,call,sleep},minutes=0) {
  assert.ok(Number.isInteger(minutes) && minutes>=0 && minutes<=180);
  const log=root+".research/phase3-ui/calibration-"+Date.now()+".jsonl";
  const start=performance.now();
  const record=(status,rounds)=>appendFileSync(log, JSON.stringify({
    status,rounds,seconds:Math.round((performance.now()-start)/1000),utc:new Date().toISOString()
  })+"\n");
  console.log(log);
  record("started",0);
  await js(`window.q=s=>document.querySelector(s);
    window.pads=[{index:0,connected:true,id:"Bench stick",axes:[.15,-.5],buttons:[{pressed:true}]},
      {index:1,connected:true,id:"Other controller",axes:[0],buttons:[]}];
    Object.defineProperty(navigator,"getGamepads",{value:()=>pads})`);
  for (let i=0;i<Math.max(1,minutes);i++) {
    const width=[1440,1280,820,390,320,1024][i%6];
    await call("Emulation.setDeviceMetricsOverride",{width,height:950,deviceScaleFactor:1,mobile:false});
    await click('[data-tab="bindings"]');
    await js("pads[0].connected=true;pads[0].axes=[.15,-.5];pads[0].buttons[0].pressed=true");
    await click("#scan");
    await js(`q("#map3051").value="0"; q("#map3054").value="1"; q("#map3001").value="0";
      q("#centre3051").value=".1"; q("#deadzone3051").value="10";
      q("#flip3054").checked=true; q("#centre3051").closest("details").open=true;
      q("#padProfile").open=true`);
    await until("q('#preview3051').textContent.endsWith(' 0%') && q('#padMonitor').textContent.includes('Button 0')");
    await click("#padEncode");
    const encoded=await js("q('#padJSON').value");
    const draft=JSON.parse(encoded);
    assert.equal(draft.entries.find(e=>e.id===3051).tune.centre,.1);
    if (!i) {
      await shot("calibration",1440,1100);
      await shot("calibration-narrow",320,900);
    }
    await js("q('#padJSON').value='{}'");
    await click("#padDecode");
    assert.match(await js("q('#padStatus').textContent"),/fields/);
    assert.equal(await js("q('#deadzone3051').value"),"10");
    await click("#clearPad");
    await js("q('#padJSON').value="+JSON.stringify(encoded));
    await click("#padDecode");
    await until("q('#padStatus').textContent.includes('loaded')");
    assert.equal(await js("q('#deadzone3051').value"),"10");
    await click("#enablePad");
    await until("q('#throttleRead').textContent==='75%'");
    await click('[data-tab="cockpit"]');
    await until("q('#read-iasKt').textContent==='270' && q('#read-pitchDeg').textContent==='0°'");
    assert.equal(await js("q('#switch-gear').getAttribute('aria-pressed')"),"false");
    await js("pads[0].axes[0]=.595");
    await until("q('#pitch').textContent==='50%' && q('#read-pitchDeg').textContent==='8°'");
    if (i%2) await js("pads[0].connected=false");
    else await js("pads[0].axes.pop()");
    await until("q('#pitch').textContent==='0%' && q('#padStatus').textContent.includes('disconnected')");
    assert.equal(await js("q('#throttleRead').textContent"),"75%");
    await click("#reset");
    await until("q('#throttleRead').textContent==='0%' && !q('#switch-gear').disabled");
    assert.ok(await js("document.documentElement.scrollWidth<=innerWidth+1"));
    if (i%5===0) record("running",i+1);
    if (minutes) await sleep(Math.max(0,60000*(i+1)-(performance.now()-start)));
  }
  record("passed",minutes||1);
  console.log("PASS calibration, portable assignments, invalid input, held-at-enable, loss and reset");
}
