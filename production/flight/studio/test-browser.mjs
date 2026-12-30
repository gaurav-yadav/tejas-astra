import assert from "node:assert/strict";
import {join} from "node:path";
import {existsSync,writeFileSync,readFileSync,copyFileSync} from "node:fs";
import {views,cameraNames,c08Views} from "../testbench/web/studio.mjs";

export async function testLive({js,click,until,shot,sleep,key},folder) {
  const file=join(folder,"studio.json");
  const read=()=>JSON.parse(readFileSync(file));
  async function wait(condition) {
    const end=Date.now()+8000;
    while (Date.now()<end) {
      if (existsSync(file) && condition(read())) return read();
      await sleep(55);
    }
    throw Error("Studio timeout "+condition+" at "+JSON.stringify(read()));
  }
  async function select(name) {
    await js('studioView.value='+JSON.stringify(name)+';studioView.onchange()');
    await wait(s=>s.view===name);
    await until("studioPanel.dataset.phase==='ready'");
  }
  async function snap(name) {
    if(readFileSync(join(folder,"ready"),"utf8")!=="viewport") return;
    await sleep(1250);
    const request=join(folder,"snap.json");
    writeFileSync(request,"{}");
    await wait(()=>!existsSync(request));
    const output=process.env.TEJAS_PIXEL_FOLDER || join(folder,"..");
    copyFileSync(join(folder,"viewport.png"),join(output,name+".png"));
  }
  await until("document.querySelector('#studioPanel')");
  const revision = process.env.TEJAS_AIRCRAFT;
  const art = cameraNames(revision).length > views.length;
  await until("document.querySelector('.pitPhoto').naturalWidth === 1552");
  assert.deepEqual(await js(`(() => {
    const image = document.querySelector(".pitPhoto");
    return [new URL(image.currentSrc).pathname, image.naturalHeight, document.querySelector("#aircraftName").textContent];
  })()`),[art ? `/pilot-${revision.toLowerCase()}.webp` : "/pilot.webp",873,art ? `LA-5097 · ${revision}` : "LA-5097"]);
  const base=await wait(s=>s.linked && new Set(s.faces).size===3);
  assert.equal(base.view,"Pilot");
  const duration=Number(process.env.TEJAS_MINUTES||0);
  if (process.env.TEJAS_TOUR==="1") {
    const {testTour}=await import("./test-tour.mjs");
    const observed=()=>JSON.parse(readFileSync(join(folder,"observed.json")));
    return testTour({js,click,until,sleep,key},{wait,read,select,observed},duration);
  }
  if (process.env.TEJAS_SOUND==="1" && process.env.TEJAS_FUEL!=="1") {
    const {testSound}=await import("./test-sound.mjs");
    return testSound({js,click,until,sleep,key,shot},{wait,snap,read,select},duration);
  }
  if (process.env.TEJAS_GLASS==="1") {
    const {testGlass}=await import("./test-glass.mjs");
    return testGlass({js,click,until,sleep,key,shot},{wait,snap,read,select},duration);
  }
  if (process.env.TEJAS_EFFECTS==="1") {
    const {testEffects}=await import("./test-effects.mjs");
    return testEffects({js,click,until,shot,sleep,key},{snap,wait,read,select},duration);
  }
  if (duration && process.env.TEJAS_FUEL==="1") {
    const {fuelTest}=await import("./test-fuel.mjs");
    return fuelTest({js,until,click,shot,sleep},{wait,select},duration);
  }
  if (duration) {
    const begin=performance.now();
    const end=begin+duration*60000;
    let rounds=0;
    const actions=["ArrowRight","ArrowLeft","ArrowUp","ArrowDown"];
    const observed=()=>JSON.parse(readFileSync(join(folder,"observed.json")));
    const neutral=observed().metrics.transforms;
    while(performance.now()<end) {
      const at=performance.now();
      const code=actions[rounds%4];
      await select(views[(rounds+1)%views.length]);
      await key(code,true);
      await wait(s=>Math.hypot(...s.grips.GripCap.map((v,i)=>v-base.grips.GripCap[i]))>.01 &&
        s.faces[0]!==base.faces[0] && s.linked);
      assert.notDeepEqual(observed().metrics.transforms.CTRL_TJ_InnerEdge_L,neutral.CTRL_TJ_InnerEdge_L);
      await key(code,false);
      await wait(s=>Math.hypot(...s.grips.GripCap.map((v,i)=>v-base.grips.GripCap[i]))<1e-5 &&
        s.faces[0]===base.faces[0] && s.linked);
      assert.deepEqual(observed().metrics.transforms,neutral);
      if (rounds%15===14) {
        await click("#cold");
        await wait(s=>new Set(s.faces).size===1);
        await click("#start");
        await until("sequence.dataset.stage==='2'",9000);
        await wait(s=>s.faces[0]===base.faces[0]);
      }
      rounds++;
      if(rounds%60===0) console.error("PASS studio endurance",rounds,"at",new Date().toISOString());
      await sleep(Math.max(0,Math.min(end,at+5000)-performance.now()));
    }
    console.error("PASS studio endurance",rounds,"camera, grip, surface, texture and return cycles",Math.round(performance.now()-begin),"ms");
    if(readFileSync(join(folder,"ready"),"utf8")==="viewport") await snap("Endurance");
    return;
  }
  await shot("camera",1400,1080);
  await snap("Pilot");
  const cameras=cameraNames(revision);
  const menu = await js("[...studioView.options].map(o=>o.value)");
  if (revision==="V92" || revision==="V93") {
    assert.equal(menu[0],"Pilot");
    assert.deepEqual([...menu].sort(),[...cameras].sort());
    assert.deepEqual(await js("[...studioView.children].map(g=>g.children.length)"),[5,9,12,11,10,revision==="V93"?12:10,9,4,4]);
  } else assert.deepEqual(menu,cameras);
  const eyes=new Set();
  for (const name of cameras.slice(1)) {
    await select(name);
    if (!views.includes(name)) {
      const {lens,clip,eye}=read().c08;
      assert.ok(clip>0 && clip<.002 && lens>=(name==="Vacant seat"?8:13) && lens<=41);
      assert.ok(eye.length===3 && eye.every(Number.isFinite));
      eyes.add(eye.join(","));
      if (!c08Views.includes(name)) {
        const selected=await js("studioView.value");
        assert.equal(selected,name);
        const data=read();
        assert.equal(data.view,selected);
        await shot("selected-"+name.toLowerCase().replaceAll(" ","-"),1400,1080);
        console.error("STUDIO ANGLE",JSON.stringify({revision,selected,view:data.view,eye,clip,lens}));
      }
    } else if (views.indexOf(name)<6) await snap(name.replaceAll(" ","-"));
  }
  assert.equal(eyes.size,cameras.length-views.length);
  await select("Panel");
  await key("ArrowRight",true);
  await wait(s=>s.grips.GripCap[1]<base.grips.GripCap[1]-.01);
  await snap("Roll");
  await key("ArrowRight",false);
  await wait(s=>Math.abs(s.grips.GripCap[1]-base.grips.GripCap[1])<1e-5);
  for(const camera of ["Pilot","Panel"]) {
    await select(camera);
    await key("ArrowUp",true);
    await wait(s=>s.grips.GripCap[0]>base.grips.GripCap[0]+.01);
    await snap(camera+"Forward");
    await key("ArrowUp",false);
    await wait(s=>Math.abs(s.grips.GripCap[0]-base.grips.GripCap[0])<1e-5);
  }
  await click("#cold");
  await wait(s=>new Set(s.faces).size===1);
  await snap("Cold");
  await click("#start");
  await until("sequence.dataset.stage==='2'");
  await wait(s=>new Set(s.faces).size===3);
  await snap("Restart");
  await shot("narrow",390,920);
  const {testPower}=await import("./test-power-browser.mjs");
  await testPower({js,click,until,shot,sleep,key},{snap,wait,read,select});
  console.error("PASS "+cameras.length+" camera presets, three distinct Blender textures, stick motion and return, cold and start");
}
