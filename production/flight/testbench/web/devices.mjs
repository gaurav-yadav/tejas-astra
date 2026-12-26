// Browser controller numbers are local, zero-based and deliberately unassigned on load.
export function changes(mapping, pad, previous) {
  const next = new Map();
  const events = [];
  for (const binding of mapping) {
    const { id, axis, index, invert } = binding;
    const raw = axis ? pad.axes[index] : Number(pad.buttons[index]?.pressed);
    if (!Number.isFinite(raw)) throw new Error("Controller layout changed");
    const value = axis ? Math.round(Math.max(-1, Math.min(1, invert ? -raw : raw)) * 1000) / 1000 : raw;
    next.set(id, value);
    // Opening with a button held must not trigger a toggle.
    if (previous.has(id) ? previous.get(id) !== value : axis) events.push([id, value]);
  }
  return { next, events };
}

export function gamepad(rows, send, release, locked) {
  const el = id => document.getElementById(id);
  const status = el("padStatus"), select = el("padSelect"), box = el("padBindings");
  const enable = el("enablePad");
  let active, previous = new Map(), mapping = [];
  function stop(message) {
    if (active) {
      active = null;
      previous.clear();
      release();
    }
    select.disabled = false;
    box.inert = false;
    enable.textContent = "Enable input";
    if (message) status.textContent = message;
  }
  function current() {
    return navigator.getGamepads?.()[Number(select.value)];
  }
  function rebuild() {
    stop();
    box.replaceChildren();
    const pad = current();
    if (!pad) return;
    for (const row of rows) {
      const axis = row.mode === "axis";
      const div = document.createElement("div");
      const list = document.createElement("select");
      list.setAttribute("aria-label", row.label + (axis ? " axis" : " button"));
      list.add(new Option("Unassigned", ""));
      const length = axis ? pad.axes.length : pad.buttons.length;
      for (let i = 0; i < length; i++) list.add(new Option((axis ? "Axis " : "Button ") + i, i));
      const label = document.createElement("label");
      label.textContent = row.label + (axis ? " · axis" : "");
      label.htmlFor = list.id = "map" + row.id;
      div.append(label, list);
      if (axis) {
        const invert = document.createElement("input");
        invert.type = "checkbox";
        const wrap = document.createElement("label");
        wrap.append(invert, "Flip");
        div.append(wrap);
      }
      box.append(div);
    }
  }
  function scan() {
    stop();
    select.replaceChildren();
    el("gamepad").hidden = true;
    try {
      const all = Array.from(navigator.getGamepads?.() ?? []).filter(Boolean);
      for (const pad of all) select.add(new Option(pad.id, pad.index));
      status.textContent = all.length ? "Choose inputs below. Axis −1 is minimum and +1 is maximum. Flip as needed." :
        "No controller detected. Press a button on the controller and scan again.";
      el("gamepad").hidden = !all.length;
      if (all.length) rebuild();
    } catch {
      status.textContent = "Controller access unavailable. Keyboard and pointer inputs still work.";
    }
  }
  select.onchange = rebuild;
  el("scan").onclick = scan;
  el("clearPad").onclick = () => { rebuild(); status.textContent = "Assignments cleared."; };
  enable.onclick = () => {
    if (active) return stop("Controller input disabled.");
    if (locked()) { status.textContent = "Stop playback and resume manual mode before enabling."; return; }
    const pad = current();
    if (!pad) return scan();
    const used = new Set();
    mapping = [];
    for (const row of rows) {
      const list = el("map" + row.id);
      if (list.value === "") continue;
      const axis = row.mode === "axis";
      const key = (axis ? "axis" : "button") + list.value;
      if (used.has(key)) { status.textContent = "One input has two assignments. Choose a different input."; return; }
      used.add(key);
      mapping.push({id:row.id, axis, index:Number(list.value), invert:list.parentNode.querySelector("input")?.checked});
    }
    if (!mapping.length) { status.textContent = "Choose at least one button or axis."; return; }
    active = { index:pad.index, id:pad.id };
    enable.textContent = "Disable input";
    box.inert = true;
    select.disabled = true;
    status.textContent = "Controller active · " + mapping.length + " assignments. Focus loss disables input.";
  };
  function poll() {
    if (!active) return;
    try {
      const pad = current();
      if (!pad?.connected || pad.id !== active.id || pad.index !== active.index)
        return stop("Controller disconnected. Inputs released.");
      const updates = changes(mapping, pad, previous);
      previous = updates.next;
      for (const [id, value] of updates.events) send(id, value);
    } catch {
      stop("Controller unavailable. Scan again.");
    }
  }
  return { poll, active: () => Boolean(active), disable: () => {
    if (active) stop("Controller inactive. Enable input to resume.");
  }};
}
