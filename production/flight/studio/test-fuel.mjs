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
  const sound=process.env.TEJAS_SOUND==="1";
  if (sound) {
    // Count actual envelope attacks on the dedicated alert gain in the
    // temporary test page. All browser audio output is muted by the harness.
    await js(`window.alerts=0;
      const original=AudioNode.prototype.connect;
      AudioNode.prototype.connect=function(next,...args) {
        if (this instanceof OscillatorNode && this.frequency.value===790 && next instanceof GainNode) {
          const attack=next.gain.linearRampToValueAtTime.bind(next.gain);
          next.gain.linearRampToValueAtTime=(peak,t)=>{window.alerts++;return attack(peak,t);};
        }
        return original.call(this,next,...args);
      };`);
    await click("#soundToggle");
    await until("soundPanel.dataset.phase==='on'");
    await action("lampTest");
    await wait(s=>s.lamps.join("")==="11111");
    await action("lampTest");
    await wait(s=>s.lamps.join("")==="10010");
    assert.equal(await js("window.alerts"),0);
    console.error("PASS lamp test without a low-fuel sound");
  }
  const cases=[100,0,50,0,25,0,75,0];
  let rounds=0, samples=0;
  while(performance.now()<end) {
    await select(rounds%2?"Pilot":"Panel");
    const pct=cases[rounds%cases.length];
    await throttle(pct);
    await phase(pct?"Running":"Idle");
    await wait(s=>s.lamps.join("")==="10010");
    let fuel=100, low=false, count=0, lastDrop=performance.now();
    for(;;) {
      // Sample lamp, alert count and fuel together. A warning can start
      // between separate browser requests.
      const [current,phaseName,alert,online,attacks]=await js(`[parseFloat(powerFuel.textContent.replace('<','')),
        powerPanel.dataset.phase,document.querySelector('[data-power-lamp=fuelLamp]').hasAttribute('data-lit'),
        document.body.dataset.online,window.alerts]`);
      assert.equal(online,"true","The bench disconnected during depletion");
      if (sound) {
        // At the beginning of a fresh start the one-second lamp test has
        // already ended. A sustained warning must not generate more attacks.
        assert.equal(attacks,rounds+Number(alert),"Low fuel must sound exactly once");
      }
      assert.ok(current>=0 && current<=fuel,"Fuel must not increase");
      // Even the slowest synthetic rate moves one displayed tenth per second.
      const now=performance.now();
      assert.ok(now-lastDrop<15000,"Fuel display stopped advancing");
      if (current<fuel) lastDrop=now;
      assert.ok(++count<1400,"Depletion exceeded the sample budget");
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
        assert.ok(rounds>0,"No complete depletion, shutdown and restart cycle. Check progress and the test duration.");
        console.error("PASS fuel test",rounds,"complete depletion cycles,",samples,"samples plus final partial cycle",fuel,"% remaining",Math.round(performance.now()-start),"ms");
        return;
      }
      await sleep(1100);
    }
    assert.equal(fuel,0);
    assert.equal(low,true);
    if (sound) console.error("PASS one alert through empty bar and shutdown, cycle",rounds+1);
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
  assert.ok(rounds>0,"No complete depletion, shutdown and restart cycle.");
  console.error("PASS fuel test",rounds,"complete depletion cycles,",samples,"samples",Math.round(performance.now()-start),"ms");
}
