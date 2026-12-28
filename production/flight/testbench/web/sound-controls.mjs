// The host owns synthesis and temporary muting. No audio is requested at mount.
const choices = [
  ["auto","Auto","Follow the selected Blender camera"],
  ["seat","Seat","Listen from the cockpit"],
  ["outside","Outside","Listen from outside the aircraft"]
];

function node(tag,id,text) {
  const item = document.createElement(tag);
  if (id) item.id = id;
  if (text) item.textContent = text;
  return item;
}

export function soundControls({enable,volume,perspective}) {
  const panel = node("section","soundPanel");
  panel.setAttribute("aria-label","Illustrative sound effects");
  const main = node("div","soundMain");
  const title = node("span","soundTitle","Sound effects");
  const toggle = node("button","soundToggle","Off");
  toggle.type = "button";
  toggle.setAttribute("aria-labelledby",title.id);
  const status = node("span","soundStatus");
  status.setAttribute("role","status");
  main.append(title,toggle,status);

  const level = node("div","soundLevel");
  const label = node("label",null,"Volume");
  const slider = node("input","soundVolume");
  slider.type = "range";
  slider.min = "0";
  slider.max = "100";
  slider.step = "1";
  slider.value = "25";
  label.htmlFor = slider.id;
  const percent = node("span","soundPercent");
  percent.setAttribute("aria-hidden","true");
  level.append(label,slider,percent);

  const group = node("div","soundPerspective");
  group.setAttribute("role","group");
  group.setAttribute("aria-label","Listening position");
  let online=false, muted=false, enabled=false, pending=false, error="", position="auto";
  const buttons = choices.map(([key,text,hint])=>{
    const button = node("button",null,text);
    button.type = "button";
    button.title = hint;
    button.dataset.perspective = key;
    button.onclick = ()=>{
      if (!online || key===position) return;
      perspective(key);
      position = key;
      draw();
    };
    group.append(button);
    return button;
  });
  panel.append(main,level,group);
  document.getElementById("studioExtras").append(panel);

  function updateLevel() {
    percent.textContent = slider.value+"%";
    slider.setAttribute("aria-valuetext",percent.textContent);
  }
  slider.oninput = ()=>{
    if (!online) return;
    updateLevel();
    volume(Number(slider.value)/100);
  };

  function draw() {
    const phase = !online ? "offline" : pending ? "pending" : error ? "error" :
      muted && enabled ? "muted" : enabled ? "on" : "off";
    panel.dataset.phase = phase;
    // A temporarily suspended preview keeps the preference and can be turned off.
    toggle.disabled = !online || (muted && !enabled);
    toggle.setAttribute("aria-disabled",String(toggle.disabled || pending));
    toggle.setAttribute("aria-busy",String(pending));
    toggle.setAttribute("aria-pressed",String(enabled));
    toggle.textContent = enabled ? "On" : "Off";
    const message = !online ? "Offline" : pending ? "Updating…" : error ||
      (muted ? "Paused" : "Illustrative");
    if (status.textContent!==message) status.textContent = message;
    slider.disabled = !online;
    for (const button of buttons) {
      button.disabled = !online;
      button.setAttribute("aria-pressed",String(position===button.dataset.perspective));
    }
  }

  toggle.onclick = async ()=>{
    if (pending || toggle.disabled) return;
    const requested = !enabled;
    pending = true;
    error = "";
    draw();
    try {
      // Invoke directly in the click handler so browser user activation is intact.
      enabled = await enable(requested);
      if (enabled!==requested) error = "Try again";
    } catch {
      error = "Try again";
    } finally {
      pending = false;
      draw();
    }
  };
  function render(isOnline,isMuted) {
    if (online===Boolean(isOnline) && muted===Boolean(isMuted)) return;
    online = Boolean(isOnline);
    muted = Boolean(isMuted);
    draw();
  }
  updateLevel();
  draw();
  return {render};
}
