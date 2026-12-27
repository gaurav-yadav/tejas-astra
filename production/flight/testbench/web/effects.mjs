// Local visual presets. A change is shown only after the studio accepts it.
const toggles = [
  ["nav", "Nav", "Show the navigation lights"],
  ["beacon", "Beacon sample", "Preview the upper and lower indicators in this button only"],
  ["taxi", "Taxi", "Preview the taxi light when the cockpit landing light is off"],
  ["rolling", "Wheel loop", "Loop the wheel animation for visual review"],
  ["glow", "Rear glow", "Show an uncalibrated rear glow independent of the engine display"],
  ["rim", "Rim study", "Compare a second illustrative opening. Actual motion unverified."]
];
const skies = ["Day", "Dusk", "Night"];

export function effects({send}) {
  const panel = document.createElement("section");
  panel.id = "effectsPanel";
  panel.setAttribute("aria-label", "Illustrative exterior effects");
  const label = document.createElement("span");
  label.textContent = "Visual effects";
  panel.append(label);
  function group(id, title) {
    const row = document.createElement("div");
    row.id = id;
    row.setAttribute("role", "group");
    row.setAttribute("aria-label", title);
    panel.append(row);
    return row;
  }
  const switches = group("effectsToggles", "Exterior animation");
  const sky = group("effectsSky", "Scene lighting");
  const help = document.createElement("p");
  help.id = "effectsHelp";
  const landing = document.createElement("a");
  landing.href = "#switch-light";
  landing.textContent = "Cockpit landing light";
  landing.onclick = event => {
    event.preventDefault();
    const light = document.getElementById("switch-light");
    light?.scrollIntoView({block:"center"});
    light?.focus({preventScroll:true});
  };
  help.append(landing, " overrides Taxi. Beacon sample appears here only. Rear glow is independent and uncalibrated. Rim motion is unverified.");
  const status = document.createElement("p");
  status.id = "effectsStatus";
  status.setAttribute("role", "status");
  panel.append(help,status);
  document.getElementById("studioExtras").append(panel);

  let state, locked = true, pending = null;
  const controls = [];
  function add(name, key, value, hint) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = name;
    button.title = hint;
    if (key === "sky") {
      button.dataset.sky = String(value);
      sky.append(button);
    } else {
      button.dataset.effect = key;
      if (key === "beacon") {
        const sample = document.createElement("span");
        sample.id = "effectsBeacon";
        sample.setAttribute("aria-hidden","true");
        button.prepend(sample);
      }
      if (["beacon","taxi","glow","rim"].includes(key)) button.setAttribute("aria-describedby",help.id);
      switches.append(button);
    }
    button.onclick = async () => {
      if (!state || locked || pending) return;
      const next = key === "sky" ? value : 1 - state[key];
      if (next === state[key]) return;
      pending = button;
      status.textContent = "";
      draw();
      try {
        const snapshot = await send(key,next);
        if (state) state = snapshot;
      } catch (error) {
        status.textContent = "Could not update " + name + ". " + (error?.message || "Try again.");
      } finally {
        pending = null;
        draw();
      }
    };
    controls.push({button,key,value});
  }
  for (const [key,name,hint] of toggles) add(name,key,1,hint);
  skies.forEach((name,i)=>add(name,"sky",i,"Preview the "+name.toLowerCase()+" lighting preset"));

  function draw() {
    panel.setAttribute("aria-busy", String(Boolean(pending)));
    panel.toggleAttribute("data-frozen",locked);
    for (const {button,key,value} of controls) {
      button.disabled = !state || locked;
      button.setAttribute("aria-disabled", String(button.disabled || Boolean(pending)));
      button.setAttribute("aria-pressed", String(state?.[key] === value));
      button.toggleAttribute("data-pending", button === pending);
    }
  }
  function render(snapshot, isLocked = false) {
    state = snapshot;
    locked = isLocked;
    draw();
  }
  render(null,true);
  return {render};
}
