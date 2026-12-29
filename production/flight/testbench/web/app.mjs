import { recorder } from "./recorder.mjs";
import { cockpit } from "./cockpit.mjs";
import { angleFraction, archiveFrame, batch, difference, displaySample } from "./timeline.mjs";
import { gamepad } from "./devices.mjs";
import { inspector } from "./inspector.mjs";

const el = id => document.getElementById(id);
const all = selector => Array.from(document.querySelectorAll(selector));
const pct = x => Math.round(x * 100) + "%";
const title = { cockpit:"Interactive cockpit", inputs: "Input bench", displays: "Flight displays", bindings: "Input bindings", motion: "Motion archive" };
let archiveStarted = false;
const cameras = { gear: "Gear", canopy: "Canopy", airbrake: "Air brakes" };
const keys = { Down:"ArrowDown", Up:"ArrowUp", Left:"ArrowLeft", Right:"ArrowRight" };
const axisInfo = [
  ["throttle", "Throttle", "PgUp", "PgDn"], ["yaw", "Rudder", "Z", "X"],
  ["steer", "Steering", "A", "D"], ["wheelBrake", "Wheel brakes", "W"]
];
const legs = ["left", "nose", "right"];
const doors = [["frontDoor","Nose doors"], ["frontLeaf","Nose leaves"], ["mainLeaf","Main leaves"]];
const commands = ["gear", "canopy", "airbrake", "light"];
const film = el("film");
const held = new Map();
const pending = [];
let studioOn=false, powerLink, visual, visualState, audio, powerState, camera="Pilot";
function listen() {
  audio?.render(state,powerState,camera,connected,paused || document.hidden);
}
let visualQueue=Promise.resolve(), lastFreeze=false;
function sendVisual(key,value) {
  const reply=visualQueue.then(()=>post({op:"effects",key,value})).then(s=>visualState=s);
  visualQueue=reply.catch(()=>{});
  return reply;
}
let tape, pit, id, state, catalog, byName, byId, byKey, pad;
let connected = false, busy = false, paused = false, step = false, view = "gear", tab = "inputs";
let cycle = 0, selected = [], queued = [], action = "", targetFrame = 241, lastFrame = 0;
let nextTick = 0, inputTime = 0, lastLabel = "", stickPointer;
let mismatch = "", inspected = 0;
const locked = () => !connected || tape?.locked() || Boolean(cycle) || paused || Boolean(action);

async function post(data, keepalive = false) {
  const response = await fetch("/device", {
    method: "POST", headers: {"Content-Type":"application/json"},
    body: JSON.stringify({ id, ...data }), keepalive, signal: AbortSignal.timeout(6000)
  });
  if (!response.ok) throw new Error(response.status === 410 ? "Session expired." : "Lua device unavailable.");
  return response.json();
}
function log(label) {
  el("last").textContent = label;
  if (label === lastLabel && performance.now() - inputTime < 300) return;
  lastLabel = label;
  inputTime = performance.now();
  const item = document.createElement("li");
  item.textContent = new Date().toTimeString().slice(0,8) + "   " + label;
  el("log").prepend(item);
  if (el("log").children.length > 12) el("log").lastChild.remove();
}

function setCamera(name) {
  view = name;
  for (const button of all("[data-view]"))
    button.setAttribute("aria-pressed", String(name === button.dataset.view));
  renderFilm();
}
function seek() {
  if (film.readyState < 1 || film.seeking || lastFrame === targetFrame) return;
  lastFrame = targetFrame;
  film.currentTime = (targetFrame - .5) / 24;
}
function renderFilm() {
  if (!state || tab !== "inputs") return;
  targetFrame = cycle || archiveFrame(view, state);
  el("currentView").textContent = cycle ? "Cycle" : cameras[view];
  el("frameNo").textContent = "F " + String(targetFrame).padStart(3,"0");
  seek();
}
film.onloadedmetadata = seek;
film.onseeked = seek;
film.onerror = () => { el("filmError").hidden = false; };
if (film.error) film.onerror();

function renderScreens() {
  if (!state || tab !== "displays") return;
  const selected = el("preset").value;
  const fixture = cycle || selected === "parked" ? TejasSamples.frame(cycle || 1) : TejasSamples.preset(selected);
  const data = displaySample(fixture, state);
  for (const [canvas, face] of [["left","left"],["middle","centre"],["right","right"]])
    TejasFaces.draw(el(canvas), face, data, "flight", Number(el("brightness").value) / 100);
  el("middle").setAttribute("aria-label", "Heading and gear · " +
    legs.map(k => k + " " + (data.gear[k] ?? "unknown")).join(", "));
  el("screenSource").textContent = cycle ?
    "Cycle readings follow the archived study. Gear comes from the Lua test device." :
    "Readings use the selected case. Gear follows the Lua device unless the case masks that leg.";
}
function render() {
  if (!state) return;
  renderFilm();
  renderScreens();
  if (tab === "cockpit" || studioOn) pit?.render(state, cycle);
  for (const name of commands) {
    const button = el(name), on = Boolean(state[name]);
    const progress = ["canopy", "airbrake"].includes(name) ?
      angleFraction(name, cycle || archiveFrame(name, state)) : state[name + "Travel"] ?? state[name];
    const ends = { gear:["Down","Up"], canopy:["Closed","Open"], airbrake:["Flush","Raised"], light:["Off","On"] };
    const endpoint = progress < 1e-8 || progress > 1 - 1e-8;
    const label = endpoint ? ends[name][Math.round(progress)] :
      (on ? "↗ " : "↘ ") + pct(progress) + (name === "gear" ? " phase" : " angle");
    button.setAttribute("aria-pressed", String(on));
    button.querySelector("output").textContent = label;
    button.querySelector("progress").value = progress;
  }
  for (const leg of legs) {
    const indicator = el("leg-" + leg);
    indicator.textContent = indicator.dataset.state = state[leg];
  }
  for (const [key] of doors) el(key).value = state[key];
  for (const key of ["pitch", "roll", "trim"]) el(key).textContent = pct(state[key]);
  el("cursor").style.left = pct(.5 + state.roll * .45);
  el("cursor").style.top = pct(.5 + state.pitch * .45);
  for (const [axis] of axisInfo) {
    const value = state[axis === "wheelBrake" ? "brake" : axis];
    if (!el(axis).matches(":active")) el(axis).value = Math.round(value * 100);
    el(axis + "Read").textContent = pct(value);
  }
  if (cycle) {
    el("cycleInfo").querySelector("progress").value = cycle;
    el("cycleText").textContent = cycle + " / 673";
  }
}

function mode() {
  listen();
  powerLink?.refresh();
  if (visual) {
    const freeze=paused || Boolean(cycle) || tape.active();
    visual.render(visualState,locked() || freeze);
    if (connected && freeze!==lastFreeze) {
      lastFreeze=freeze;
      sendVisual("freeze",Number(freeze)).catch(fail);
    }
  }
  pit?.mode(locked(), Boolean(cycle) || tape?.active(), connected && !tape?.locked());
  tape?.mode(connected, Boolean(cycle));
  el("pause").textContent = cycle === 673 ? "Replay" : paused ? "Resume" : "Pause";
  el("step").hidden = !paused;
  el("step").disabled = cycle === 673 || tape?.locked() || !connected;
  el("cycle").textContent = cycle ? "■ End cycle" : "▶ Run cycle";
  el("cycleInfo").hidden = !cycle;
  el("caption").textContent = cycle ?
    "R30 archive · Checking Lua gear, canopy, air brake and light states" :
    "R30 archive · One movement at a time";
  el("preset").disabled = !connected || Boolean(cycle);
  el("views").hidden = Boolean(cycle);
  el("clock").textContent = paused ? "Clock paused" : "24 Hz review clock";
  for (const item of all("#toggles button, #axes input, .trim button, #displayGear, #centre"))
    item.disabled = locked();
  el("pause").disabled = !connected || tape?.locked();
  el("reset").disabled = el("cycle").disabled = !connected || tape?.active();
}
function event(id, value, source = "Pointer") {
  if (locked()) return;
  const cmd = byId[id];
  if (cmd.mode !== "axis") {
    const sources = held.get(id) ?? new Set();
    const was = sources.size > 0;
    if (value) sources.add(source);
    else sources.delete(source);
    held.set(id, sources);
    if (was === Boolean(sources.size)) return;
    if (value && cameras[cmd.name]) setCamera(cmd.name);
  } else {
    // Keep the newest sample per axis while preserving button order.
    queued = queued.filter(([other]) => other !== id);
  }
  if (queued.length >= 94) {
    release();
    log("Input queue cleared");
    return;
  }
  queued.push([id, value]);
  const shown = ["wheelBrake","throttle","brightness","hudLevel","flood"].includes(cmd.name) ? (value + 1) / 2 : value;
  if (value || cmd.mode === "axis") log(cmd.label + " · " + (cmd.mode === "axis" ? pct(shown) : source));
}
function tap(name) {
  const cmd=byName[name];
  if (cmd.mode==="select" && locked()) {
    // These controls may change even while the review clock is paused.
    if (connected && !tape?.locked() && action!=="reset" && selected.length<32) {
      selected.push(cmd.id);
      log(cmd.label+" · Panel");
    }
    return;
  }
  event(byName[name].id, 1);
  event(byName[name].id, 0);
}
function nextInput(ticks) {
  // A short key tap can arrive entirely between ticks. Keep its release
  // for the next tick so a throttle or trim tap produces one visible step.
  const pressed = new Set();
  const split = queued.findIndex(([id, value]) => {
    if (byId[id].mode !== "hold") return false;
    if (value) pressed.add(id);
    return !value && pressed.has(id);
  });
  const events = queued.splice(0, split < 0 ? queued.length : split);
  return {op:"step", ticks:split < 0 ? ticks : 1, events};
}
function release() {
  held.clear();
  pit?.release();
  stickPointer = undefined;
  // A pause or focus change can happen between a click and the next tick.
  // Flush accepted actions before centring inputs. Keep this batch separate
  // from commands that arrive after focus returns.
  if (connected && !cycle && action !== "reset" && (tape?.capturing() || tape?.draining())) {
    if (action === "release") pending.push({op:"release"});
    if (selected.length) pending.push({op:"select",ids:selected.splice(0)});
    while (queued.length) pending.push(nextInput(1));
    if (pending.at(-1)?.op !== "release") pending.push({op:"release"});
    action = "";
    return;
  }
  pending.length = 0;
  queued = [];
  selected = [];
  if (!action && connected && !cycle) action = "release";
}
// Do not wait for a hidden tab's next timer to centre the controls. If a
// request is in flight, its finally block will service the remaining queue.
function flushRelease() {
  if (busy || !connected || cycle || (!pending.length && action !== "release")) return;
  nextTick = 0;
  update(performance.now()).catch(fail);
}
function blur() {
  if (tape?.playing()) tape.cancel();
  pad?.disable();
  release();
  if (cycle) paused = true;
  mode();
  flushRelease();
}
function reset(play = false) {
  pad.disable();
  release();
  step = paused = false;
  cycle = play ? 1 : 0;
  mismatch = "";
  inspected = 0;
  el("verdict").textContent = "";
  el("verdict").dataset.result = "";
  if (!play) {
    el("preset").value = "parked";
    el("brightness").value = "100";
  }
  pit?.reset(play);
  action = "reset";
  setCamera("gear");
  mode();
  log(play ? "Cycle started" : "Device reset");
}

function finishSession() {
  // Freeze travel at the last verified frame. Clear any held inputs even
  // when the last packet in an imported clip is a button-down event.
  paused = true;
  step = false;
  pad.disable();
  release();
  nextTick = 0;
}
async function update(time) {
  if (busy || !connected) return;
  tape.tick(performance.now());
  const replay = tape.replaying();
  const draining = tape.draining();
  // Finish accepted commands and recording deadlines without moving the
  // aircraft through unseen poses or polling a controller in the background.
  if (document.hidden && !action && !pending.length && !draining) return;
  if (!replay && time < nextTick) return;
  if (!replay && !draining && !pending.length && !action && paused && !step && !selected.length) return;
  if (!replay && !draining && !pending.length && !action && !cycle) pad.poll();
  let packet, frame, advance = 0, final = false;
  const ticks = step || !nextTick ? 1 : Math.min(4, 1 + Math.floor((time - nextTick) * 24 / 1000));
  if (replay) {
    frame = tape.due(performance.now());
    if (!frame) return;
    packet = frame.packet;
  } else if (pending.length) {
    packet = pending.shift();
  } else if (draining && !action && !queued.length && !selected.length && !step) {
    // Take an explicit final release only after the last accepted input.
    packet = {op:"release"};
    final = true;
  } else if (action) {
    packet = {op:action};
    action = "";
  } else if (selected.length) {
    packet = {op:"select",ids:selected.splice(0)};
  } else if (cycle) {
    if (cycle === 673) { paused = true; mode(); return; }
    // Visit every frame even if the browser has to play more slowly.
    packet = batch(cycle, 1, byName);
    advance = packet.ticks;
  } else {
    const moving = [1,3].includes(state.stage) || commands.slice(0,3).some(name => state[name] !== state[name + "Travel"]);
    if (!moving && !queued.length && !step && !Array.from(held.values()).some(set => set.size)) {
      nextTick = time + 1000 / 24;
      return;
    }
    packet = nextInput(ticks);
  }
  busy = true;
  const delta = (packet.ticks ?? 1) * 1000 / 24;
  nextTick = !nextTick || time - nextTick > 250 || step ? time + delta : nextTick + delta;
  if (packet.op==="step") step = false;
  try {
    const sent = performance.now();
    const result = await post(packet);
    if (action !== "reset") {
      state = result;
      tape.received(packet, result, sent, frame, final);
      if (packet.op==="select") {
        if (tab==="cockpit" || studioOn) pit.render(state,cycle);
        return;
      }
      if (advance) cycle += advance;
      if (cycle && (advance || packet.op === "reset")) {
        inspected++;
        mismatch ||= difference(cycle, state, TejasSamples.frame(cycle).gear);
        if (inspected !== cycle) mismatch ||= "Skipped frame before " + cycle;
        const verdict = el("verdict");
        verdict.textContent = mismatch || (cycle === 673 ? "All 673 frames matched" : "Checking Lua outputs");
        verdict.dataset.result = mismatch ? "failed" : cycle === 673 ? "passed" : "";
      }
      if (cycle === 673) { paused = true; log("Cycle finished"); }
      render();
    }
  } catch (error) {
    fail(error);
  } finally {
    busy = false;
    mode();
    flushRelease();
  }
}

function initPanelKeys(rows) {
  for (const row of rows.filter(item=>item.key)) {
    const tr=document.createElement("tr");
    const key=row.key.replace("Digit","").replace("BracketLeft","[").replace("BracketRight","]");
    for (const text of [row.label,key,String(row.id)]) {
      const td=document.createElement("td");
      td.textContent=text;
      tr.append(td);
    }
    el("panelKeys").append(tr);
  }
}

function initControls() {
  for (const name of commands) {
    const button = document.createElement("button");
    button.id = name;
    const label = {gear:"Gear",canopy:"Canopy",airbrake:"Air brakes",light:"Lights"}[name];
    button.innerHTML = '<span class="name">' + label + '<kbd>' + byName[name].key +
      '</kbd></span><output></output><progress max="1" aria-label="' + label + ' travel"></progress>';
    button.onclick = () => tap(name);
    el("toggles").append(button);
  }
  el("legs").innerHTML = legs.map(k => '<div><small>' + k + '</small><output id="leg-' + k + '"></output></div>').join("");
  el("doors").innerHTML = doors.map(([k,label]) => '<label><small>' + label +
    '</small><progress max="1" id="' + k + '"></progress></label>').join("");
  for (const [axis, title, ...keys] of axisInfo) {
    const div = document.createElement("div");
    const unipolar = axis === "wheelBrake" || axis === "throttle";
    div.innerHTML = '<div class="axisHead"><label for="' + axis + '">' + title + '</label><span>' +
      keys.map(key => '<kbd>' + key + '</kbd>').join("") + '</span><output id="' + axis +
      'Read"></output></div><input type="range" id="' + axis + '" min="' + (unipolar ? 0 : -100) +
      '" max="100" value="0">';
    el("axes").append(div);
    el(axis).oninput = e => event(byName[axis].id, Number(e.target.value) / (unipolar ? 50 : 100) - Number(unipolar));
  }
  for (const row of catalog) {
    const tr = document.createElement("tr");
    for (const value of [row.label, row.key || "—", row.mode, row.id]) {
      const td = document.createElement("td");
      const item = value === row.key ? document.createElement("kbd") : document.createElement("span");
      item.textContent = value;
      td.append(item);
      tr.append(td);
    }
    el("keys").append(tr);
  }
  for (const button of all("[data-hold]")) {
    const key = byName[button.dataset.hold].id;
    button.onpointerdown = e => {
      if (e.button !== 0) return;
      button.setPointerCapture(e.pointerId);
      event(key, 1);
    };
    button.onlostpointercapture = () => event(key, 0);
    button.onblur = () => event(key, 0);
    button.onpointercancel = () => event(key, 0);
    button.onkeydown = e => { if ([" ", "Enter"].includes(e.key)) event(key, 1); };
    button.onkeyup = e => { if ([" ", "Enter"].includes(e.key)) event(key, 0); };
  }
}

const stick = el("stick");
function centre() {
  event(byName.pitch.id, 0);
  event(byName.roll.id, 0);
}
function drag(e) {
  if (stickPointer !== e.pointerId) return;
  const box = stick.getBoundingClientRect();
  const pos = n => Math.min(1, Math.max(-1, Math.round((n - .5) / .45 * 100) / 100));
  event(byName.pitch.id, pos((e.clientY - box.top) / box.height));
  event(byName.roll.id, pos((e.clientX - box.left) / box.width));
}
stick.onpointerdown = e => {
  if (locked() || e.button !== 0 || stickPointer !== undefined) return;
  stick.setPointerCapture(e.pointerId);
  stickPointer = e.pointerId;
  drag(e);
};
stick.onpointermove = drag;
stick.onlostpointercapture = e => {
  if (stickPointer === e.pointerId) { stickPointer = undefined; centre(); }
};
function key(e) {
  if (e.repeat) return;
  const item = byKey[e.code];
  if (!item || (locked() && item.mode!=="select")) return;
  if (e.type==="keydown" && item.id>=9000 && tab!=="cockpit") return;
  const down = e.type === "keydown";
  if (down && (e.ctrlKey || e.altKey || e.metaKey || e.shiftKey || e.target.matches("input, select, textarea, [contenteditable=true]"))) return;
  e.preventDefault();
  if (item.mode==="select") {
    if (down) tap(item.name);
  } else event(item.id, Number(down), "Key");
}
window.addEventListener("keydown", key);
window.addEventListener("keyup", key);
window.addEventListener("blur", blur);
document.addEventListener("visibilitychange", () => { if (document.hidden) blur(); else listen(); });
window.addEventListener("pagehide", () => { if (id) post({op:"close"}, true).catch(() => {}); });
window.addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
for (const button of all("[data-view]")) button.onclick = () => setCamera(button.dataset.view);
for (const button of all("[data-tab]")) button.onclick = () => {
  tab = button.dataset.tab;
  if (tab === "motion" && !archiveStarted) {
    archiveStarted = true;
    inspector().catch(() => { el("motion").textContent = "The motion archive could not be loaded."; });
  }
  for (const group of all(".view")) group.hidden = group.id !== tab;
  for (const control of all("[data-tab]")) control.setAttribute("aria-pressed", String(control === button));
  el("title").textContent = title[tab];
  mode();
  render();
};
el("trimReset").onclick = () => tap("trimReset");
el("displayGear").onclick = () => tap("gear");
el("centre").onclick = centre;
el("clearLog").onclick = () => el("log").replaceChildren();
el("brightness").oninput = renderScreens;
el("preset").onchange = renderScreens;
el("reset").onclick = () => {
  reset();
  powerLink?.reset();
  if (visual) sendVisual("reset",1).then(mode).catch(fail);
};
el("cycle").onclick = () => {
  if (!cycle && tab === "motion") document.querySelector('[data-tab="inputs"]').click();
  reset(!cycle);
};
el("pause").onclick = () => {
  if (cycle === 673) return reset(true);
  paused = !paused;
  step = false;
  if (paused) { pad.disable(); release(); }
  nextTick = 0;
  mode();
};
el("step").onclick = () => { step = true; nextTick = 0; };
el("retry").onclick = () => location.reload();

function fail(err) {
  connected = false;
  tape?.disconnect();
  document.body.dataset.online = "false";
  el("status").textContent = "Disconnected";
  el("failure").hidden = false;
  el("failure").querySelector("span").textContent = err.message + " Results are frozen.";
  mode();
}
async function connect() {
  mode();
  try {
    const data = await post({op:"open",panel:true});
    ({id, state, catalog} = data);
    const complete = [...catalog, ...data.panel];
    byName = Object.fromEntries(complete.map(row => [row.name, row]));
    byId = Object.fromEntries(complete.map(row => [row.id, row]));
    byKey = Object.fromEntries(complete.filter(row => row.key).map(row =>
      [keys[row.key] ?? (row.key.length === 1 ? "Key" + row.key : row.key), row]));
    initPanelKeys(data.panel);
    if (data.studio && /^V[0-9]{2,3}$/.test(data.revision)) {
      const {revision}=data;
      // The browser overlays six canvases on a still. Grip travel is shown in Blender.
      const image = document.querySelector("#pitPlate .pitPhoto");
      image.src = `/pilot-${revision.toLowerCase()}.webp`;
      image.alt = `${revision} front panel and throttle`;
      await image.decode();
      if (image.naturalWidth !== 1552 || image.naturalHeight !== 873) {
        throw Error(`${revision} panel has the wrong size for the display overlays`);
      }
      el("aircraftName").textContent = `LA-5097 · ${revision}`;
      el("panelVersion").textContent = revision !== "V81"
        ? `${revision} · Choose Stick travel or Throttle slot in Blender camera to watch the controls move`
        : "V81 · To see the grip move, select Throttle slot in Blender camera";
    }
    pit = cockpit({
      commands:data.panel, tap, locked, send:(name,value)=>event(byName[name].id,value), centre
    });
    let initPower;
    if (data.studio) {
      studioOn=true;
      initPower=(await import("./power-link.mjs")).powerLink;
      const {studio}=await import("./studio.mjs");
      const {mirror}=await import("./mirror.mjs");
      studio({revision:data.revision, sendView:async view=>{
        await post({op:"view",view});
        camera=view;
        listen();
      }});
      pit.onPaint(mirror(id,()=>connected));
    }
    tape = recorder(complete, state, {reset, refresh:mode, finish:finishSession});
    initControls();
    pad = gamepad(catalog, (id, value) => event(id, value, "Pad"), release, locked);
    el("status").textContent = data.studio===false ? "Independent tab · Reload after closing Studio" :
      data.version + " · Local";
    document.body.dataset.online = "true";
    connected = true;
    if (initPower) powerLink=await initPower({
      post, connected:()=>connected, locked:()=>locked() || tape.active(),
      freeze:()=>paused || Boolean(cycle) || tape.active(), publish:panel=>{
        powerState=panel;
        pit.power(panel);
        listen();
      }, fail
    });
    if (studioOn) {
      const {effects}=await import("./effects.mjs");
      visual=effects({send:sendVisual});
      visual.render(await sendVisual("reset",1),locked());
      const {sound}=await import("./sound.mjs");
      audio=sound();
    }
    if (data.leaseMs) {
      // Distinguish an idle preview from a browser that stopped responding.
      const interval = setInterval(async () => {
        if (!connected) { clearInterval(interval); return; }
        try { await post({op:"pulse"}); }
        catch (error) { clearInterval(interval); if (connected) fail(error); }
      }, data.leaseMs / 4);
    }
    if (location.hash === "#cockpit") document.querySelector('[data-tab="cockpit"]').click();
    mode();
    render();
    // Drawing may stop while the tab can still post heartbeats. Keep the same
    // serialized Lua queue available for blur releases, pending clicks and
    // tape deadlines. update() already gates on busy, pause and the 24 Hz clock.
    let lastPaint = performance.now();
    function loop(time) {
      if (!connected) return;
      lastPaint = performance.now();
      update(time).catch(fail);
      requestAnimationFrame(loop);
    }
    function stalled() {
      if (!connected) return;
      const now = performance.now();
      if (now - lastPaint >= 150) {
        update(now).catch(fail);
        setTimeout(stalled, 1000 / 24);
      } else {
        setTimeout(stalled, 150);
      }
    }
    requestAnimationFrame(loop);
    setTimeout(stalled, 150);
  } catch (error) { fail(error); }
}
connect();
