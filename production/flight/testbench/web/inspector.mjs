// The comparison cursor never sends inputs or changes the active Lua state.
export async function inspector() {
  const el = id => document.getElementById(id);
  const response = await fetch("/archive.json");
  if (!response.ok) throw new Error("Recorded motion data unavailable");
  const { actions, samples } = await response.json();
  const slider = el("reviewFrame");
  slider.max = samples.length - 1;
  const angle = n => (Math.round(n * 100) / 100) + "°";
  const rows = actions.map(item => {
    const row = document.createElement("tr");
    const cells = Array.from({ length:3 }, () => row.insertCell());
    const label = document.createElement("span"), sub = document.createElement("small");
    label.textContent = item.action.replace("AN_TJ_", "");
    sub.textContent = item.note;
    cells[0].append(label,sub);
    const owner = item.shared?.join(" + ") ?? item.owner;
    row.title = item.action + " · " + owner;
    cells[1].textContent = item.signal || (item.review === "exclude" ? "Exclude" : "—");
    el("inventory").append(row);
    return {row, item, sample:cells[2]};
  });
  function refresh() {
    const index = Number(slider.value);
    const {frame, main, nose, recorded, legs} = samples[index];
    el("sampleNo").textContent = "F " + frame + " · " + (index + 1) + " of " + samples.length;
    el("previous").disabled = index === 0;
    el("next").disabled = index === samples.length - 1;
    el("sampleFilm").currentTime = (frame - .5) / 24;
    el("spinMain").textContent = angle(main);
    el("spinNose").textContent = angle(nose);
    el("archiveLegs").textContent = [legs.left,legs.nose,legs.right].join(" / ");
    const filter = el("signalFilter").value;
    let count = 0;
    for (const {row,item,sample} of rows) {
      const name = item.action.replace("AN_TJ_", "");
      const value = recorded[name];
      let formatted = "—";
      if (value !== undefined) formatted = name === "Settle" ? value.toFixed(3) + " Z" : angle(value);
      if (name === "GearRetract_FrontSupport") formatted = legs.nose;
      if (name.startsWith("GearRetract_MainSupport")) formatted = name.endsWith("_L") ? legs.left : legs.right;
      sample.textContent = formatted;
      row.hidden = filter === "linked" && !item.signal || filter === "unlinked" && item.signal !== null ||
        filter === "recorded" && formatted === "—";
      if (!row.hidden) count++;
    }
    el("actionCount").textContent = count + " / " + actions.length;
  }
  slider.oninput = refresh;
  el("signalFilter").onchange = refresh;
  el("previous").onclick = () => { slider.stepDown(); refresh(); };
  el("next").onclick = () => { slider.stepUp(); refresh(); };
  for (const button of document.querySelectorAll("[data-frame]")) {
    button.onclick = () => {
      slider.value = samples.findIndex(sample => sample.frame === Number(button.dataset.frame));
      refresh();
    };
  }
  el("sampleFilm").src = "/cycle.mp4";
  el("sampleFilm").onloadedmetadata = refresh;
  refresh();
}
