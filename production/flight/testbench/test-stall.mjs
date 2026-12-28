// Only the disposable test page loses paint callbacks. Keep real Lua.
import assert from "node:assert/strict";

export async function stall({click,js,until,key,sleep}) {
  await js("window.q=s=>document.querySelector(s)");
  const bank = pct => until("q('#roll').textContent==='" + pct + "%'", 2600);
  await click("#record");
  await until("q('#recorder').dataset.phase==='recording'");
  await key("ArrowRight",true);
  await bank(100);
  await js(`(() => {
    const raf = window.requestAnimationFrame;
    window.requestAnimationFrame = callback => raf.call(window, () => {
      (window.skipped ||= []).push(callback);
    });
    window.resumeDrawing = () => {
      window.requestAnimationFrame = raf;
      for (const fn of skipped) raf.call(window, fn);
    };
  })()`);
  await until("window.skipped?.length > 0");
  const packets = "parseInt(q('#tapeReadout').textContent.split(' · ')[1])";
  const before = await js(packets);
  assert.ok(Number.isFinite(before));
  await until(packets + " > " + (before + 2), 2400);
  // Pause a real device reply, queue the blur and let that reply complete.
  await js(`(() => {
    const send = window.fetch.bind(window);
    // Hold one scheduled watchdog tick once a step is in flight. A release
    // that waits for the next timer would hang here until the test failed.
    const timeout = window.setTimeout;
    window.setTimeout = (fn, delay, ...args) => timeout.call(window,
      fn.name === "stalled" ? () => {
        if (window.resumeReply) {
          window.resumeWatchdog = () => {window.setTimeout=timeout; fn(...args);};
        } else fn(...args);
      } : fn, delay, ...args);
    window.fetch = async (url, options) => {
      const response = send(url, options);
      if (url === "/device" && JSON.parse(options.body).op === "step") {
        window.fetch = send;
        await new Promise(resolve => {window.resumeReply = resolve;});
      }
      return response;
    };
  })()`);
  await until("typeof window.resumeReply === 'function' && typeof window.resumeWatchdog === 'function'");
  await js("window.dispatchEvent(new Event('blur')); resumeReply();");
  await bank(0);
  await js("resumeWatchdog()");
  await key("ArrowRight", false);
  // Simulate a hidden document while timers still run. An in-progress gear
  // command should stay put, but Stop must drain the recorded inputs.
  const travel = "q('#gear progress').value";
  await click("#switch-gear");
  await until(travel + " > 0 && " + travel + " < 1");
  await js(`(() => {
    const send = window.fetch.bind(window);
    window.fetch = async (url, options) => {
      const response = await send(url, options);
      if (url === "/device" && JSON.parse(options.body).op === "release") {
        window.fetch = send;
        window.hiddenRelease = response.ok;
      }
      return response;
    };
    Object.defineProperty(document,"hidden",{configurable:true,value:true});
    document.dispatchEvent(new Event("visibilitychange"));
  })()`);
  // The visibility release is serialized after any already accepted step.
  await until("window.hiddenRelease===true");
  const held = await js(travel);
  assert.ok(held > 0 && held < 1);
  await sleep(400);
  assert.equal(await js(travel), held, "Travel continued in the hidden document");
  await click("#stopTape");
  await until("q('#recorder').dataset.phase==='idle' && !q('#playTape').disabled");
  assert.match(await js("q('#tapeMessage').textContent"), /^Recording ready/);
  assert.ok(await js("window.skipped.length > 0"));
  assert.equal(await js(travel), held);
  await js("delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); resumeDrawing()");
  await click("#playTape");
  await until("q('#recorder').dataset.phase==='idle' && q('#tapeMessage').textContent.includes('packets matched')");
  await bank(0);
  assert.equal(await js(travel), held);
  console.log("PASS focus loss, hidden travel hold, recording drain without paint and replay after resume");
}
