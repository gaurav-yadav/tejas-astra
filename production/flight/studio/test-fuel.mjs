import assert from "node:assert/strict";

// Run at browser time. RPM change, low warning, depletion, shutdown,
// rejected restart and refilling are all observed through the public UI.
export async function fuelTest({js,until,click,shot,sleep},{wait,select},duration) {
  const start=performance.now(), end=start+duration*60000;
  await until("!startPace.disabled");
  await js("startPace.value='0';startPace.dispatchEvent(new Event('change'))");
  await until("powerPanel.dataset.review==='0'");
  const phase=(name,ms=9000)=>until("powerPanel.dataset.phase==='"+name+"'",ms);
  const action=name=>click('[data-power-action="'+name+'"]');
  const throttle=percent=>js("pitThrottle.value="+percent+";pitThrottle.dispatchEvent(new Event('input',{bubbles:true}))");
  const cases=[100,0,50,0,25,0,75,0];
  let rounds=0, samples=0;
  while(performance.now()<end) {
    await select(rounds%2?"Pilot":"Panel");
    const pct=cases[rounds%cases.length];
    await throttle(pct);
    await phase(pct?"Running":"Idle");
    await wait(s=>s.lamps.join("")==="10010");
    let fuel=100, low=false, count=0;
    for(;;) {
      const [current,phaseName,alert]=await js(`[parseFloat(powerFuel.textContent.replace('<','')),
        powerPanel.dataset.phase,document.querySelector('[data-power-lamp=fuelLamp]').hasAttribute('data-lit')]`);
      assert.ok(current>=0 && current<=fuel,"Fuel must not increase");
      assert.ok(++count<1400,"No progress on fuel bar");
      samples++;
      fuel=current;
      if (alert && !low) {
        low=true;
        assert.ok(fuel<=15);
        await wait(s=>s.lamps.join("")==="11011");
        if(!rounds) await shot("low-fuel",1400,1180);
      }
      if (phaseName==="Battery only") break;
      if (performance.now()>=end) {
        console.error("PASS fuel test",rounds,"complete depletion cycles,",samples,"samples plus final partial cycle",fuel,"% remaining",Math.round(performance.now()-start),"ms");
        return;
      }
      await sleep(1100);
    }
    assert.equal(fuel,0);
    assert.equal(low,true);
    await wait(s=>s.lamps.join("")==="11001");
    assert.ok(await js("document.querySelector('[data-power-action=starter]').disabled"));
    if(!rounds) await shot("empty-fuel",1400,1180);
    await throttle(0);
    await wait(s=>Math.abs(s.grips.PowerGrip[0]-3.207)<.001);
    await action("cold");
    await phase("Cold");
    await wait(s=>s.lamps.join("")==="00000" && new Set(s.faces).size===1);
    await action("battery");
    await phase("Battery only");
    await wait(s=>s.lamps.join("")==="11000");
    await action("starter");
    await phase("Idle");
    await wait(s=>s.lamps.join("")==="10010" && new Set(s.faces).size===3);
    console.error("PASS power depletion",++rounds,"at",pct,"% throttle",samples,"samples",new Date().toISOString());
  }
  console.error("PASS fuel test",rounds,"complete depletion cycles,",samples,"samples",Math.round(performance.now()-start),"ms");
}
