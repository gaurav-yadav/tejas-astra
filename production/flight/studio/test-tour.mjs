// Exercise TOUR.md through the same public browser controls used in the demo.
import assert from "node:assert/strict";
import {meter} from "./test-sound.mjs";

export async function testTour({js,click,until,sleep,key},{wait,read,select,observed},minutes) {
  const start=performance.now(),end=start+minutes*60000;
  const slider=(name,value,event="input")=>js(name+".value="+JSON.stringify(value)+";"+name+
    ".dispatchEvent(new Event('"+event+"',{bubbles:true}))");
  const press=async code=>{await key(code,true);await key(code,false);};
  const choose=async name=>{
    const selector='[data-power-action="'+name+'"]';
    await until("!document.querySelector('"+selector+"').disabled");
    await click(selector);
  };
  const allLit=state=>new Set(state.faces).size===3 && new Set(state.upper).size===3;
  const neutral=(await wait(s=>allLit(s) && s.linked)).grips.GripCap;
  await js("("+meter.toString()+")()");
  const resting=observed().metrics.transforms;
  const magnitude=async()=>{
    await sleep(290);
    const samples=[];
    for(let i=0;i<5;i++) {samples.push(await js("rms()"));await sleep(45);}
    return samples.sort((a,b)=>a-b)[2];
  };
  let rounds=0;
  do {
    await select("Pilot");
    await key("ArrowRight",true);
    await wait(s=>s.grips.GripCap[1]<neutral[1]-.01);
    await key("ArrowRight",false);
    await wait(s=>Math.abs(s.grips.GripCap[1]-neutral[1])<1e-5);
    await select("Trailing edges");
    await key("ArrowRight",true);
    await wait(s=>s.grips.GripCap[1]<neutral[1]-.01 && observed().state.roll===1);
    const moved=observed().metrics.transforms;
    for (const side of ["L","R"]) for (const edge of ["Outer","Inner"]) {
      const id="CTRL_TJ_"+edge+"Edge_"+side;
      assert.notDeepEqual(moved[id],resting[id]);
    }
    await key("ArrowRight",false);
    await wait(s=>Math.abs(s.grips.GripCap[1]-neutral[1])<1e-5);
    await wait(()=>observed().state.roll===0);
    assert.deepEqual(observed().metrics.transforms,resting);
    await select("Panel");
    await choose("cold");
    await wait(s=>!s.marks && new Set(s.faces).size===1 && new Set(s.upper).size===1);
    await choose("battery");
    await wait(s=>s.lamps.join("")==="11111");
    await choose("starter");
    await until("!startProgress.disabled");
    await slider("startProgress",50,"change");
    await until("powerRPM.textContent==='27.5%'");
    if (process.env.TEJAS_HOLD==="1") {
      // The operator chooses the duration. Verify that a long inspection
      // neither advances the illustration nor silently consumes fuel.
      const began=performance.now(),finish=began+minutes*60000;
      let samples=0;
      do {
        await sleep(Math.min(5000,Math.max(0,finish-performance.now())));
        assert.deepEqual(await js("[powerPanel.dataset.phase,powerRPM.textContent,powerFuel.textContent,"+
          "startProgress.value,startCue.disabled,document.body.dataset.online]"),
          ["Starting","27.5%","100.0%","50",false,"true"]);
        const seen=read();
        assert.ok(seen.linked && allLit(seen) && seen.lamps.join("")==="11100");
        samples++;
      } while(performance.now()<finish);
      console.error("PASS held midpoint",samples,"checks with full fuel, lamps and connected displays",
        Math.round(performance.now()-began),"ms");
    } else await sleep(3200);
    assert.equal(await js("powerRPM.textContent"),"27.5%");
    await until("!startCue.hidden && !startCue.disabled && startCue.textContent==='Finish start'");
    await click("#startCue");
    await wait(s=>s.lamps.join("")==="10010" && allLit(s));
    await select("Upper panel");
    await until("!startCue.hidden && !startCue.disabled && startCue.textContent==='Check Blender link'");
    await click("#startCue");
    // The link reply can be painted while the command still holds the button disabled.
    const linked="checkStage.textContent.includes('6 screens, 6 grip parts, 5 lamps linked')";
    await until(linked+" && !startCue.hidden && !startCue.disabled && startCue.textContent==='Close check'",8500);
    await click("#startCue");
    await until(linked+" && startCue.hidden");
    await slider("pitBrt",0);
    await wait(s=>new Set(s.faces).size===1 && new Set(s.upper).size===1 && s.marks>0);
    await slider("pitBrt",90);
    await wait(allLit);
    await select("HUD");
    await slider("pitHudLevel",0);
    await wait(s=>!s.marks);
    await slider("pitHudLevel",85);
    await wait(s=>s.marks>0);
    const different=async name=>{
      const before=read().hud;
      await slider("pitSource",name,"change");
      return wait(s=>s.hud!==before && s.marks>0);
    };
    const zero=await different("zero");
    const lost=await different("lost");
    assert.notEqual(zero.upper[2],lost.upper[2]);
    await different("manual");
    await select("Nose lights");
    const effect=async(selector,condition)=>{
      await until("!document.querySelector('"+selector+"').disabled");
      await click(selector);
      await wait(s=>condition(s.effects));
    };
    await effect("[data-sky=\"2\"]",e=>e.sky===2);
    await effect("[data-effect=taxi]",e=>e.nose===1);
    await press("KeyL");
    await wait(s=>s.effects.nose===2);
    await press("KeyL");
    await wait(s=>s.effects.nose===1);
    await effect("[data-effect=taxi]",e=>!e.nose);
    await effect("[data-sky=\"0\"]",e=>!e.sky);
    await slider("soundVolume",12);
    await click("#soundToggle");
    await until("soundPanel.dataset.phase==='on'");
    await select("Pilot");
    const seat=await magnitude();
    await select("Exterior");
    const outside=await magnitude();
    assert.ok(seat>.0001 && outside>seat*1.2,JSON.stringify({seat,outside}));
    // Isolate the motor. A noisy background and the motor together need
    // not have a higher RMS than the background in every short window.
    await choose("cold");
    await wait(s=>s.lamps.join("")==="00000");
    await until("rms()<1e-7");
    await press("KeyC");
    await wait(()=>observed().state.canopyTravel>0);
    const motor=await magnitude();
    assert.ok(motor>.0001,JSON.stringify({motor}));
    await until("document.querySelector('#canopy progress').value===1",6500);
    await wait(()=>observed().state.canopyTravel===1);
    assert.notDeepEqual(observed().metrics.transforms.CTRL_TJ_Canopy,resting.CTRL_TJ_Canopy);
    await until("rms()<1e-7");
    await click("#soundToggle");
    await until("soundPanel.dataset.phase==='off' && meters.at(-1).context.state==='closed'");
    await js("meters.length=0");
    await click("#reset");
    await until("document.querySelector('#canopy progress').value===0 && !startPace.disabled");
    await wait(()=>observed().state.canopyTravel===0);
    await wait(s=>s.linked && s.effects.sky===0 && s.lamps.join("")==="10010" && allLit(s));
    if (++rounds%10===0) console.error("PASS tour",rounds,new Date().toISOString());
  } while (performance.now()<end);
  console.error("PASS tour",rounds,"six-stop reviews with four wing transforms, seat and exterior levels, canopy and reset",Math.round(performance.now()-start),"ms");
}
