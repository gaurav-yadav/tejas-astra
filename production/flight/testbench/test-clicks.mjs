import assert from "node:assert/strict";
import {appendFileSync} from "node:fs";
import {root} from "./channel.mjs";
export async function clicks({click,js,until,key,call,shot,sleep},minutes=0) {
  assert.ok(Number.isInteger(minutes) && minutes>=0 && minutes<=180);
  const file=root+".research/phase3-ui/bezel-"+Date.now()+".jsonl";
  const start=performance.now();
  const log=(status,rounds)=>appendFileSync(file,JSON.stringify({status,rounds,
    utc:new Date().toISOString(),seconds:Math.round((performance.now()-start)/1000)})+"\n");
  console.log(file);
  log("started",0);
  await js("window.q=s=>document.querySelector(s)");
  const press=async code=>{await key(code,true);await key(code,false);};
  const hit=async name=>{
    const [x,y,top]=await js(`(()=>{
      const t=q("#hot-${name}"),r=t.getBoundingClientRect();
      const x=r.x+r.width/2,y=r.y+r.height/2;
      return [x,y,document.elementFromPoint(x,y)?.id]
    })()`);
    assert.equal(top,"hot-"+name);
    for (const type of ["mousePressed","mouseReleased"]) {
      await call("Input.dispatchMouseEvent",{type,x,y,button:"left",buttons:Number(type==="mousePressed"),clickCount:1});
    }
  };
  const point=n=>until("!q('#routeStrip').hidden && q('#routeFix').textContent.startsWith('"+n+" / 5')");
  await until("q('#pitPlate').classList.contains('ready')");
  assert.equal(await js("document.querySelectorAll('#pitPlate [data-command]').length"),30);
  const faces=["left","centre","right","status","route"];
  const names=["Flight","Heading","Engine","Status","Route"];
  for(let i=0;i<Math.max(minutes,1);i++) {
    await call("Emulation.setDeviceMetricsOverride",{width:[1440,1100,820,680,390,320][i%6],height:1140,deviceScaleFactor:1,mobile:false});
    if(!i) {
      await click("#pitFind");
      await shot("bezel",1440,1080);
      await click("#pitFind");
    }
    await press("KeyN");
    await until(`q('[data-lab="night"]').getAttribute('aria-pressed')==='true'`);
    await hit("night");
    await until(`q('[data-lab="night"]').getAttribute('aria-pressed')==='false'`);
    await key("KeyT",true);
    await until("q('#lamp0').textContent==='Lamp test'");
    await key("KeyT",false);
    await until("q('#lamp0').textContent==='Power on'");
    await press("KeyU");
    await until("q('#combiner').hidden");
    await hit("hudPower");
    await until("!q('#combiner').hidden");
    await press("KeyP");
    await until("q('#lamp0').textContent==='Power off'");
    await press("Digit3");
    await hit("panelPower");
    await until("q('#lamp0').textContent==='Power on' && q('#routeStrip').hidden");
    await press("KeyR");
    await point(1);
    await press("Digit4");
    await point(4);
    await press("BracketLeft");
    await point(3);
    await press("BracketRight");
    await point(4);
    await click("#switch-gear");
    await until("q('#lamp2').textContent==='Gear moving'");
    await click("#pause");
    await until("q('#switch-gear').disabled");
    await sleep(140);
    const before=await js("q('#gear progress').value");
    for(const side of ["left","centre","right"]) {
      for(let j=0;j<5;j++) {
        await hit(side+"-"+faces[j]);
        await until("q('#hot-"+side+"').getAttribute('aria-label').endsWith('"+names[j]+"')");
      }
    }
    for(let j=1;j<=5;j++) {await hit("point-"+j);await point(j);}
    await hit("next");await point(1);
    await hit("prev");await point(5);
    assert.equal(await js("q('#gear progress').value"),before);
    if(!i) {
      await shot("paused-pages",1440,1100);
      await click('[data-tab="bindings"]');
      await js("q('.panelKeys').open=true");
      await shot("shortcuts",1350,1180);
      await click('[data-tab="cockpit"]');
    }
    await click("#reset");
    await until("q('#lamp2').textContent==='Gear down' && !q('#switch-gear').disabled && q('#routeStrip').hidden");
    if (i%5===0) log("running",i+1);
    if (minutes) await sleep(Math.max(0,60000*(i+1)-(performance.now()-start)));
  }
  log("passed",minutes||1);
  console.log("PASS Lua overlay and keyboard, all 15 page selectors, 5 points, both directions and paused animation");
}
