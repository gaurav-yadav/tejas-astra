// Display only the studio system readback. All timing and lamp logic live in Lua.
const phases = ["Cold", "Battery only", "Starting", "Idle", "Running", "Stopping"];
const indicators = [
  ["cautionLamp", "Caution"], ["starterLamp", "Starter"],
  ["runningLamp", "Running"], ["fuelLamp", "Low fuel"]
];

function node(tag, id, text) {
  const item = document.createElement(tag);
  if (id) item.id = id;
  if (text) item.textContent = text;
  return item;
}
function write(item, text) {
  if (item.textContent !== text) item.textContent = text;
}

export function power({send}) {
  const panel = node("section", "powerPanel");
  panel.setAttribute("aria-label", "Synthetic power controls");
  const readouts = node("div", "powerReadouts");
  const title = node("div", "powerTitle");
  const phase = node("strong", "powerPhase");
  phase.setAttribute("role", "status");
  title.append(node("span", null, "Power"), phase);
  readouts.append(title);

  const meters = ["RPM", "Fuel"].map(name => {
    const meter = node("div");
    meter.className = "powerMeter";
    const number = node("strong", "power" + name);
    const bar = node("progress");
    bar.max = 100;
    bar.setAttribute("aria-label", "Simulated " + name);
    meter.append(node("span", null, name), number, bar);
    readouts.append(meter);
    return {number,bar};
  });
  const lights = node("div", "powerLamps");
  lights.setAttribute("role", "group");
  lights.setAttribute("aria-label", "Power lamps");
  const lamps = indicators.map(([key,label]) => {
    const lamp = node("span", null, label);
    lamp.dataset.powerLamp = key;
    lamp.setAttribute("role", "img");
    lights.append(lamp);
    return lamp;
  });
  readouts.append(lights);

  const controls = node("div", "powerControls");
  const presets = node("div", "powerPresets");
  presets.setAttribute("role", "group");
  presets.setAttribute("aria-label", "Power presets with full fuel");
  presets.append(node("span", null, "Preset"));
  const buttons = {};
  function button(action, label, hint, group = controls) {
    const item = node("button", null, label);
    item.type = "button";
    item.title = hint;
    item.dataset.powerAction = action;
    item.onclick = () => command(action);
    buttons[action] = item;
    group.append(item);
  }
  button("battery", "Battery", "Toggle simulated battery power");
  button("starter", "Starter", "Start the RPM animation when ready and fuel is available");
  button("shutdown", "Stop", "Stop the RPM animation and leave the battery on");
  button("powerDown", "Power down", "Switch the battery off and stop the RPM animation");
  button("lampTest", "Lamp test", "Toggle the power lamp test");
  button("cold", "Cold", "Reset to cold with full fuel", presets);
  button("parked", "Parked", "Reset to idle on the simulated ramp", presets);
  button("running", "Airborne", "Reset to idle with airborne test readings and full fuel", presets);
  const batteryLevel = node("span", "powerBattery");
  batteryLevel.setAttribute("aria-hidden", "true");
  buttons.battery.append(batteryLevel);
  controls.append(presets);

  const timeline = node("div","startReview");
  const pace = node("select","startPace");
  pace.setAttribute("aria-label","Start animation pace");
  pace.append(new Option("Review at your pace","1"), new Option("Quick test · 3 s","0"));
  pace.onchange = () => command("review",Number(pace.value));
  const progress = node("input","startProgress");
  progress.type = "range";
  progress.min = 0;
  progress.max = 100;
  progress.setAttribute("aria-label","Start animation position");
  progress.onchange = () => command("progress",Number(progress.value)/100);
  const cue = node("button","startCue");
  cue.type = "button";
  cue.onclick = () => command(state.starter ? "progress" : "check",1);
  const stage = node("span","checkStage");
  stage.setAttribute("role","status");
  timeline.append(pace, progress, stage, cue, node("span",null,"Visual study · Mk1 timing unknown"));
  const note = node("div", "powerNote");
  const status = node("p", "powerStatus");
  status.setAttribute("role", "status");
  note.append(node("p", null, "Demo scale · 100% = 1,636 kg. Presets refill fuel. The recorder covers bench controls only."), status);
  panel.append(readouts, controls, timeline, note);
  document.getElementById("studioExtras").append(panel);

  let state, locked = true, busy = false, error = "";
  function refresh() {
    const powered = state?.battery === 1;
    const unavailable = !state || locked || busy;
    const canStart = state?.phase === 1 && powered && state.fuelPct > 0;
    const canStop = state?.starter === 1 || state?.running === 1;
    const scrubbing = Boolean(state?.starter && state.review);
    pace.disabled = unavailable || Boolean(state?.starter);
    progress.hidden = !scrubbing;
    progress.disabled = unavailable || !scrubbing;
    cue.hidden = !scrubbing && ![1,2].includes(state?.checkState);
    cue.disabled = unavailable || cue.hidden || (state?.checkState===2 && !state.link);
    write(cue, scrubbing ? "Finish start" : state?.checkState===1 ? "Check Blender link" : "Close check");
    const outcome = state?.link===1 ? "Blender · 6 screens, 6 grip parts, 5 lamps linked" :
      state?.link===-1 ? "Blender · Missing bindings" : state?.link===-2 ? "No reply from Blender" : "Waiting for Blender…";
    const labels = ["Link check inactive", "Link unchecked", outcome, outcome];
    write(stage, state?.starter ? (scrubbing ? "Release to set · throttle follows" : "Quick test in progress") :
      labels[state?.checkState] || "");
    for (const [name, item] of Object.entries(buttons)) {
      item.disabled = unavailable ||
        (name === "starter" && !canStart) || (name === "shutdown" && !canStop) ||
        ((name === "powerDown" || name === "lampTest") && !powered);
    }
    const message = !state ? "Waiting for data" : locked ? "Controls locked" :
      busy ? "Sending…" : error || (state.lampTest ? "Lamp test on" :
        state.selfTest ? "Self-test" : state.fuelPct === 0 ? "Fuel empty" : "");
    status.toggleAttribute("data-error", Boolean(error && !unavailable));
    write(status,message);
  }
  async function command(action, value=1) {
    if (locked || busy || !state || buttons[action]?.disabled) return;
    const level = action === "battery" || action === "lampTest" ? 1-state[action] : value;
    busy = true;
    error = "";
    refresh();
    try {
      await send(action,level);
    } catch (reason) {
      error = reason?.message || "Power command failed. Try again.";
    } finally {
      busy = false;
      render(state,locked);
    }
  }
  function render(snapshot, isLocked = false) {
    state = snapshot;
    locked = isLocked;
    const name = phases[state?.phase] || "Offline";
    if (panel.dataset.phase !== name) panel.dataset.phase = name;
    write(phase,name);
    if (state) {
      panel.dataset.review = pace.value = String(state.review);
      if (!busy && !progress.matches(":active")) progress.value = String(Math.round(100*state.progress));
    }
    write(batteryLevel,state ? (state.battery ? "On" : "Off") : "—");
    for (const action of ["battery","lampTest"]) {
      buttons[action].setAttribute("aria-pressed", String(state?.[action] === 1));
    }
    for (const [i,key] of ["rpmPct","fuelPct"].entries()) {
      const value = state?.[key];
      const {number,bar} = meters[i];
      const valid = Number.isFinite(value);
      write(number, valid ? (value > 0 && value < .1 ? "<0.1%" : value.toFixed(1)+"%") : "—");
      const pct = valid ? value : 0;
      if (bar.value !== pct || !bar.hasAttribute("value")) bar.value = pct;
    }
    indicators.forEach(([key,label],i) => {
      const on = state?.[key] === 1;
      const lamp = lamps[i];
      lamp.toggleAttribute("data-lit",on);
      lamp.setAttribute("aria-label", label + (state ? (on ? " on" : " off") : " unavailable"));
    });
    refresh();
  }
  render(null,true);
  return {render};
}
