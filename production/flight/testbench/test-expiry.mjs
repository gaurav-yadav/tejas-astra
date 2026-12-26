// Exercise the actual 30-minute session idle limit in a freshly launched tab.
import assert from "node:assert/strict";
export async function expiry({click,js,until,shot,sleep}) {
  const ready="document.body?.dataset.online==='true' && !document.querySelector('#cockpit').hidden";
  await until(ready);
  await js("window.q=s=>document.querySelector(s)");
  await click("#hot-wp");
  await click("#hot-point-4");
  await js("q('#pitThrottle').value=68; q('#pitThrottle').dispatchEvent(new Event('input'))");
  await until("q('#read-iasKt').textContent==='256' && q('#routeFix').textContent.includes('RIDGE')");
  console.log(new Date().toISOString(),"Starting real idle interval");
  await sleep(32*60000);
  await click("#switch-light");
  await until("document.body.dataset.online==='false' && !q('#failure').hidden");
  assert.match(await js("q('#failure').textContent"),/Session expired/);
  for(const selector of ["#switch-gear","#pitSource","#routePrev","#hot-point-1","#pitThrottle","#testLights","#reset"]) {
    assert.equal(await js("q('"+selector+"').disabled"),true,selector+" remained active");
  }
  await shot("expired",1360,1090);
  await click("#retry");
  await until(ready);
  await until("document.querySelector('#read-iasKt').textContent==='120'");
  assert.equal(await js("document.querySelector('#routeStrip').hidden"),true);
  await click("#switch-light");
  await until("document.querySelector('#switch-light output').textContent==='On'");
  console.log(new Date().toISOString(),"PASS expired tab locked, restored clean session and exercised Lua after reconnect");
}
