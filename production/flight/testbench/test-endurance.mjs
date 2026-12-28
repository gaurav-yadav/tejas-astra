import { integration } from "./test-integration.mjs";
// Real browser-clock test. Alternate input edges, fixture changes and complete
// playbacks. The driver only sees the same UI actions as a normal local tab.
import {appendFileSync} from "node:fs";
import {root} from "./channel.mjs";
import assert from "node:assert/strict";
export async function endurance({click,js,until,key,call,sleep},minutes) {
  assert.ok(Number.isInteger(minutes) && minutes>0 && minutes<=480);
  const integrated=process.argv.includes("--integrated");
  const faults=process.argv.includes("--faults");
  const start=performance.now();
  const elapsed=()=>performance.now()-start;
  const path=root+".research/phase2-ui/session-"+Date.now()+".jsonl";
  const report=status=>appendFileSync(path,JSON.stringify({
    status,utc:new Date().toISOString(),minutes:+(elapsed()/60000).toFixed(2),
    integrated,faults,interruptions,sweeps,cycles,framesChecked:cycles*673,worstCycleSec:+(worstCycle/1000).toFixed(2),reloads
  })+"\n");
  console.log(path);
  let sweeps=0,cycles=0,worstCycle=0,reloads=0,interruptions=0;
  await call("Emulation.setDeviceMetricsOverride",{width:1440,height:960,deviceScaleFactor:1,mobile:false});
  const init=async()=>{
    await until("document.body?.dataset.online==='true' && !document.querySelector('#cockpit').hidden");
    await js("window.q=s=>document.querySelector(s)");
    await until("q('#read-iasKt').textContent==='120' && !q('#switch-light').disabled");
  };
  // Record raw gear state even while the instrument panel is blank.
  const gearState=`(() => ({
    target:q("#gear").getAttribute("aria-pressed"),
    progress:q("#gear progress").value,
    legs:["left","nose","right"].map(name=>q("#leg-"+name).textContent),
    visibility:document.visibilityState, online:document.body.dataset.online
  }))()`;
  await init();
  report("started");
  const views=["hud","left","centre","right","panel"];
  for (let minute=0; minute<minutes && elapsed()<minutes*60000; minute++) {
    if (minute && minute%15===0) {
      await call("Page.reload",{ignoreCache:true});
      await sleep(600);
      await init();
      reloads++;
    }
    if (integrated) await integration({click,js,until,key,call},minute);
    const view=views[(minute+(faults?cycles:0))%views.length];
    await click('[data-seat="'+view+'"]');
    if (["left","centre","right"].includes(view)) {
      const [page,title]=[["left","Flight"],["centre","Heading"],["right","Engine"],["status","Status"]][minute%4];
      await click('[data-page="'+page+'"]');
      await until("q('#pitDetail').getAttribute('aria-label')==="+JSON.stringify(view+" · "+title));
    }
    const speed=1+minute*17%100;
    await js("q('#pitThrottle').value="+speed+"; q('#pitThrottle').dispatchEvent(new Event('input'))");
    await until("q('#read-iasKt').textContent==='"+(120+speed*2)+"'");
    await key("ArrowLeft",true);
    await until("q('#read-bankDeg').textContent==='-45°'");
    await js("window.dispatchEvent(new Event('blur'))");
    await until("q('#read-bankDeg').textContent==='0°' && !q('#switch-light').disabled");
    await key("ArrowLeft",false);
    await click('[data-lab="panelPower"]');
    await until("q('#read-iasKt').textContent==='—' && !q('#switch-light').disabled");
    await click('[data-lab="panelPower"]');
    await until("q('#read-iasKt').textContent==='"+(120+speed*2)+"'");
    for (const [source,expected] of [["zero","0"],["lost","—"],["restored","268"]]) {
      await js("q('#pitSource').value='"+source+"'; q('#pitSource').dispatchEvent(new Event('change'))");
      assert.equal(await js("q('#read-iasKt').textContent"),expected);
    }
    if (view==="hud") {
      await click('[data-lab="hudPower"]');
      await until("q('#combiner').hidden && !q('#pit-left').hidden");
      await click('[data-lab="hudPower"]');
      await until("!q('#combiner').hidden");
      assert.match(await js("q('#combiner').getAttribute('aria-label')"),/heading 005°.*speed 268/);
    }
    if (faults) {
      await click("#switch-gear");
      await until("q('#lamp2').textContent==='Gear moving'");
      await click('[data-lab="night"]');
      await until(`q('[data-lab="night"]').getAttribute('aria-pressed')==='true'`);
      const inject=mode=>js("q('#pitSource').value='"+mode+"'; q('#pitSource').dispatchEvent(new Event('change'))");
      await inject("partial");
      await until("q('#lamp1').textContent==='Partial loss' && !q('#ack').disabled");
      await click("#ack");
      await until("q('#lamp1').dataset.tone==='amber' && q('#ack').disabled");
      await inject("lost");
      await until("q('#lamp1').dataset.tone==='red' && !q('#ack').disabled");
      await click("#ack");
      await until("q('#ack').textContent==='ACK ✓'");
      const interrupted=await js(`(() => {
        const state=${gearState};
        q('[data-lab="panelPower"]').click();
        return state;
      })()`);
      assert.ok(interrupted.target==="true" && interrupted.progress>0 && interrupted.progress<1,
        "Expected power loss during gear travel: "+JSON.stringify(interrupted));
      // The command may be queued. Sample the raw leg in the same browser
      // evaluation that first observes loss of panel power.
      const acknowledged=await until(
        `q('#lamp0').textContent==='Power off' && q('#testLights').disabled && ${gearState}`);
      assert.ok(acknowledged.target==="true" && acknowledged.progress>0 && acknowledged.progress<1 &&
        ["down","transit"].includes(acknowledged.legs[1]),
        "Panel power went off outside nose travel: "+JSON.stringify({interrupted,acknowledged}));
      try {
        await until("q('#leg-nose').textContent==='up'");
      } catch (cause) {
        const observed=await js(gearState).catch(error=>error.message);
        throw Error("Nose indication after power loss: "+JSON.stringify({interrupted,acknowledged,observed}),{cause});
      }
      interruptions++;
      await click('[data-lab="panelPower"]');
      await until("q('#lamp1').dataset.tone==='red' && !q('#ack').disabled");
      await inject("restored");
      await until("q('#lamp1').textContent==='Data OK' && q('#lamp2').textContent==='Gear up'");
      await js("q('#testLights').focus()");
      await call("Input.dispatchKeyEvent",{type:"keyDown",key:" ",code:"Space"});
      await until("q('#lamp0').textContent==='Lamp test'");
      await js("window.dispatchEvent(new Event('blur'))");
      await call("Input.dispatchKeyEvent",{type:"keyUp",key:" ",code:"Space"});
      await until("q('#lamp0').textContent==='Power on' && !q('#testLights').disabled");
    }
    sweeps++;
    if (minute%5===0) {
      await js(`window.trace={count:0,issue:null};
        window.audit=new MutationObserver(()=>{
          const at=parseInt(q('#cycleText').textContent,10);
          const sample=TejasSamples.frame(at);
          const heading=String(Math.round(sample.headingDeg)%360).padStart(3,"0")+"°";
          const expected=[Math.round(sample.iasKt),Math.round(sample.altFt),heading,
            Math.round(sample.pitchDeg)+"°",Math.round(sample.bankDeg)+"°",Math.round(sample.rpmPct)].join("|");
          const actual=Array.from(document.querySelectorAll("#pitMeters output"),el=>el.textContent).join("|");
          const hud=q("#combiner").getAttribute("aria-label");
          const wantLegs=Object.values(sample.gear);
          const pose=wantLegs.every(p=>p==="down")?"Gear down":
            wantLegs.every(p=>p==="up")?"Gear up":"Gear moving";
          if (q("#lamp2").textContent!==pose || q("#lamp1").textContent!=="Data OK")
            trace.issue??={at,pose,lamps:q("#pitLamps").innerText};
          trace.count++;
          if (trace.count!==at || expected!==actual ||
              (!q("#pitHud").hidden && (!hud.includes("heading "+heading) ||
              !hud.includes("speed "+Math.round(sample.iasKt)+" knots") ||
              !hud.includes("altitude "+Math.round(sample.altFt)+" feet"))))
            trace.issue??={at,expected,actual,hud};
        });
        audit.observe(q('#cycleText'),{childList:true})`);
      const tick=performance.now();
      await click("#cycle");
      await until("q('#cycleText').textContent==='673 / 673' && q('#pause').textContent==='Replay'",60000);
      assert.equal(await js("q('#verdict').dataset.result"),"passed");
      assert.equal(await js("q('#read-iasKt').textContent"),"0");
      assert.equal(await js("q('#read-headingDeg').textContent"),"010°");
      assert.deepEqual(await js("audit.disconnect();trace"),{count:673,issue:null});
      worstCycle=Math.max(worstCycle,performance.now()-tick);
      cycles++;
      report("cycle");
    }
    await click("#reset");
    await init();
    // After each sweep, keep the tab visibly idle before the next one.
    await sleep(Math.max(0,60000*(minute+1)-elapsed()));
  }
  assert.equal(sweeps,minutes);
  if (faults) assert.equal(interruptions,sweeps);
  report("passed");
}
