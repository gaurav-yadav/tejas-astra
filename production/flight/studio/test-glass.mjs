import assert from "node:assert/strict";

// The browser remains on Panel throughout. The 3D view selects a camera
// independently, so a frozen overlay cannot hide behind a tab change.
export async function testGlass({js,click,until,sleep,key,shot},{wait,snap,read,select},duration) {
  const start=performance.now(), stop=start+duration*60000;
  const source=name=>js("pitSource.value="+JSON.stringify(name)+";pitSource.dispatchEvent(new Event('change'))");
  const value=(id,n)=>js(id+".value="+n+";"+id+".dispatchEvent(new Event('input',{bubbles:true}))");
  const selectCase=async name=>{
    const was=read().hud;
    await source(name);
    return wait(s=>s.hud!==was && s.marks>0);
  };
  const lit=s=>s.marks>0 && s.marks<22000 && new Set(s.faces).size===3 && new Set(s.upper).size===3;
  await wait(lit);
  await snap("SeatLit");
  await select("Panel");
  await snap("PanelSix");
  await select("Upper panel");
  await snap("Upper");
  await click("#startCue");
  await until("checkStage.textContent.includes('6 screens')",8000);
  await snap("UpperCheck");
  await click("#startCue");
  await select("HUD");
  const base=await wait(lit);
  await snap("ClearHUD");
  await click('[data-lab="hudPower"]');
  await wait(s=>s.marks===0 && new Set(s.upper).size===3);
  await snap("Outside");
  await click('[data-lab="hudPower"]');
  await wait(s=>s.hud===base.hud);
  for (const [code,name] of [["ArrowRight","Right"],["ArrowLeft","Left"]]) {
    await key(code,true);
    await wait(s=>s.hud!==base.hud && s.upper[0]!==base.upper[0] && s.faces[0]!==base.faces[0]);
    await snap("Glass"+name);
    await key(code,false);
    await wait(s=>s.hud===base.hud && s.upper[0]===base.upper[0]);
  }
  await value("pitBrt",0);
  await wait(s=>s.hud===base.hud && new Set(s.upper).size===1 && new Set(s.faces).size===1);
  await value("pitBrt",90);
  await wait(lit);
  await value("pitHudLevel",0);
  await wait(s=>!s.marks && new Set(s.upper).size===3);
  await value("pitHudLevel",85);
  await wait(s=>s.hud===base.hud);
  await selectCase("climb");
  const zero=await selectCase("zero");
  await snap("ZeroHUD");
  const loss=await selectCase("lost");
  assert.notEqual(zero.upper[0],loss.upper[0]);
  assert.notEqual(zero.upper[2],loss.upper[2]);
  await snap("LossHUD");
  await select("Upper panel");
  await snap("UpperLost");
  await click("#ack");
  assert.equal(read().hud,loss.hud);
  await selectCase("partial");
  await snap("Partial");
  const level=await selectCase("level");
  await select("Panel");
  await click('[data-lab="night"]');
  await wait(s=>s.hud!==level.hud && s.upper[0]!==level.upper[0] && s.faces[0]!==level.faces[0]);
  await click('[data-sky="2"]');
  await wait(s=>s.effects.sky===2);
  await snap("SixNight");
  await select("HUD");
  await snap("NightHUD");
  await click('[data-lab="night"]');
  await click('[data-sky="0"]');
  await wait(s=>s.hud===level.hud && s.effects.sky===0);
  await select("Panel");
  await click('[data-power-action="cold"]');
  await wait(s=>s.marks===0 && new Set(s.upper).size===1 && new Set(s.faces).size===1);
  await snap("SixDark");
  await click('[data-power-action="running"]');
  await wait(s=>lit(s) && s.hud===level.hud);
  await snap("SixRestored");
  console.error("PASS six faces, independent HUD and panel lighting, roll both ways, missing vs zero, cold and restore");
  if (!duration) return;
  const known=new Map();
  const presets=["climb","descent","approach","zero","partial","lost","level"];
  let count=0;
  while (performance.now()<stop) {
    const at=performance.now(), preset=presets[count%presets.length];
    await select(count%2?"Pilot":"HUD");
    const reading=await selectCase(preset);
    const actual=[...reading.faces,...reading.upper,reading.hud,reading.marks];
    if (known.has(preset)) assert.deepEqual(actual,known.get(preset),preset);
    else known.set(preset,actual);
    if (++count%100===0) console.error("PASS display comparisons",count,new Date().toISOString());
    await sleep(Math.max(0,Math.min(stop,at+3200)-performance.now()));
  }
  console.error("PASS display comparisons",count,"at seven presets",Math.round(performance.now()-start),"ms");
}
