import assert from "node:assert/strict";

// One shared device should behave the same across the five bench tabs.
export async function integration({click,js,until,key,call,shot},round=0,capture=false) {
  const widths=[1440,820,390,1280,1024,320,900,680,1140,1512];
  const width=widths[round%widths.length];
  await call("Emulation.setDeviceMetricsOverride",{width,height:1000,deviceScaleFactor:1,mobile:false});
  const tab=name=>click('[data-tab="'+name+'"]');
  const read=(id,value)=>until("q('#"+id+"').textContent==="+JSON.stringify(value));
  await js("window.q=s=>document.querySelector(s)");
  await tab("bindings");
  await js(`if (!window.testController) {
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.testController]});
  }
  window.testController={index:0,id:"Bench pad",connected:true,axes:[.4,-.6,.2,-.5],buttons:[{pressed:true}]}`);
  await click("#scan");
  await js(`q("#map3001").value="0";
    for(let i=0;i<4;i++) q("#map"+(3051+i)).value=String(i)`);
  await click("#enablePad");
  await read("pitch","40%");
  await tab("cockpit");
  await read("read-pitchDeg","6°");
  await read("read-bankDeg","-27°");
  await read("read-headingDeg","000°");
  await read("read-iasKt","170");
  await read("lamp2","Gear down");
  await click('[data-seat="hud"]');
  assert.match(await js("q('#combiner').getAttribute('aria-label')"),/heading 000°.*speed 170.*pitch \+6.*bank -27/);
  if(capture) await shot("gamepad-hud",1400,1070);
  await js("testController.buttons[0].pressed=false;testController.axes[0]=-.8");
  await read("read-pitchDeg","-12°");
  await js("testController.buttons[0].pressed=true");
  await until("q('#switch-gear').getAttribute('aria-pressed')==='true'");
  await tab("displays");
  await until("q('#middle').getAttribute('aria-label').includes('nose transit')");
  await tab("inputs");
  await read("roll","-60%");
  await read("throttleRead","25%");
  await js("testController.connected=false");
  await until("q('#padStatus').textContent.includes('disconnected') && q('#roll').textContent==='0%'");
  await tab("cockpit");
  await read("read-pitchDeg","0°");
  await read("read-bankDeg","0°");
  await read("pitThrottleRead","25%");
  await read("lamp2","Gear moving");
  await click("#pause");
  await until("q('#switch-light').disabled");
  await click('[data-seat="right"]');
  await click('[data-page="route"]');
  await click("#routeNext");
  await read("routeFix","2 / 5 · GROVE");
  await click("#pause");
  await until("!q('#switch-light').disabled");
  await key("KeyG",true);
  await key("KeyG",false);
  await read("lamp2","Gear down");
  await tab("motion");
  await until("q('#actionCount')?.textContent==='32 / 32'");
  await click('[data-frame="421"]');
  await until("q('#reviewFrame').value!=='0'");
  await tab("cockpit");
  await read("routeFix","2 / 5 · GROVE");
  await read("read-iasKt","170");
  assert.ok(await js("document.documentElement.scrollWidth<=innerWidth+1"),"overflow at "+width);
  await click("#reset");
  await read("pitThrottleRead","0%");
  await until("q('#routeStrip').hidden && !q('#pitPlate').hidden && !q('#switch-gear').disabled");
  assert.ok(await js("q('#enablePad').textContent==='Enable input' && q('#pitSource').value==='manual'"));
}
