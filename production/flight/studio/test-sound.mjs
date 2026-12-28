import assert from "node:assert/strict";
import {testSignal} from "./test-signal.mjs";

// Insert a meter at the destination of this temporary, muted Chrome session.
// This observes the game's graph without a microphone or system audio capture.
export function meter() {
  const connect=AudioNode.prototype.connect;
  window.meters=[];
  AudioNode.prototype.connect=function(target,...rest) {
    if (target===this.context.destination && this.context instanceof AudioContext) {
      const tap=this.context.createAnalyser();
      tap.fftSize=4096;
      connect.call(this,tap);
      connect.call(tap,target);
      window.meters.push(tap);
      return target;
    }
    return connect.call(this,target,...rest);
  };
  window.rms=()=>{
    const tap=window.meters.at(-1);
    const data=new Float32Array(tap.fftSize);
    tap.getFloatTimeDomainData(data);
    return Math.sqrt(data.reduce((sum,x)=>sum+x*x,0)/data.length);
  };
}

export async function testSound({js,click,until,sleep,shot},{select,wait,snap},duration) {
  const start=performance.now(),end=start+duration*60000;
  await until("document.querySelector('#soundPanel')?.dataset.phase==='off'");
  await js("("+meter.toString()+")()");
  await testSignal(js);
  const power=name=>click('[data-power-action="'+name+'"]');
  const phase=name=>until("powerPanel.dataset.phase==='"+name+"'");
  const audio=name=>until("soundPanel.dataset.phase==='"+name+"'");
  const volume=n=>js("soundVolume.value="+n+";soundVolume.dispatchEvent(new Event('input'))");
  const position=name=>click('[data-perspective="'+name+'"]');
  const level=async()=>{
    await sleep(330);
    const readings=[];
    for(let i=0;i<5;i++) {readings.push(await js("rms()"));await sleep(60);}
    return readings.sort((a,b)=>a-b)[2];
  };
  assert.deepEqual(await js("[soundVolume.value,soundPerspective.querySelector('[aria-pressed=true]').dataset.perspective,meters.length]"),["25","auto",0]);
  if (!duration) {
    await js("window.savedAudio=AudioContext;window.AudioContext=class {constructor(){throw Error('Unavailable')}}");
    await click("#soundToggle");
    await audio("error");
    assert.equal(await js("soundToggle.getAttribute('aria-pressed')"),"false");
    await js("window.AudioContext=window.savedAudio");
  }
  await click("#soundToggle");
  await audio("on");
  await until("rms()>.001");
  const seat=await level();
  await select("Exterior");
  const outside=await level();
  assert.ok(outside>seat*1.25,JSON.stringify({outside,seat}));
  await position("seat");
  assert.ok(Math.abs((await level())/seat-1)<.25);
  await select("HUD");
  await position("outside");
  assert.ok(Math.abs((await level())/outside-1)<.25);
  await shot("sound",1440,1160);
  await shot("sound-narrow",390,940);
  await position("auto");
  await volume(0);
  await until("rms()<1e-7");
  await volume(25);
  await until("rms()>.001");
  await click("#pause");
  await audio("muted");
  await until("rms()<1e-7");
  await click("#pause");
  await audio("on");
  await until("rms()>.001");
  await js("Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'))");
  await audio("muted");
  await until("rms()<1e-7");
  await js("delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))");
  await audio("on");
  await until("rms()>.001");
  console.error("PASS auto and manual listening positions, volume, pause and simulated hidden tab",JSON.stringify({seat,outside}));
  await click("#soundToggle");
  await audio("off");
  assert.equal(await js("meters[0].context.state"),"closed");
  await click("#soundToggle");
  await audio("on");
  await until("meters.length===2 && rms()>.001");
  await snap("AudioHUD");
  await power("cold");
  await phase("Cold");
  await until("rms()<1e-7");
  await click("#record");
  await until("recorder.dataset.phase==='recording'");
  await click("#switch-airbrake");
  const travel="document.querySelector('#airbrake progress').value";
  await until(travel+">0 && "+travel+"<1 && rms()>.001");
  await until(travel+"===1 && rms()<1e-7");
  await click("#stopTape");
  await until("!playTape.disabled && soundPanel.dataset.phase==='muted'");
  await click("#playTape");
  await until(travel+">0 && "+travel+"<1 && rms()>.001");
  await until("recorder.dataset.result==='passed' && rms()<1e-7");
  await click("#reset");
  await phase("Idle");
  await until(travel+"===0 && rms()>.001");
  console.error("PASS recorded brake motion, replay, automatic mute and reset");
  let rounds=0;
  do {
    const part=["airbrake","canopy","gear"][rounds%3];
    await select(["Air brakes","Canopy","Underside"][rounds%3]);
    await power("cold");
    await phase("Cold");
    await wait(s=>s.lamps.join("")==="00000");
    await until("rms()<1e-7");
    for (const endpoint of [1,0]) {
      await click("#switch-"+part);
      const fraction="document.querySelector('#"+part+" progress').value";
      await until(fraction+">0 && "+fraction+"<1 && rms()>.001");
      await until(fraction+"==="+endpoint+" && rms()<1e-7",9000);
    }
    await power("battery");
    await phase("Battery only");
    await power("starter");
    await phase("Starting");
    await js("startProgress.value=50;startProgress.dispatchEvent(new Event('change'))");
    await until("powerRPM.textContent==='27.5%' && rms()>.001");
    await click("#startCue");
    await phase("Idle");
    await wait(s=>s.lamps.join("")==="10010");
    await until("rms()>.004");
    assert.equal(await js("meters.filter(m=>m.context.state==='running').length"),1);
    await power("shutdown");
    await phase("Battery only");
    await until("rms()<1e-7");
    rounds++;
    if (rounds%30===0) console.error("PASS sound cycles",rounds,new Date().toISOString());
  } while(performance.now()<end);
  await click("#soundToggle");
  await audio("off");
  assert.ok(await js("meters.every(m=>m.context.state==='closed')"));
  if (!duration) {
    for (const width of [375,631,940,941,1150]) {
      await shot("audio-"+width,width,965);
      assert.ok(await js("soundPanel.scrollWidth<=soundPanel.clientWidth+1"),"Audio overflow at "+width);
    }
    for (let i=0;i<12;i++) {
      await click("#soundToggle");
      await audio("on");
      await click("#soundToggle");
      await audio("off");
      assert.ok(await js("meters.every(m=>m.context.state==='closed')"));
    }
    await click("#soundToggle");
    await audio("on");
    await power("parked");
    await until("rms()>.001");
    await js("window.fetch=async()=>new Response('',{status:410})");
    await audio("offline");
    await until("meters.every(m=>m.context.state==='closed')");
    assert.ok(await js("soundVolume.disabled && soundToggle.disabled"));
    console.error("PASS blocked audio retry, five responsive widths, 12 switches and simulated disconnect");
  }
  console.error("PASS sound",rounds,"round trips with motion, silent rest, start scrub, idle and stop",Math.round(performance.now()-start),"ms");
}
