// All three galleries read local scripts so comparisons work offline.
(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const distance = document.body.dataset.study === "distance";
  const paired = document.body.dataset.study === "poses";
  const records = paired ? window.TEJAS_POSES : distance ? window.TEJAS_DISTANCE : window.TEJAS_AIRCRAFT;
  const [w,h] = paired ? [1600,900] : [1920,1080];
  const notice = byId("notice");
  const figure = document.querySelector("figure");
  const stage = byId("stage"), wipe = byId("wipe");
  if (!records) {
    notice.textContent = "The frame records are missing. Open the complete gallery folder from the checkout.";
    figure.hidden = true;
    return;
  }
  // Framing picks for the six authored views. A detail is a crop of the
  // same 1920 × 1080 file. No new information is added by enlarging it.
  const planes = {
    parked:["Parked", "Port quarter · canopy closed", [552,558,820],
      "Check the windscreen, sill and shoulder. The gear is down and the tank pair is hidden."],
    raised:["Canopy", "Starboard quarter · canopy open", [1330,485,758],
      "The raised canopy is seen across the seat. Compare the frame and the fixed windscreen."],
    sill:["Cockpit", "Port sill · installed controls", [912,582,822],
      "Look at the centre stack, display surrounds and seat through the open side. The screens carry authored test artwork."],
    doors:["Gear", "Lower surface · gear in transit", [938,551,968],
      "Both tank shells are visible in this view only. Check the forward bays, main covers and paired markings."],
    clean:["Flight", "Upper quarter · gear stowed", [714,536,950],
      "Check the upper skin and closed rear panels. The presentation floor is hidden for this pose."],
    brakes:["Airbrakes", "Port rear quarter · airbrakes raised", [1032,534,886],
      "The near brake, opening and light hardware sit beside the fin. The far brake is partly occluded."]
  };
  const ranges = [
    ["Close", "canopy", "canopyR"],
    ["Nose", "nose", "noseR"],
    ["Whole aircraft", "full", "opposite"]
  ];
  const versions = paired ? {first:"First", second:"Second"}
                 : distance ? {Full:"Full detail", Reduced:"16 hidden", Repeat:"Repeat"}
                            : {saved:"Reopened", source:"V80", controls:"Before save"};
  const choices = Object.keys(versions), base = choices[0];
  const keys = Object.keys(paired ? records : planes);
  const views = paired ? Object.values(records).map(r => r.label)
              : distance ? ranges.map(r => r[0]) : Object.values(planes).map(r => r[0]);
  const buttons = [];
  let view = 0, side = 0, pose = "closed", selected = base, split = false, detail = false;
  let sequence = 0, activeJob, lastAlternate = choices[1];

  function group(parent, kind, label, options, active, pick) {
    const row = document.createElement("div");
    row.className = "group";
    row.dataset.kind = kind;
    row.setAttribute("role", "group");
    row.setAttribute("aria-label", label);
    if (kind !== "tools") {
      const title = document.createElement("b");
      title.textContent = label;
      row.append(title);
    }
    options.forEach((text,i) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = text;
      button.addEventListener("click", () => { pick(i); update(); });
      buttons.push(() => {
        if (paired && kind === "version") button.textContent = versions[choices[i]];
        button.setAttribute("aria-pressed", String(active(i)));
      });
      row.append(button);
    });
    byId(parent).append(row);
  }
  function choose(i) {
    selected = choices[i];
    if (selected === base) split = false;
    else lastAlternate = selected;
  }
  function tool(i) {
    if (i === 1) { detail = !detail; return; }
    split = !split;
    if (split && selected === base) selected = lastAlternate;
  }
  group("views", "view", "View", views, i => i === view, i => { view=i; });
  if (distance) {
    group("views", "side", "Side", ["Port", "Starboard"], i => i === side, i => { side=i; });
    group("views", "pose", "Canopy", ["Closed","Open"], i => i === Number(pose==="open"),
      i => { pose = i ? "open" : "closed"; });
  }
  group("compare","version", "Image", Object.values(versions), i => choices[i] === selected, choose);
  group("compare","tools", "Inspection", ["Split","Detail crop"], i => i ? detail : split, tool);
  const imageURL = (key, version) => "frames/" + (paired
    ? records[key][version][0]+".webp" : records[key].gallery[version].file);
  const count = n => n.toLocaleString("en-US");
  function describe(key) {
    const entry=records[key];
    if (paired) {
      const {name,note,crop,cue,first,second}=entry;
      const stamp=split ? "Frames "+first[1]+" and "+second[1] : "Frame "+entry[selected][1];
      return {name,note,crop,metrics:cue,stamp,samples:64};
    }
    if (distance) {
      const r=entry.rows.Full, m=entry.metrics.panel;
      const x=r.detailBounds, w=x[2]-x[0], h=x[3]-x[1];
      const name=ranges[view][0]+" · "+(side ? "starboard" : "port")+" · canopy "+pose;
      const note=selected==="Repeat"
        ? "Both full-detail renders keep all controls. The repeat changes the random seed from 45 to 139 to show sampling noise."
        : "The trial hides 16 control meshes. Compare the display keys and the strips around them. The two full-detail renders give a noise reference.";
      const width=Math.max(200,1.7*w,1.5*h*16/9);
      const metrics="Panel "+w+" × "+h+" px · "+count(m.aboveNoise)+" pixels above both noise checks in the hidden trial. Repeat P99 "+m.noiseP99+"/255.";
      return {name, note, frame:r.frame, samples:r.samples, metrics,
        crop:[(x[0]+x[2])/2,(x[1]+x[3])/2,width]};
    }
    const [,name,crop,note]=planes[key], s=entry.shots.saved.settings;
    const other=selected===base?"controls":selected;
    const d=entry.metrics[other];
    const target=other==="source" ? "V80" : "before save";
    const metrics="Reopened vs "+target+" · "+count(d.differentPixels)+
      " pixels changed in the full 1920 × 1080 image · Peak "+d.maxChange+"/255.";
    return {name,crop,note,frame:s.frame,samples:s.samples,metrics};
  }

  async function load(key,version,frame) {
    const img = new Image();
    img.alt = frame.name + " — "+ versions[version];
    img.src=imageURL(key,version);
    await img.decode();
    if (img.naturalWidth!==w || img.naturalHeight!==h) throw Error("Unexpected resolution");
    if (detail) {
      const [cx,cy,width]=frame.crop, height=width*9/16;
      const x=Math.max(0,Math.min(w-width,cx-width/2));
      const y=Math.max(0,Math.min(h-height,cy-height/2));
      img.style.width = (w/width*100)+"%";
      img.style.left = (-x/width*100)+"%";
      img.style.top = (-y/height*100)+"%";
    }
    return img;
  }

  function move() {
    stage.style.setProperty("--part", wipe.value+"%");
    wipe.setAttribute("aria-valuetext",wipe.value+"% "+versions[base]+" on the left");
    byId("leftTag").hidden=split && +wipe.value<22;
    byId("rightTag").hidden=split && +wipe.value>78;
  }
  wipe.addEventListener("input", move);
  async function update() {
    const request=++sequence;
    const key=distance?ranges[view][side+1]+"."+pose:keys[view];
    if (paired) {
      for (const k of choices) {
        const [,number,label]=records[key][k];
        versions[k]=number+" · "+label;
      }
    }
    const hash="#"+key+"/"+selected+(split?"/split":"")+(detail?"/detail":"");
    if (location.hash!==hash) {
      try { history.replaceState(null, "", hash); }
      catch { location.replace(hash); }
    }
    buttons.forEach(refresh=>refresh());
    const left=split?base:selected;
    figure.setAttribute("aria-busy","true");
    try {
      const frame=describe(key);
      const [a,b]=await Promise.all([load(key,left,frame),split?load(key,selected,frame):null]);
      if (request!==sequence) return;
      byId("primary").replaceChildren(a);
      byId("secondary").replaceChildren(...(b?[b]:[]));
      byId("leftTag").textContent=versions[left];
      byId("rightTag").textContent=versions[selected];
      byId("caption").textContent=frame.name;
      const stamp=frame.stamp || "Frame "+String(frame.frame).padStart(3,"0");
      byId("stamp").textContent=stamp+" · "+
        (detail?"Enlarged crop":w+" × "+h)+" · "+frame.samples+" samples max";
      byId("note").textContent=frame.note;
      byId("metrics").textContent=frame.metrics;
      byId("original").href=imageURL(key,selected);
      byId("original").textContent=split?"Right image ↗":"Full size ↗";
      stage.classList.toggle("split",split);
      wipe.hidden=!split;
      if (key!==activeJob) wipe.value=50;
      move();
      activeJob=key;
      figure.dataset.view=key;
      figure.dataset.image=selected;
      figure.hidden=false;
      figure.setAttribute("aria-busy","false");
      notice.hidden=true;
    } catch {
      if (request!==sequence) return;
      figure.hidden=true;
      figure.setAttribute("aria-busy","false");
      byId("original").removeAttribute("href");
      notice.textContent="Cannot display "+key+". Check the local frames folder and WebP support.";
      notice.hidden=false;
    }
  }
  function restore() {
    const [key,version,...flags] = location.hash.slice(1).split("/");
    const [range,position] = key.split(".");
    if (distance) {
      view = Math.max(0, ranges.findIndex(r=>r[1]===range||r[2]===range));
      side = Number(ranges[view][2]===range);
      pose = position==="open"?"open":"closed";
    } else view = Math.max(0,keys.indexOf(key));
    selected=choices.includes(version)?version:base;
    lastAlternate=selected===base ? choices[1] : selected;
    split=flags.includes("split") && selected!==base;
    detail=flags.includes("detail");
    update();
  }
  window.addEventListener("hashchange", restore);
  document.addEventListener("keydown", e=>{
    if (e.metaKey || e.ctrlKey || e.altKey || e.target === wipe && e.key.startsWith("Arrow")) return;
    if (e.key==="ArrowRight" || e.key==="ArrowLeft") {
      view=(view+views.length+(e.key==="ArrowRight"?1:-1))%views.length;
    } else if (/^[1-3]$/.test(e.key) && Number(e.key)<=choices.length) choose(Number(e.key)-1);
    else if (e.key.toLowerCase()==="s") tool(0);
    else if (e.key.toLowerCase()==="z") tool(1);
    else return;
    e.preventDefault();
    update();
  });
  restore();
})();
