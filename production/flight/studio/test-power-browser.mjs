import assert from "node:assert/strict";

// Continue the live cockpit test with the separate display sequence already on.
export async function testPower({js,click,until,shot,sleep,key}, {snap,wait,read,select}) {
  const action = name => '[data-power-action="'+name+'"]';
  async function press(name) {
    const selector = action(name);
    await until("document.querySelector('"+selector+":enabled')");
    await click(selector);
  }
  const phase = (name,ms=5000) => until("powerPanel.dataset.phase==='"+name+"'",ms);
  const rpm = value => until("powerRPM.textContent==='"+value+".0%'");
  const lamps = (...names) => until(
    "Array.from(document.querySelectorAll('[data-power-lamp][data-lit]'),n=>n.dataset.powerLamp).join(',')===" +
    JSON.stringify(names.join(","))
  );
  const allLamps = () => lamps("cautionLamp","starterLamp","runningLamp","fuelLamp");
  const battery = on => until("document.querySelector('[data-power-action=battery]').getAttribute('aria-pressed')==='"+on+"'");
  const off = () => wait(s=>s.linked && new Set(s.faces).size===1);
  const on = () => wait(s=>s.linked && new Set(s.faces).size===3);
  const grip = x => wait(s=>s.linked && Math.abs(s.grips.PowerGrip[0]-x)<.001);
  async function throttle(percent) {
    await until("!pitThrottle.disabled");
    await js("pitThrottle.value="+percent+";pitThrottle.dispatchEvent(new Event('input',{bubbles:true}))");
    await until("pitThrottleRead.textContent==='"+percent+"%'");
  }

  await until("document.querySelector('#studioExtras #powerPanel')");
  await phase("Idle");
  await on();
  assert.equal(read().view,"Panel");
  await grip(3.207);

  await press("cold");
  await phase("Cold");
  await battery(false);
  await rpm(0);
  await lamps();
  const dark = await off();
  assert.equal(dark.faces.length,3);
  assert.equal(await js("powerFuel.textContent"),"100.0%");
  assert.ok(await js("document.querySelector('[data-power-action=starter]').disabled"));
  await wait(s=>s.lamps.join("")==="00000");
  await snap("PowerOff");

  // Observe the short lamp sweep before waiting on the separate viewport clock.
  const poweredAt = performance.now();
  await press("battery");
  await until("powerStatus.textContent==='Self-test'");
  await allLamps();
  await phase("Battery only");
  await battery(true);
  await lamps("cautionLamp");
  assert.ok(performance.now()-poweredAt >= 700,"One-second self-test ended early");
  await on();

  await press("lampTest");
  await until("powerStatus.textContent==='Lamp test on'");
  await allLamps();
  await wait(s=>s.lamps.join("")==="11111");
  await snap("LampTest");
  await press("lampTest");
  await lamps("cautionLamp");
  await phase("Battery only");

  await until("powerPanel.dataset.review==='1'");
  await throttle(60);
  await press("starter");
  await phase("Starting");
  await until("startPace.disabled && !startProgress.disabled && !startCue.disabled");
  await js("startProgress.value=50;startProgress.dispatchEvent(new Event('change'))");
  await until("powerRPM.textContent==='27.5%'");
  await sleep(3500);
  assert.equal(await js("powerRPM.textContent"),"27.5%");
  await wait(s=>s.lamps.join("")==="11100");
  await until("document.getElementById('read-iasKt').textContent==='0' && pitMode.textContent.includes('ramp')");
  assert.equal(await js("Array.from(document.querySelectorAll('.panelLed'),x=>x.dataset.tone).join(',')"),"green,red,blue,off,off");
  await shot("review",1400,1180);
  await click("#startCue");
  await phase("Running");
  await rpm(82);
  await throttle(0);
  await phase("Idle");
  await rpm(55);
  await until("checkStage.textContent==='Link unchecked' && !startCue.disabled");
  await click("#startCue");
  await until("checkStage.textContent.includes('5 lamps linked') && !startCue.disabled",7000);
  await lamps("runningLamp");
  await until("document.getElementById('read-altFt').textContent==='0'");
  await shot("check-complete",1400,1180);
  await click("#startCue");
  await until("checkStage.textContent.includes('5 lamps linked') && startCue.hidden");
  await press("shutdown");
  await phase("Battery only");
  await until("checkStage.textContent==='Link check inactive' && !startPace.disabled");
  await js("startPace.value='0';startPace.dispatchEvent(new Event('change'))");
  await until("powerPanel.dataset.review==='0'");
  console.error("PASS user-paced startup at half travel beyond three seconds, raised throttle, Blender asset readback and reset");
  const startedAt = performance.now();
  await press("starter");
  await phase("Starting");
  await lamps("cautionLamp","starterLamp");
  await until("parseFloat(powerRPM.textContent)>0 && parseFloat(powerRPM.textContent)<55");
  await phase("Idle",8000);
  assert.ok(performance.now()-startedAt >= 2600,"Three-second start ended early");
  await rpm(55);
  await lamps("runningLamp");
  await grip(3.207);

  await throttle(100);
  await phase("Running");
  await rpm(100);
  await grip(3.262);
  await until("parseFloat(powerFuel.textContent)<100");
  await on();
  await wait(s=>s.lamps.join("")==="10010");
  await snap("FullPower");
  await shot("systems",1400,1180);
  await shot("systems-narrow",390,950);

  await click("#pause");
  await until("document.querySelector('#pause').textContent==='Resume'");
  await sleep(350);
  const frozen=await js("powerFuel.textContent");
  await sleep(800);
  assert.equal(await js("powerFuel.textContent"),frozen);
  assert.ok(await js("document.querySelector('[data-power-action=shutdown]').disabled"));
  await click("#pause");
  await until("powerFuel.textContent!=="+JSON.stringify(frozen));
  await press("shutdown");
  await phase("Stopping");
  await phase("Battery only",7000);
  await rpm(0);
  await battery(true);
  await lamps("cautionLamp");
  await throttle(0);
  await grip(3.207);
  await press("powerDown");
  await phase("Cold");
  await battery(false);
  await lamps();
  await off();

  await press("running");
  await phase("Idle");
  await rpm(55);
  await battery(true);
  await lamps("runningLamp");
  await on();
  await until("!pitMode.textContent.includes('ramp') && document.getElementById('read-iasKt').textContent!=='0'");
  await js("pitSource.value='lost';pitSource.dispatchEvent(new Event('change'))");
  await until("document.getElementById('read-rpmPct').textContent==='—'");
  await sleep(1000);
  assert.equal(await js("document.getElementById('read-rpmPct').textContent"),"—");
  await js("pitSource.value='manual';pitSource.dispatchEvent(new Event('change'))");
  await until("document.getElementById('read-rpmPct').textContent==='55'");
  await press("cold");
  await phase("Cold");
  await off();
  await click("#record");
  await until("recorder.dataset.phase==='recording'");
  assert.ok(await js("document.querySelector('[data-power-action=cold]').disabled"));
  await phase("Cold");
  await key("ArrowRight",true);
  await wait(s=>s.grips.GripCap[1]<-.01);
  await key("ArrowRight",false);
  await wait(s=>Math.abs(s.grips.GripCap[1])<.001);
  await click("#stopTape");
  await until("!playTape.disabled");
  await click("#playTape");
  await until("recorder.dataset.result==='passed'");
  await phase("Cold");
  await off();
  await click("#cycle");
  await until("parseInt(cycleText.textContent)>3");
  await phase("Cold");
  await click("#cycle");
  await until("cycleInfo.hidden");
  await phase("Cold");
  await off();
  await click("#reset");
  await until("!document.querySelector('[data-power-action=cold]').disabled");
  await phase("Idle");
  await lamps("runningLamp");
  console.error("PASS power clock pause, missing readings, power lock during recording, replay parity and reset");
  console.error("PASS studio power presets, display link, lamp tests, start, RPM, throttle grip and shutdown");
}
