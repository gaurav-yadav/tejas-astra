// Optional standalone Mac UI test. Uses a fresh local Chrome profile under .research.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { join } from "node:path";
import { once } from "node:events";
import { setTimeout as sleep } from "node:timers/promises";
import { start } from "./serve.mjs";
import { root } from "./channel.mjs";

const feature = ["--lab","--clicks","--startup","--replay","--limit","--files","--stalled-frames"].find(flag=>process.argv.includes(flag));
const phase3 = Boolean(feature);
const studio = process.env.TEJAS_STUDIO==="1";
const live = process.argv.includes("--live3d");
const panel = live || phase3 || process.argv.includes("--cockpit");
const doors = process.argv.includes("--doors");
const glass = process.argv.includes("--compare-glass");
const materials = process.argv.includes("--materials");
const survey = process.argv.includes("--sightlines") || doors || glass || materials;
const revision = process.env.TEJAS_AIRCRAFT;
import {releases} from "../studio/aircraft.mjs";
const art = live && studio && Object.hasOwn(releases,revision);
const out = join(root, art ? `.research/${revision.toLowerCase()}/studio-ui` :
  (live && studio) || survey ? ".research/phase5/browser" : live ? ".research/phase4/browser" :
    phase3 ? ".research/phase3-ui" : panel ? ".research/phase2-ui" : ".research/phase1-ui");
mkdirSync(out, {recursive:true});
const profile = mkdtempSync(join(out, "chrome-"));
const {base, stop} = live ? {base:process.env.TEJAS_LOCAL_TEST, stop:()=>{}} : await start();
assert.match(base,/^http:\/\/127\.0\.0\.1:\d+$/);
const chrome = spawn(process.env.TEJAS_CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", [
  "--headless", "--mute-audio", "--remote-debugging-pipe", "--no-first-run", "--disable-gpu", "--disable-extensions",
  "--disable-background-networking", "--disable-sync", "--disable-component-update", "--no-default-browser-check",
  "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1", "--disable-crash-reporter", "--no-pings",
  "--user-data-dir=" + profile, "about:blank"
], { stdio:["ignore","ignore","pipe","pipe","pipe"] });
// Chrome helpers on macOS can inherit the debugging pipe. Its last
// descriptor may outlive this particular browser during concurrent tests.
const pending = new Map(), errors = [];
let serial = 0, sessionId, buf = "", logs = "", crashed = "", closing = false;
let received = 0, lastReply = performance.now();
const exited = once(chrome,"exit").then(([code,signal])=>{
  if (!closing) rejectPending("Isolated browser exited during test: " + (signal ?? code));
}, error=>rejectPending("Browser launch failed: " + error.message));
for (const pipe of [chrome.stdio[3],chrome.stdio[4]]) {
  pipe.on("error",error=>{
    if (!closing) rejectPending("Browser pipe failed: " + error.message);
  });
  pipe.on("close",()=>{
    if (!closing) rejectPending("Browser pipe closed during test");
  });
}
function rejectPending(reason) {
  crashed ||= reason;
  for (const {fail,timer} of pending.values()) {
    clearTimeout(timer);
    fail(Error(crashed));
  }
  pending.clear();
}
chrome.stderr.on("data", chunk => {logs = (logs + chunk).slice(-1500);});
chrome.stdio[4].setEncoding("utf8").on("data", chunk => {
  received += Buffer.byteLength(chunk);
  const parts = (buf + chunk).split("\0");
  buf = parts.pop();
  for (const part of parts) {
    const m = JSON.parse(part);
    if (pending.has(m.id)) {
      lastReply = performance.now();
      const {done,fail,timer} = pending.get(m.id);
      pending.delete(m.id);
      clearTimeout(timer);
      if (m.error) fail(Error(m.error.message)); else done(m.result);
    }
    if (m.method === "Inspector.targetCrashed" || m.method === "Target.targetCrashed") {
      rejectPending("Isolated browser renderer crashed: " + JSON.stringify(m.params ?? {}));
    }
    if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description);
    // A working switch can mask a missing plate, film or inventory file.
    // Device and display responses are checked separately during fault tests.
    if (m.method === "Network.responseReceived" && m.params.response.status >= 400) {
      const {url,status} = m.params.response;
      if (url.startsWith(base+"/")) {
        const path = new URL(url).pathname;
        if (!["/favicon.ico","/device","/displays"].includes(path)) errors.push(status + " " + path);
      }
    }
    if (m.method === "Network.requestWillBeSent" && /^https?:/.test(m.params.request.url) &&
        !m.params.request.url.startsWith(base + "/")) errors.push(m.params.request.url);
  }
});
function call(method, params={}) {
  return new Promise((done,fail) => {
    if (crashed) return fail(Error(crashed));
    const id = ++serial;
    const operation = params.expression ? " " + params.expression.slice(0,120) : "";
    const timer = setTimeout(() => {
      pending.delete(id);
      const stats={receivedBytes:received, queuedBytes:chrome.stdio[3].writableLength,
        partialChars:buf.length, sinceReplyMs:Math.round(performance.now()-lastReply)};
      fail(Error(method + operation + " timed out " + JSON.stringify(stats) + " " + logs));
    }, 12000);
    pending.set(id,{done,fail,timer});
    chrome.stdio[3].write(JSON.stringify({sessionId,id,method,params}) + "\0");
  });
}
async function js(expression) {
  const r = await call("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true,
    userGesture:process.env.TEJAS_SOUND==="1" || process.env.TEJAS_TOUR==="1"});
  if (r.exceptionDetails) throw Error(JSON.stringify(r.exceptionDetails).slice(0,600));
  return r.result.value;
}
async function until(expression, ms=5000) {
  const end = performance.now()+ms;
  while (performance.now()<end) {
    const ok=await js(expression);
    if (performance.now()>end) break;
    if (ok) return ok;
    await sleep(50);
  }
  const detail=await js("document.body.innerText.slice(0,450)").catch(error=>error.message);
  throw Error("Timed out after " + ms + " ms " + expression + " " + JSON.stringify(errors) + " " + detail);
}
async function shot(name,width=1400,height=1060) {
  await call("Emulation.setDeviceMetricsOverride",{width,height,deviceScaleFactor:1,mobile:false});
  await sleep(130);
  assert.ok(await js("document.documentElement.scrollWidth <= innerWidth+1"),"overflow "+name);
  const {data}=await call("Page.captureScreenshot",{format:"png",captureBeyondViewport:true});
  writeFileSync(join(out,name+".png"), Buffer.from(data,"base64"));
}
const click = selector => js("document.querySelector(" + JSON.stringify(selector) + ").click()");
const key = (code, down) => call("Input.dispatchKeyEvent", {type:down?"keyDown":"keyUp",code,
  key:code.startsWith("Key")?code[3].toLowerCase():code});
try {
  // Let the launch error surface before an early write can mask it as EPIPE.
  await once(chrome,"spawn");
  const {targetId} = await call("Target.createTarget",{url:"about:blank"});
  sessionId=(await call("Target.attachToTarget",{targetId,flatten:true})).sessionId;
  for (const api of ["Page","Inspector","Runtime"]) await call(api+".enable");
  // The host check needs URLs only. Avoid copying every 1.25 MiB display
  // upload and Lua reply into the test runner's DevTools session.
  await call("Network.enable",{maxPostDataSize:1,maxResourceBufferSize:1,maxTotalBufferSize:1});
  if (materials) {
    const url=pathToFileURL(join(root,"production/evidence/cockpit-06/compare.html")).href;
    await call("Page.navigate",{url});
    const pair="document.querySelectorAll('#images img').length===2 && document.getElementById('notice').hidden";
    await until(pair);
    const sets=[
      ["border",5,1816,"markings","amber"],
      ["accents",7,1816,"unmarked","markings"],
      ["keys",10,2048,"r2","daylight"],
      ["daylight",10,2048,"reference","daylight"],
      ["r2",10,2048,"reference","r2"],
      ["r1",10,2048,"reference","r1"]
    ];
    for (const width of [1440,390]) {
      await shot("materials-"+width,width,930);
      for(const [key,count,pixels,left,right] of sets) {
        await js(`(() => {
          const r=document.querySelector("#revision");
          r.value="${key}";
          r.dispatchEvent(new Event("change"));
        })()`);
        const views=new Set();
        for(let i=0;i<count;i++) {
          await until(pair);
          const id=await js("document.getElementById('jump').value");
          views.add(id);
          assert.ok(await js(`Array.from(document.images).every(el=>el.naturalWidth===${pixels})`));
          for(const [n,folder] of [left,right].entries()) {
            assert.ok(await js(`document.images[${n}].src.endsWith("/${folder}/${id}.jpg")`));
          }
          for(const [button,value] of [["onlyBase",100],["onlyStudy",0],["center",50]]) {
            await click("#"+button);
            assert.equal(await js("document.getElementById('split').valueAsNumber"),value);
          }
          assert.ok(await js("document.documentElement.scrollWidth<=innerWidth+1"));
          await click("#next");
        }
        assert.equal(views.size,count);
      }
    }
    assert.deepEqual(errors,[]);
    console.log("PASS 52 cockpit comparisons at desktop and phone widths, both endpoints and centre");
  } else if (glass) {
    const url=pathToFileURL(join(root,"production/evidence/mac-studio-05/08h/compare.html")).href;
    await call("Page.navigate",{url});
    await until("document.querySelectorAll('#views button').length===4 && image.naturalWidth>0");
    await click("#compare");
    assert.ok(await js("image.src.endsWith('/Outside.jpg')"));
    await click("#compare");
    assert.ok(await js("image.src.endsWith('/ClearHUD.jpg')"));
    const all=new Set();
    for (let i=1;i<=4;i++) {
      await click("#views button:nth-child("+i+")");
      const n=await js("document.querySelectorAll('#states button:not(#compare)').length");
      for(let k=1;k<=Math.max(1,n);k++) {
        if (n) await click("#states button:nth-child("+k+")");
        await js("image.decode()");
        all.add(await js("image.src"));
      }
    }
    assert.equal(all.size,16);
    await click("#views button:first-child");
    await shot("compare-glass",1280,870);
    await shot("compare-glass-narrow",390,800);
    assert.deepEqual(errors,[]);
    console.log("PASS 16 stills, compare toggle and two browser widths");
  } else if (doors) {
    const url=pathToFileURL(join(root,"production/evidence/mac-studio-05/06h/doors.html")).href;
    await call("Page.navigate",{url});
    await until("document.querySelectorAll('[data-view]').length===3 && [...document.images].every(i=>i.naturalWidth>0)");
    await shot("door-viewer",1330,820);
    for (const view of ["below","port","starboard"]) {
      await click('[data-view="'+view+'"]');
      for (let i=0;i<18;i++) {
        await js("step.value="+i+";step.dispatchEvent(new Event('input'));Promise.all([...document.images].map(e=>e.decode()))");
        assert.deepEqual(await js("[...document.images].map(e=>e.naturalWidth)"),[880,880]);
        assert.ok(await js("[...document.images].every(e=>e.src.includes('/doors/"+view+"-'))"));
      }
    }
    await click("#prev");
    assert.ok(await js("document.getElementById('travel').textContent.startsWith('95%')"));
    await shot("door-viewer-narrow",390,880);
    assert.deepEqual(errors,[]);
    console.log("PASS 108 matched gear images, three angles, 18 travel settings and narrow view");
  } else if (survey) {
    const url=pathToFileURL(join(root,"production/evidence/mac-studio-05/04h/sightlines.html")).href;
    await call("Page.navigate",{url});
    await until("document.querySelectorAll('.dot').length===162 && [...document.images].every(i=>i.naturalWidth>0)");
    const counts=()=>js("Array.from(document.querySelectorAll('article output'),e=>parseInt(e.textContent))");
    assert.deepEqual(await counts(),[426,0]);
    await shot("survey",1240,820);
    await click("#neutral");
    assert.deepEqual(await counts(),[58,0]);
    await click("[data-z='-0.035']");
    assert.deepEqual(await counts(),[169,0]);
    await click(".grid button:nth-child(5)");
    assert.deepEqual(await counts(),[532,33]);
    await click("[data-z='+0.035']");
    assert.deepEqual(await counts(),[319,0]);
    await shot("survey-narrow",375,820);
    assert.deepEqual(errors,[]);
    console.log("PASS two cameras, three eye offsets, matched 81-cell grids, desktop and narrow");
  } else {
  await call("Page.navigate",{url:base+(panel?"/#cockpit":"")});
  await until("document.body?.dataset.online==='true'");
  if (panel) {
    const utils={click,js,until,shot,key,call,sleep,profile};
    if (live) {
      const {testLive}=await import(studio?"../studio/test-browser.mjs":"../live3d/test-browser-link.mjs");
      await testLive(utils, process.env.TEJAS_OBSERVATIONS);
    } else if (phase3) {
      const name={"--lab":"calibration","--clicks":"clicks","--startup":"startup",
        "--limit":"limit","--replay":"recording","--files":"files","--stalled-frames":"stall"}[feature];
      const suite=await import("./test-"+name+".mjs");
      await suite[name](utils,Number(process.argv[process.argv.indexOf(feature)+1] ?? 0));
    } else if (process.argv.includes("--expiry")) {
      const {expiry}=await import("./test-expiry.mjs");
      await expiry(utils);
    } else if (process.argv.includes("--endurance")) {
      const {endurance}=await import("./test-endurance.mjs");
      await endurance(utils,Number(process.argv[process.argv.indexOf("--endurance")+1]));
    } else {
      const {testCockpit}=await import("./test-cockpit.mjs");
      await testCockpit(utils);
    }
    assert.deepEqual(errors,[]);
  } else {
  await until("document.querySelector('video').readyState>=2 && document.querySelector('video').currentTime>9");
  await shot("controls");
  // Two events within the same JS task must not cancel a short trim input.
  await js(`for (const type of ['keydown','keyup'])
    document.body.dispatchEvent(new KeyboardEvent(type,{code:'KeyK',bubbles:true}))`);
  await until("document.querySelector('#trim').textContent==='2%'");
  await click("#trimReset");
  await until("document.querySelector('#trim').textContent==='0%'");
  const [x,y] = await js("(()=>{const b=document.querySelector('#stick').getBoundingClientRect();return [b.x+b.width*.75,b.y+b.height*.75]})()");
  await call("Input.dispatchMouseEvent",{type:"mousePressed", x,y,button:"left",buttons:1,clickCount:1});
  await until("document.querySelector('#pitch').textContent==='56%' && document.querySelector('#roll').textContent==='56%'");
  await call("Input.dispatchMouseEvent",{type:"mouseReleased",x,y,button:"left",buttons:0,clickCount:1});
  await until("document.querySelector('#pitch').textContent==='0%' && document.querySelector('#roll').textContent==='0%'");
  await key("KeyG",true);
  await key("KeyG",false);
  await until("document.querySelector('#leg-nose').textContent==='transit'");
  await click("#pause");
  await sleep(130);
  const old=await js("document.querySelector('#frameNo').textContent");
  await click("#step");
  await until("document.querySelector('#frameNo').textContent!==" + JSON.stringify(old));
  await shot("mid",1100,980);
  await click("#pause");
  await until("document.querySelector('#leg-nose').textContent==='up'");
  await click("#canopy");
  await until("document.querySelector('#canopy output').textContent==='Open'");
  await click("#airbrake");
  await until("document.querySelector('#airbrake output').textContent==='Raised'");
  await click("#light");
  await until("document.querySelector('#light output').textContent==='On'");
  await key("ArrowRight",true);
  await until("document.querySelector('#roll').textContent==='100%'");
  await js("window.dispatchEvent(new Event('blur'))");
  await until("document.querySelector('#roll').textContent==='0%'");
  await key("ArrowRight",false);
  await click("#reset");
  await until("document.querySelector('#leg-right').textContent==='down'");
  for (const width of [1024,820,680,390,320]) await shot("controls-"+width,width,900);
  await click('[data-tab="displays"]');
  await shot("displays");
  await js("document.querySelector('#preset').value='lost';document.querySelector('#preset').dispatchEvent(new Event('change'))");
  assert.match(await js("document.querySelector('#middle').getAttribute('aria-label')"),/nose unknown/);
  await shot("lost",390,844);
  await click('[data-tab="motion"]');
  await until("document.querySelector('#actionCount')?.textContent==='32 / 32'");
  await click('[data-frame="121"]');
  await until("document.querySelector('#sampleFilm').currentTime>5 && document.querySelector('#sampleFilm').readyState>=2");
  assert.match(await js("document.querySelector('#inventory').innerText"),/19°/);
  await js("document.querySelector('#signalFilter').value='linked';document.querySelector('#signalFilter').dispatchEvent(new Event('change'))");
  assert.equal(await js("document.querySelector('#actionCount').textContent"),"16 / 32");
  await click('[data-frame="421"]');
  await js("document.querySelector('#signalFilter').value='recorded';document.querySelector('#signalFilter').dispatchEvent(new Event('change'))");
  await until("!document.querySelector('#sampleFilm').seeking");
  await shot("motion",1360,1050);
  await shot("motion-mobile",320,840);
  assert.equal(await js("document.querySelector('#leg-left').textContent"),"down");
  await click('[data-tab="bindings"]');
  await shot("bindings");
  await shot("bindings-mobile",375,800);
  // Exercise the actual mapping form with a synthetic browser Gamepad.
  await js(`window.fakePad={index:0,id:'Test pad',connected:true,axes:[.625,-.75],buttons:[{pressed:true},{pressed:false}]};
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.fakePad]})`);
  await click("#scan");
  await js(`document.querySelector('#map3001').value='0';document.querySelector('#map3002').value='0'`);
  await click("#enablePad");
  assert.match(await js("document.querySelector('#padStatus').textContent"), /two assignments/);
  await js(`document.querySelector('#map3002').value='';
    document.querySelector('#map3005').value='1';
    document.querySelector('#map3051').value='0';
    document.querySelector('#map3051').parentElement.querySelector('input').checked=true;
    document.querySelector('#map3054').value='1'`);
  await click("#enablePad");
  await until("document.querySelector('#pitch').textContent==='-62%'");
  assert.equal(await js("document.querySelector('#gear').getAttribute('aria-pressed')"), "false");
  await shot("controller",1280,960);
  await js("fakePad.buttons[0].pressed=false;fakePad.buttons[1].pressed=true;");
  await until("document.querySelector('#wheelBrakeRead').textContent==='100%'");
  await key("KeyW",true);
  await js("fakePad.buttons[1].pressed=false;fakePad.buttons[0].pressed=true");
  await until("document.querySelector('#gear').getAttribute('aria-pressed')==='true'");
  assert.equal(await js("document.querySelector('#wheelBrakeRead').textContent"), "100%");
  await key("KeyW",false);
  await until("document.querySelector('#wheelBrakeRead').textContent==='0%'");
  await js("fakePad.connected=false");
  await until("document.querySelector('#pitch').textContent==='0%' && document.querySelector('#padStatus').textContent.includes('disconnected')");
  assert.equal(await js("document.querySelector('#throttleRead').textContent"), "13%");
  await click("#reset");
  await until("document.querySelector('#preset').value==='parked' && document.querySelector('#throttleRead').textContent==='0%'");
  await click('[data-tab="inputs"]');
  await click("#cycle");
  await until("parseInt(document.querySelector('#cycleText').textContent,10)>=33",4000);
  if (process.argv.includes("--full")) {
    await until("document.querySelector('#leg-nose').textContent==='up'",20000);
    await until("document.querySelector('#cycleText').textContent==='673 / 673'",20000);
    await until("document.querySelector('video').currentTime>28 && !document.querySelector('video').seeking");
    assert.equal(await js("document.querySelector('#leg-nose').textContent"),"down");
    assert.equal(await js("document.querySelector('#pause').textContent"),"Replay");
    assert.equal(await js("document.querySelector('#verdict').dataset.result"),"passed");
    await shot("complete");
  }
  await click("#cycle");
  await until("document.querySelector('#cycleInfo').hidden && document.querySelector('#canopy output').textContent==='Closed'");
  assert.deepEqual(errors,[]);
  console.log("PASS keyboard, pointer, mock controller, playback, focus loss, displays, reset and responsive layouts");
  }
  }
  if (crashed) throw Error(crashed);
} finally {
  closing = true;
  stop();
  // Close only the isolated browser launched above. Bound cleanup time even
  // if a renderer stalls after the final assertion or the pipe has closed.
  if (chrome.exitCode===null && chrome.signalCode===null) {
    const polite=setTimeout(()=>chrome.kill("SIGTERM"),5000);
    const forced=setTimeout(()=>chrome.kill("SIGKILL"),15000);
    try {
      if (chrome.stdio[3].writable) {
        chrome.stdio[3].write(JSON.stringify({id:++serial,method:"Browser.close"})+"\0");
      }
      await exited;
    } finally {
      clearTimeout(polite);
      clearTimeout(forced);
    }
  } else await exited;
  for (const stream of chrome.stdio) stream?.destroy();
  rmSync(profile,{recursive:true,force:true,maxRetries:3});
}
