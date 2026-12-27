// Observe the actual matrix responses after browser input and Lua callbacks.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {join} from "node:path";

export async function testLive({click,key,until,js,call,shot,sleep}, folder) {
  const observation=join(folder,"observed.json");
  let seq=0;
  async function read(field,value,after=seq) {
    const deadline=performance.now()+9000;
    let data;
    do {
      data=JSON.parse(readFileSync(observation));
      if (data.seq>after && data.state[field]===value) {
        seq=data.seq;
        return data.metrics.transforms;
      }
      await sleep(35);
    } while(performance.now()<deadline);
    throw Error(field+" "+value+" timed out at "+JSON.stringify(data.state));
  }
  await js("window.q=s=>document.querySelector(s)");
  const base=await read("pitch",0);
  for(const [code,field,value,part] of [
    ["ArrowDown","pitch",1,"CTRL_TJ_InnerEdge_L"],["ArrowRight","roll",1,"CTRL_TJ_OuterEdge_R"],
    ["KeyZ","yaw",-1,"CTRL_TJ_FinRear"],["KeyD","steer",1,"CTRL_TJ_FrontCarrier"]]) {
    await key(code,true);
    const applied=await read(field,value);
    assert.notDeepEqual(applied[part],base[part]);
    await key(code,false);
    assert.deepEqual(await read(field,0),base);
  }
  // An independent device can move without taking control of this viewport.
  const shadow=await js(`(async()=>{
    const send=async data=>(await fetch("/device",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)})).json();
    const {id}=await send({op:"open",panel:true});
    const result=await send({id,op:"step",ticks:1,events:[[3051,-1]]});
    await send({id,op:"close"});
    return result.pitch;
  })()`);
  assert.equal(shadow,-1);
  assert.equal(JSON.parse(readFileSync(join(folder,"pose.json"))).state.pitch,0);
  await click("#switch-gear");
  await click("#switch-canopy");
  await click("#switch-airbrake");
  const moved=await read("gearTravel",1);
  for (const name of ["CTRL_TJ_MainSupport_L","CTRL_TJ_Canopy","SM_TJ_AirBrake_R"])
    assert.notDeepEqual(moved[name],base[name]);
  await click("#reset");
  assert.deepEqual(await read("gearTravel",0),base);
  await click('[data-tab="bindings"]');
  await js(`window.stickTest={index:0,id:"Visual review",connected:true,axes:[.5],buttons:[]};
    Object.defineProperty(navigator,'getGamepads',{value:()=>[stickTest]})`);
  await click("#scan");
  await js("q('#map3051').value='0'");
  await click("#enablePad");
  const stick=await read("pitch",.5);
  assert.notDeepEqual(stick.CTRL_TJ_OuterEdge_L,base.CTRL_TJ_OuterEdge_L);
  await js("stickTest.connected=false");
  assert.deepEqual(await read("pitch",0),base);
  console.error("PASS Chrome keys, switches and mock stick → Lua → Blender transforms, release, reset and disconnect");
  await click('[data-tab="cockpit"]');
  await click("#record");
  await until("q('#recorder').dataset.phase==='recording'");
  await click("#switch-airbrake");
  const openBrake=await read("airbrakeTravel",1);
  await click("#stopTape");
  await until("!q('#playTape').disabled");
  await click("#reset");
  assert.deepEqual(await read("airbrakeTravel",0),base);
  await click("#playTape");
  await until("q('#recorder').dataset.result==='passed'");
  assert.deepEqual(await read("airbrakeTravel",1),openBrake);
  await click("#reset");
  assert.deepEqual(await read("airbrakeTravel",0),base);
  // The browser checks every Lua tick. Sample the renderer at held endpoints,
  // since a viewport can skip delivery of intermediate display frames.
  await click("#cycle");
  for(const [frame,field,part] of [
    [73,"canopyTravel","CTRL_TJ_Canopy"],[337,"gearTravel","CTRL_TJ_MainSupport_L"],
    [601,"airbrakeTravel","SM_TJ_AirBrake_R"]]) {
    await until("parseInt(q('#cycleText').textContent)>="+frame,22000);
    const endpoint=await read(field,1);
    assert.deepEqual(endpoint[part],moved[part]);
  }
  await until("q('#verdict').dataset.result==='passed'",8000);
  assert.deepEqual(await read("airbrakeTravel",0),base);
  console.error("PASS saved brake replay and full 673-frame bench cycle with three Blender endpoint checks and neutral return");
  await click("#cycle");
  await until("!q('#switch-light').disabled");
  await click("#switch-light");
  await read("light",1);
  // Heartbeats keep a static pose live, even when there is no movement.
  await sleep(7000);
  assert.equal(JSON.parse(readFileSync(observation)).state.light,1);
  // Simulate a vanished browser with no pagehide or close request.
  await js(`window.actualFetch=window.fetch;
    window.fetch=(url,init)=>JSON.parse(init.body).op==="pulse"
      ? new Promise(()=>{}) : actualFetch(url,init)`);
  assert.deepEqual(await read("light",0),base);
  await click("#switch-gear");
  await until("document.body.dataset.online==='false'");
  await click("#retry");
  await sleep(500);
  await until("document.body?.dataset.online==='true'");
  await click("#switch-light");
  await read("light",1);
  await click("#reset");
  assert.deepEqual(await read("light",0),base);
  console.error("PASS idle hold, silent browser loss, neutral release, reconnect and new session control");
  const page=new URL("../../evidence/mac-live-04/review.html",import.meta.url);
  await call("Page.navigate",{url:page.href});
  await until("document.querySelector('#views button') && document.querySelector('#poses button')");
  await until("document.querySelectorAll('#stage img').length===2 && Array.from(document.querySelectorAll('#stage img')).every(i=>i.naturalWidth>0)");
  await shot("review-wide",1440,980);
  await click("#pair");
  await shot("review-mobile",390,960);
  let count=0;
  for (let i=0;i<10;i++) {
    await js("document.querySelectorAll('#views button')["+i+"].click()");
    const n=await js("document.querySelectorAll('#poses button').length");
    for (let j=0;j<n;j++) {
      await js("document.querySelectorAll('#poses button')["+j+"].click()");
      await until("document.querySelectorAll('#stage img').length===2 && Array.from(document.querySelectorAll('#stage img')).every(i=>i.complete && i.naturalWidth>0)");
      count++;
    }
  }
  assert.equal(count,46);
  await click("#motion summary");
  await until("document.querySelector('#motion video').readyState>=1");
  await click("#motor");
  await until("document.querySelector('#motion video').currentTime>.25");
  await click("#motor");
  await js("document.querySelector('#filmPos').value=96;document.querySelector('#filmPos').dispatchEvent(new Event('input'))");
  await until("document.querySelector('#frameNo').textContent==='097 / 193'");
  await click("#back");
  await until("!document.querySelector('#motion video').seeking && document.querySelector('#frameNo').textContent==='096 / 193'");
  await click("#ahead");
  await until("!document.querySelector('#motion video').seeking && document.querySelector('#frameNo').textContent==='097 / 193'");
  console.error("PASS second session isolation, all 46 viewer selections, video playback, seek and frame stepping");
}
