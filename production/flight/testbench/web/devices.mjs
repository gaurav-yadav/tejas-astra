// Browser controller numbers are zero-based and deliberately unassigned on load.
import {assignments,calibrated,changes,decodeProfile,defaults,encodeProfile,singleEnded,validateTune} from "./controller.mjs";
export {changes};

function create(tag,text,cls) {
  const item = document.createElement(tag);
  if (text) item.textContent = text;
  if (cls) item.className = cls;
  return item;
}
function button(text,action) {
  const item = create("button",text,"outline");
  item.type = "button";
  item.onclick = action;
  return item;
}

// Return a complete draft on demand. A failed edit never changes an active
// mapping, and the preview only reads the browser's controller state.
function editor(row,pad,container) {
  const axis = row.mode === "axis", single = singleEnded(row);
  const div = create("div"), label = create("label",row.label);
  const list = create("select");
  label.htmlFor = list.id = "map"+row.id;
  list.setAttribute("aria-label",row.label+(axis?" axis":" button"));
  list.add(new Option("Unassigned",""));
  const count = axis ? pad.axes.length : pad.buttons.length;
  for (let i=0;i<count;i++) list.add(new Option((axis?"Axis ":"Button ")+i,i));
  div.append(label,list);
  container.append(div);
  const result = {
    set(binding) { list.value = binding ? String(binding.index) : ""; },
    read() { return list.value === "" ? null : {id:row.id,index:Number(list.value)}; }
  };
  if (!axis) return result;

  const flip = create("input"), wrap = create("label");
  flip.id = "flip"+row.id;
  flip.type = "checkbox";
  flip.setAttribute("aria-label","Flip "+row.label);
  wrap.append(flip,"Flip");
  div.append(wrap);
  const details = create("details","", "axisTune"), summary = create("summary");
  const live = create("output");
  live.id = "preview"+row.id;
  live.setAttribute("aria-live","off");
  summary.append("Calibrate ",live);
  const fields = create("div","","axisFields"), controls = {};
  for (const [key,title] of [["min","Low"],["centre","Centre"],["max","High"],["deadzone","Dead zone %"]]) {
    if (single && key === "centre") continue;
    const entry = create("input");
    entry.type = "number";
    entry.id = key+row.id;
    entry.min = key === "deadzone" ? "0" : "-1";
    entry.max = key === "deadzone" ? "50" : "1";
    entry.step = key === "deadzone" ? "1" : ".001";
    entry.setAttribute("aria-label",row.label+" "+title);
    const prompt = create("label",title);
    prompt.append(entry);
    fields.append(prompt);
    controls[key] = entry;
  }
  const tune = () => ({
    min:controls.min.valueAsNumber, centre:single ? 0 : controls.centre.valueAsNumber,
    max:controls.max.valueAsNumber, deadzone:controls.deadzone.valueAsNumber/100, flip:flip.checked
  });
  function fill(values) {
    for (const [key,input] of Object.entries(controls))
      input.value = key === "deadzone" ? values[key]*100 : values[key];
    flip.checked = values.flip;
  }
  const reset = button("Reset axis",()=>fill(defaults()));
  const tip = create("p",single ? "Enter the raw limits. Dead zone applies at idle." :
    "Enter the raw limits and resting centre. Dead zone applies around the centre.");
  details.append(summary,fields,tip,reset);
  div.append(details);
  fill(defaults());
  return {
    set(binding) { result.set(binding); fill(binding?.tune ?? defaults()); },
    read() { const assigned = result.read(); return assigned && {...assigned,tune:tune()}; },
    preview(device) {
      const index = list.value;
      let text = "";
      if (index !== "") {
        const raw = device?.axes[Number(index)];
        if (Number.isFinite(raw)) {
          const draft = tune();
          try {
            validateTune(draft,single);
            const value = calibrated(raw,draft,single);
            text = raw.toFixed(3)+" → "+Math.round((single?(value+1)/2:value)*100)+"%";
          } catch { text = "Check limits"; }
        } else text = "Unavailable";
      }
      if (live.textContent !== text) live.textContent = text;
    }
  };
}

export function gamepad(rows,send,release,locked) {
  const el = id => document.getElementById(id);
  const status = el("padStatus"), select = el("padSelect"), box = el("padBindings");
  const enable = el("enablePad"), section = el("gamepad");
  status.setAttribute("role","status");
  let active, selected, previous = new Map(), mapping = [], editors = new Map();
  let previewAt = 0;
  const monitor = create("div","","padMonitor");
  monitor.id = "padMonitor";
  monitor.setAttribute("aria-label","Raw controller inputs");
  const help = create("p","Move a control to identify its number. Review the raw and adjusted values before enabling. Keyboard bindings remain available.");
  const profile = create("details","","padProfile");
  profile.id = "padProfile";
  const json = create("textarea");
  json.id = "padJSON";
  json.setAttribute("aria-label","Controller profile JSON");
  json.spellcheck = false;
  json.maxLength = 16384;
  json.rows = 3;
  // Keyboard shortcuts must not turn ordinary pasted or typed text into inputs.
  json.onkeydown = e=>e.stopPropagation();
  const encode = button("Show profile",()=>profileAction(false));
  const decode = button("Apply profile",()=>profileAction(true));
  encode.id = "padEncode";
  decode.id = "padDecode";
  profile.append(create("summary","Session profile"),create("p",
    "Copy the JSON to keep your setup. Paste it on a controller with matching input counts and check each control before enabling."),json,encode,decode);
  box.before(help,monitor);
  box.after(profile);

  function stop(message) {
    if (active) {
      active = null;
      previous.clear();
      release();
    }
    select.disabled = false;
    box.inert = false;
    profile.inert = false;
    enable.textContent = "Enable input";
    if (message && status.textContent !== message) status.textContent = message;
  }
  function current() {
    const pad = navigator.getGamepads?.()[Number(select.value)];
    if (!pad?.connected || pad.index !== Number(select.value))
      throw Error("Controller disconnected. Scan again.");
    if (selected && (selected.id !== pad.id || selected.index !== pad.index ||
        selected.axes !== pad.axes.length || selected.buttons !== pad.buttons.length))
      throw Error("Controller disconnected or layout changed. Scan again.");
    return pad;
  }
  function read() { return Array.from(editors.values(),control=>control.read()).filter(Boolean); }
  function profileAction(load) {
    if (active) return;
    try {
      const pad = current();
      if (load) {
        const next = new Map(decodeProfile(json.value,rows,pad).map(b=>[b.id,b]));
        for (const [id,control] of editors) control.set(next.get(id));
        status.textContent = "Profile loaded. Verify the preview before enabling input.";
      } else {
        json.value = encodeProfile(read(),rows,pad);
        json.focus();
        json.select();
        status.textContent = "Profile ready to copy. This tab does not save it to disk.";
      }
    } catch (error) { status.textContent = error.message; }
  }
  function rebuild() {
    stop();
    box.replaceChildren();
    monitor.textContent = "";
    editors.clear();
    selected = null;
    try {
      const pad = current();
      selected = {index:pad.index,id:pad.id,axes:pad.axes.length,buttons:pad.buttons.length};
      for (const group of [true,false]) {
        box.append(create("h4",group ? "Axes" : "Buttons"));
        for (const row of rows) if ((row.mode === "axis") === group)
          editors.set(row.id,editor(row,pad,box));
      }
      status.textContent = "Choose inputs below. Axis −1 is minimum and +1 is maximum. Flip as needed.";
      preview(pad);
      return true;
    } catch (error) {
      status.textContent = error.message;
      return false;
    }
  }
  function scan() {
    stop();
    selected = null;
    select.replaceChildren();
    section.hidden = true;
    try {
      const all = Array.from(navigator.getGamepads?.() ?? []).filter(pad=>pad?.connected);
      for (const pad of all) select.add(new Option(pad.id+" · "+pad.index,pad.index));
      section.hidden = !all.length;
      if (all.length) rebuild();
      else status.textContent = "No controller detected. Press a button on the controller and scan again.";
    } catch {
      status.textContent = "Controller access unavailable. Keyboard and pointer inputs still work.";
    }
  }
  select.onchange = rebuild;
  el("scan").onclick = scan;
  el("clearPad").onclick = () => { if (rebuild()) status.textContent = "Assignments cleared."; };
  enable.onclick = () => {
    if (active) return stop("Controller input disabled.");
    if (locked()) { status.textContent = "Stop playback and resume manual mode before enabling."; return; }
    try {
      const pad = current();
      mapping = assignments(read(),rows,pad);
      const first = changes(mapping,pad,new Map());
      // Remember only buttons on enable. The first axis sample must reach Lua.
      previous = new Map(mapping.filter(b=>!b.axis).map(b=>[b.id,first.next.get(b.id)]));
      active = true;
      enable.textContent = "Disable input";
      box.inert = profile.inert = true;
      select.disabled = true;
      status.textContent = "Controller active · "+mapping.length+" assignments. Focus loss disables input.";
    } catch (error) { status.textContent = error.message; }
  };
  function preview(pad) {
    const values = pad ? Array.from(pad.axes,(x,i)=>"A"+i+" "+(Number.isFinite(x)?x.toFixed(3):"—")) : [];
    if (pad) for (const [i,b] of pad.buttons.entries()) if (b?.pressed) values.push("Button "+i);
    const text = pad ? values.join("   ") || "Press a button to see its number." : "Disconnected";
    if (monitor.textContent !== text) monitor.textContent = text;
    for (const control of editors.values()) control.preview?.(pad);
  }
  function poll() {
    const visible = selected && !section.hidden && !el("bindings").hidden;
    const show = visible && performance.now() >= previewAt;
    if (!active && !show) return;
    if (show) previewAt = performance.now()+90;
    try {
      const pad = current();
      if (show) preview(pad);
      if (!active) return;
      const updates = changes(mapping,pad,previous);
      previous = updates.next;
      for (const [id,value] of updates.events) send(id,value);
    } catch (error) {
      preview(null);
      stop(error?.message?.includes("disconnected") ? error.message : "Controller unavailable. Scan again.");
    }
  }
  return {poll,active:()=>Boolean(active),disable:()=>{
    if (active) stop("Controller inactive. Enable input to resume.");
  }};
}
