// Real elapsed time. Hold a key beyond the ten-minute cut-off, then verify
// every packet at browser speed. This takes about twenty minutes.
import assert from "node:assert/strict";
import {appendFileSync} from "node:fs";
import {root} from "./channel.mjs";
export async function limit({click,js,until,key,sleep}) {
  const file=root+".research/phase3-ui/limit-"+Date.now()+".jsonl";
  const start=performance.now();
  console.log(file);
  await js(`(() => {
    window.q=s=>document.querySelector(s);
    window.paintCount=0;
    window.timerCount=0;
    setInterval(()=>window.timerCount++,1000);
    requestAnimationFrame(function draw(){window.paintCount++; requestAnimationFrame(draw);});
  })()`);
  const log=async status=>{
    const info=await js(`({phase:q("#recorder").dataset.phase,readout:q("#tapeReadout").textContent,
      message:q("#tapeMessage").textContent,bank:q("#roll").textContent,
      visibility:document.visibilityState,online:document.body.dataset.online,paintCount,timerCount})`);
    appendFileSync(file,JSON.stringify({status,utc:new Date().toISOString(),
      seconds:Math.round((performance.now()-start)/1000),...info})+"\n");
    return info;
  };
  async function waitForEnd(phase) {
    const deadline=performance.now()+660000;
    while (performance.now()<deadline) {
      const info=await log("running");
      if (info.phase==="idle") return info;
      assert.equal(info.phase,phase);
      assert.equal(info.bank,"100%");
      await sleep(15000);
    }
    throw Error("Timed out during "+phase);
  }
  await log("started");
  await click("#record");
  await until("q('#recorder').dataset.phase==='recording'");
  await key("ArrowRight",true);
  await until("q('#roll').textContent==='100%'");
  const recording=await waitForEnd("recording");
  assert.match(recording.message,/Ten-minute limit/);
  assert.match(recording.readout,/^(9:59\.\d|10:00\.0) · 1\d{4} packets$/);
  await until("q('#roll').textContent==='0%' && !q('#playTape').disabled");
  await key("ArrowRight",false);
  await click("#playTape");
  await until("q('#recorder').dataset.phase==='playing' && q('#roll').textContent==='100%'");
  const replay=await waitForEnd("playing");
  assert.equal(recording.readout,replay.readout);
  assert.match(replay.message,/packets matched/);
  await until("q('#roll').textContent==='0%' && !q('#step').hidden");
  await log("passed");
  console.log("PASS real ten-minute limit, held key release and replay",replay.message);
}
