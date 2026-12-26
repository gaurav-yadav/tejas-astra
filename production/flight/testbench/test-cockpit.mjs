import { integration } from "./test-integration.mjs";
import assert from "node:assert/strict";
export async function testCockpit({click,js,until,shot,key,call,sleep}) {
  await js("window.q=selector=>document.querySelector(selector)");
  const read=(id,value)=>until("q('#"+id+"').textContent==="+JSON.stringify(value));
  const change=(id,value)=>js(`q('#${id}').value=${JSON.stringify(value)};
    q('#${id}').dispatchEvent(new Event(q('#${id}').tagName==='SELECT'?'change':'input'))`);
  const mouse=async (id,sx,sy,dx,dy,verify)=>{
    const [x,y]=await js(`(()=>{const r=q('#${id}').getBoundingClientRect();return [r.x+r.width*${sx},r.y+r.height*${sy}]})()`);
    const move=(type,x,y)=>call("Input.dispatchMouseEvent",{type,x,y,button:"left",buttons:type==="mouseReleased"?0:1,clickCount:1});
    await move("mousePressed",x,y);
    await move("mouseMoved",x+dx,y+dy);
    await verify();
    await move("mouseReleased",x+dx,y+dy);
  };
  await until("!q('#cockpit').hidden && q('.pitPhoto').naturalWidth===1552 && q('#pitPlate').classList.contains('ready')");
  await read("read-iasKt","120");
  await shot("panel",1440,980);
  await read("lamp0","Power on");
  await read("lamp1","Data OK");
  await read("lamp2","Gear down");
  await mouse("testLights",.5,.5,0,0,async()=>{
    await read("lamp0","Lamp test");
    assert.equal(await js("q('#pitLamps [data-tone=off]')"),null);
    await shot("lamp-test",1440,1040);
  });
  await read("lamp0","Power on");
  await change("pitSource","partial");
  await read("lamp1","Partial loss");
  await shot("partial",1440,1040);
  await click("#hot-ack");
  await read("ack","ACK ✓");
  assert.equal(await js("q('#lamp1').dataset.tone"),"amber");
  await change("pitSource","lost");
  await read("lamp1","Signal lost");
  assert.equal(await js("q('#lamp1').dataset.tone"),"red");
  await click("#ack");
  await read("ack","ACK ✓");
  await change("pitSource","restored");
  await read("lamp1","Data OK");
  await change("pitSource","manual");
  await click("#pitFind");
  await shot("find",1280,920);
  await click("#pitFind");
  await key("ArrowRight",true);
  await read("read-bankDeg","45°");
  await key("ArrowRight",false);
  await read("read-bankDeg","0°");
  await mouse("pitStick",.7,.7,0,0,()=>read("read-pitchDeg","8°"));
  await read("read-pitchDeg","0°");
  await change("pitThrottle",75);
  await read("read-iasKt","270");
  await read("read-rpmPct","89");
  await mouse("hot-brightness",.5,.5,0,55,()=>read("pitBrtRead","40%"));
  await change("pitBrt",100);
  await read("pitBrtRead","100%");
  await click("#hot-left");
  await until("!q('#pitZoom').hidden");
  await change("pitSource","climb");
  await read("read-pitchDeg","12°");
  await shot("flight",1280,920);
  await click('[data-page="right"]');
  await until("q('#pitDetail').getAttribute('aria-label')==='left · Engine'");
  await click('[data-seat="right"]');
  await click('[data-page="status"]');
  await shot("status",1280,920);
  await click('[data-seat="left"]');
  await until("q('#pitDetail').getAttribute('aria-label')==='left · Engine'");
  await click('[data-seat="panel"]');
  await click("#hot-centre-left");
  await click("#hot-centre");
  await until("q('#pitDetail').getAttribute('aria-label')==='centre · Flight'");
  await click('[data-page="route"]');
  await until("!q('#routeStrip').hidden");
  await read("routeFix","1 / 5 · APRON");
  await click("#routePrev");
  await read("routeFix","5 / 5 · BAY");
  await click("#routeNext");
  await until("!q('#routeStrip').hidden");
  await read("routeFix","1 / 5 · APRON");
  await click('[data-seat="panel"]');
  await click("#hot-point-3");
  await read("routeFix","3 / 5 · LAKE");
  await click("#hot-next");
  await read("routeFix","4 / 5 · RIDGE");
  await click("#hot-prev");
  await click("#hot-left-route");
  await click("#hot-left");
  await read("routeFix","3 / 5 · LAKE");
  await shot("route",1440,1000);
  await shot("route-mobile",320,870);
  await click('[data-seat="hud"]');
  await until("!q('#pitHud').hidden && !q('#combiner').hidden && q('#pitHud img').naturalWidth===960");
  await shot("hud",1440,980);
  assert.match(await js("q('#combiner').getAttribute('aria-label')"),/heading 355°.*speed 286.*pitch \+12.*bank \+15/);
  await click('[data-lab="hudPower"]');
  await until("q('#combiner').hidden && !q('#pit-left').hidden");
  await click('[data-lab="hudPower"]');
  await until("!q('#combiner').hidden");
  await change("pitHudLevel",30);
  await until("q('#combiner').style.opacity==='0.3'");
  await change("pitHudLevel",100);
  await until("q('#combiner').style.opacity==='1'");
  await shot("hud-mobile",390,844);
  await change("pitSource","partial");
  assert.match(await js("q('#combiner').getAttribute('aria-label')"),/heading 000°.*vertical speed —/);
  await change("pitSource","lost");
  await read("read-iasKt","—");
  await shot("hud-lost",1280,920);
  assert.match(await js("q('#combiner').getAttribute('aria-label')"),/heading —.*bank —/);
  await change("pitSource","zero");
  await read("read-iasKt","0");
  assert.match(await js("q('#combiner').getAttribute('aria-label')"),/heading 000°.*speed 0.*bank 0/);
  await change("pitSource","manual");
  await read("read-iasKt","270");
  await click('[data-seat="panel"]');
  await click("#hot-panelPower");
  await until("q('#pit-left').hidden");
  assert.equal(await js("q('#hot-point-1').disabled"),true);
  await read("routeFix","—");
  await read("lamp0","Power off");
  await shot("power-off",1280,1030);
  assert.ok(await js("q('#testLights').disabled && q('#combiner').hidden"));
  await change("pitThrottle",80);
  await read("pitThrottleRead","80%");
  await read("read-iasKt","—");
  await change("pitThrottle",75);
  await read("pitThrottleRead","75%");
  await read("read-iasKt","—");
  await click('[data-lab="panelPower"]');
  await read("read-iasKt","270");
  await read("routeFix","3 / 5 · LAKE");
  await click("#switch-gear");
  await until("q('#leg-nose').textContent==='transit'");
  await change("pitSource","partial");
  await read("lamp2","Gear moving · 1 unknown");
  await shot("mixed-gear",1440,1080);
  await change("pitSource","manual");
  await read("lamp2","Gear moving");
  await click("#pause");
  await until("q('#switch-gear').disabled");
  await change("pitSource","partial");
  await read("lamp2","Gear moving · 1 unknown");
  await shot("mixed-gear",1440,1080);
  await change("pitSource","manual");
  await read("lamp2","Gear moving");
  await click("#pause");
  await until("q('#leg-nose').textContent==='up'");
  await click("#hot-night");
  await until(`q('[data-lab="night"]').getAttribute('aria-pressed')==='true'`);
  await shot("night",1440,1040);
  await click("#reset");
  await read("read-iasKt","120");
  await until("!q('#switch-canopy').disabled");
  await sleep(100);
  await until("q('#routeStrip').hidden");
  await click("#hot-wp");
  await until("!q('#routeStrip').hidden");
  await read("routeFix","1 / 5 · APRON");
  await click("#hot-centre-centre");
  await until("q('#routeStrip').hidden");
  for (const w of [1024,900,820,680,390,320]) await shot("panel-"+w,w,900);
  // Exercise every screen/page/source combination and inspect the actual pixels.
  const matrix=await js(`(async()=>{
    const results=[];
    const ctx=q('#pitDetail').getContext('2d');
    for(const side of ['left','centre','right']) {
      q('[data-seat="'+side+'"]').click();
      for(const button of document.querySelectorAll('#pageButtons button')) {
        button.click();
        const page=button.textContent;
        for(let tries=0;button.getAttribute('aria-pressed')!=='true';tries++) {
          if(tries>60) throw Error("Page did not reach Lua");
          await new Promise(resolve=>setTimeout(resolve,15));
        }
        for(const option of q('#pitSource').options) {
          q('#pitSource').value=option.value;
          q('#pitSource').dispatchEvent(new Event('change'));
          const px=ctx.getImageData(0,0,768,768).data;
          let lit=0, hash=0;
          for(let i=0;i<px.length;i+=44) {
            if(px[i+1]>100) lit++;
            hash=(Math.imul(hash,31)+px[i+1])|0;
          }
          results.push({side,page,source:option.value,lit,hash,label:q('#pitDetail').getAttribute('aria-label')});
        }
      }
    }
    return results;
  })()`);
  assert.equal(matrix.length,135);
  for (const record of matrix) {
    const {side,page,source,lit,hash,label}=record;
    assert.equal(label,side+" · "+page);
    assert.ok(lit>250,"Blank display "+JSON.stringify(record));
    assert.equal(hash,matrix.find(m=>m.page===page && m.source===source).hash);
  }
  for (const page of ["Flight","Heading","Engine","Status","Route"]) {
    const hashes=new Set(matrix.filter(r=>r.page===page).map(r=>r.hash));
    if (page==="Route") assert.equal(hashes.size,1);
    else assert.ok(hashes.size>=5,page+" did not change");
  }
  await click("#reset");
  await until("q('#pitSource').value==='manual' && !q('#switch-gear').disabled");
  await integration({click,js,until,key,call,shot},0,true);
  console.log("PASS shared device, mock gamepad, disconnect, pause, recovery and reset across all five tabs");
  console.log("PASS 135 screen, page and data combinations with pixel comparison");
  console.log("PASS Lua readback, pointer stick, dial, switch, pause, lighting, sources, HUD, independent MFD pages, test route and compact layouts");
}
