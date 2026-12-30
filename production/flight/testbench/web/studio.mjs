// These names are also the view identifiers understood by the preview.
export const views = Object.freeze([
  "Pilot", "Panel", "Chase", "Port wing", "Starboard wing", "Exterior", "Trailing edges",
  "Tail", "Underside", "Nose wheels", "Main wheels", "Nose bay", "Canopy", "Canopy hinge", "Air brakes",
  "Port light", "Starboard light", "Fin lights", "Nose lights", "Rear rim", "Door edges", "HUD", "Upper panel"
]);

export const c08Views = Object.freeze([
  "Look down", "Throttle grip", "Throttle slot", "Footwells", "Left console", "Right console", "Right rail"
]);

export const c09Views = Object.freeze(["Centre grip","Stick travel","Lap straps","Vacant seat"]);

export const c10Views = Object.freeze(["Head pad","Shoulder web","Left ledge","Right ledge"]);

export const c12Views = Object.freeze(["Pedal face","Left keys","Right lenses","Grip back"]);

// Detail groups are additive. A release can use only its own angles and earlier groups.
export const c14Views = Object.freeze(["Throttle shell","Right dials","Right pedal","Boot folds"]);
export const c17Views = Object.freeze(["Tray edge","Left shelf","Left bolster","Right bolster"]);
export const c19Views = Object.freeze(["Left liner","Right liner","Left corner","Right corner"]);
export const c21Views = Object.freeze(["Low strap","Over keeper","Pan cover","Heel plates"]);
export const c23Views = Object.freeze(["Tray return","Right plates","Left joint","Right joint"]);
export const c25Views = Object.freeze(["Right fitting","Upper return","Below mirror","Across frame"]);
export const c27Views = Object.freeze(["Dial clearance","Crown seam","Left pedal fold","Right pedal fold"]);
export const c29Views = Object.freeze(["Key clearance","Left end","Front inserts","Rear inserts"]);
export const c31Views = Object.freeze(["Left sill end","Right sill end"]);
const groups = new Map([["V81",c08Views],["V82",c09Views],["V83",c10Views],
  ["V84",c12Views],["V85",c14Views],["V86",c17Views],
  ["V87",c19Views],["V88",c21Views],["V89",c23Views],
  ["V90",c25Views],["V91",c27Views],["V92",c29Views],["V93",c31Views]]);
export const detailViews = Object.freeze([...groups.values()].flat());

export function cameraNames(revision) {
  if (!groups.has(revision)) return views;
  const names = [...views];
  for (const [id,group] of groups) {
    names.push(...group);
    if (id===revision) break;
  }
  return names;
}

// Group by area from V92 onward. Earlier editions keep their original ordering.
const inspectionAreas = [
  ["Pilot and displays", ["Pilot", "Look down", "Panel", "Upper panel", "HUD"]],
  ["Throttle and left console", ["Throttle grip", "Throttle shell", "Throttle slot", "Left console", "Left keys",
    "Key clearance", "Left end", "Left shelf", "Left corner"]],
  ["Centre stick and pedals", ["Centre grip", "Grip back", "Stick travel", "Boot folds", "Footwells",
    "Pedal face", "Right pedal", "Left pedal fold", "Right pedal fold", "Heel plates",
    "Left joint", "Right joint"]],
  ["Right console", ["Right console", "Front inserts", "Rear inserts", "Right lenses", "Right plates",
    "Right dials", "Dial clearance", "Tray edge", "Tray return", "Right corner",
    "Right rail"]],
  ["Seat and harness", ["Vacant seat", "Head pad", "Shoulder web", "Lap straps", "Low strap",
    "Over keeper", "Pan cover", "Left bolster", "Right bolster", "Crown seam"]],
  ["Sills and canopy", ["Left ledge", "Right ledge", "Left liner", "Right liner", ...c31Views, "Across frame",
    "Upper return", "Below mirror", "Right fitting", "Canopy", "Canopy hinge"]],
  ["Airframe", ["Chase", "Exterior", "Port wing", "Starboard wing", "Trailing edges",
    "Tail", "Underside", "Air brakes", "Rear rim"]],
  ["Landing gear", ["Nose wheels", "Main wheels", "Nose bay", "Door edges"]],
  ["Exterior lights", ["Port light", "Starboard light", "Fin lights", "Nose lights"]]
];

function element(tag, id, text) {
  const node = document.createElement(tag);
  if (id) node.id = id;
  if (text) node.textContent = text;
  return node;
}

export function studio({sendView, revision}) {
  const options = cameraNames(revision);
  const cockpit = document.getElementById("cockpit");
  const panel = element("section", "studioPanel");
  const controls = element("div", "studioControls");
  const label = element("label", null, "Blender camera");
  label.htmlFor = "studioView";
  panel.setAttribute("aria-label", "Blender preview");
  const select = element("select", "studioView");
  const areas = ["V92","V93"].includes(revision) ? inspectionAreas : [[null, options]];
  for (const [area, names] of areas) {
    const parent = area ? element("optgroup") : select;
    if (area) {
      parent.label = area;
      select.append(parent);
    }
    for (const name of names) {
      if (!options.includes(name)) continue;
      const option = element("option", null, name);
      option.value = name;
      parent.append(option);
    }
  }
  const quick = element("div", "studioQuick");
  quick.setAttribute("role", "group");
  quick.setAttribute("aria-label", "Camera shortcuts");
  const buttons = views.slice(0,5).map((name,i) => {
    const button = element("button", null, name);
    button.type = "button";
    button.dataset.studioView = name;
    button.title = name + " · Alt+" + (i+1);
    button.setAttribute("aria-keyshortcuts", "Alt+" + (i+1));
    const number = element("kbd", null, String(i+1));
    number.setAttribute("aria-hidden", "true");
    button.append(number);
    button.onclick = () => choose(name);
    quick.append(button);
    return button;
  });
  const info = element("div", "studioInfo");
  const help = element("p", "studioHelp",
    "Alt/Option + 1–5 · Keep the Cockpit tab focused and Blender visible. Data is simulated.");
  const status = element("p", "studioStatus");
  status.setAttribute("role", "status");
  select.setAttribute("aria-describedby", help.id);
  controls.append(label, select, quick);
  info.append(help, status);
  panel.append(controls, info);
  cockpit.querySelector(".pitLayout").before(panel, element("div", "studioExtras"));

  // Only commit the selection when the server accepts it. One request at a
  // time prevents a late reply from overwriting a more recent selection.
  let current = views[0], pending = "";
  function render(error = "") {
    panel.dataset.phase = pending ? "pending" : error ? "error" : "ready";
    controls.setAttribute("aria-busy", String(Boolean(pending)));
    select.value = pending || current;
    select.disabled = Boolean(pending);
    for (const button of buttons) {
      const name = button.dataset.studioView;
      button.setAttribute("aria-pressed", String(name === current));
      button.setAttribute("aria-disabled", String(Boolean(pending)));
      button.toggleAttribute("data-pending", name === pending);
    }
    status.textContent = pending ? "Selecting " + pending + "…" : error || current + " selected";
  }
  async function choose(name) {
    if (pending || !options.includes(name)) {
      select.value = pending || current;
      return;
    }
    if (name === current && panel.dataset.phase === "ready") return;
    pending = name;
    render();
    let error = "";
    try {
      await sendView(name);
      current = name;
    } catch (reason) {
      error = "Could not select " + name + ". " + (reason?.message || "Try again.");
    } finally {
      pending = "";
      render(error);
    }
  }
  select.onchange = () => choose(select.value);
  render();

  // The Mac Option key changes event.key, so match the physical digit.
  window.addEventListener("keydown", event => {
    if (!event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.repeat ||
        event.isComposing || event.defaultPrevented || cockpit.hidden || document.hidden ||
        event.target.isContentEditable || event.target.closest?.("form, input, select, textarea") ||
        !/^Digit[1-5]$/.test(event.code)) return;
    event.preventDefault();
    choose(views[Number(event.code[5])-1]);
  });
}
