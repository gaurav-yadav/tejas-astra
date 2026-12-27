import { annunciator } from "./lamps.mjs";
import { drawHud } from "./hud.mjs";
import {transition,points,route,plates, project, sides, names, sample, face, digit, heading, pct, list} from "./instruments.mjs";

const $ = id=>document.getElementById(id);
const all = selector=>[...$("cockpit").querySelectorAll(selector)];
const press = (button,on)=>button.setAttribute("aria-pressed",String(Boolean(on)));
const clamp = (x,min=0,max=1)=>Math.max(min,Math.min(max,x));
const toggles = {
  gear:["Gear","Down","Up","G"], canopy:["Canopy","Closed","Open","C"],
  airbrake:["Air brakes","Flush","Raised","B"], light:["Landing light","Off","On","L"]
};
const gauges = [["iasKt","IAS · KT"],["altFt","ALT · FT"],["headingDeg","Heading"],
  ["pitchDeg","Pitch"],["bankDeg","Bank"],["rpmPct","RPM · %"]];
const sliders = {throttle:"pitThrottle",brightness:"pitBrt",flood:"pitFlood",hudLevel:"pitHudLevel"};
const hints = "Select a display to enlarge it. The five buttons above each screen change its page.";

export function cockpit({commands,tap,locked,send,centre}) {
  let changed, power, originalState;
  const plate=$("pitPlate"), source=$("pitSource"), stick=$("pitStick");
  const canvases={}, originals={}, knobs={}, switches={};
  const defaults=Object.fromEntries(sides.map(key=>[key,key]));
  const pages={...defaults};
  const signals=annunciator();
  let lastSignals,disabled=true,online=false;
  let state, cycle=0, point=0, view="panel", drag, pointer;
  for (const key of Object.keys(plates)) {
    const canvas=document.createElement("canvas");
    // Downsample before projection so that fine strokes survive a small plate.
    const original=originals[key]=document.createElement("canvas");
    original.width=original.height=768;
    canvas.width=canvas.height=sides.includes(key)?240:144;
    canvas.id="pit-"+key;
    canvas.setAttribute("aria-hidden","true");
    plate.append(canvas);
    canvases[key]=canvas;
  }
  function position() {
    const width=plate.getBoundingClientRect().width;
    if (!width) return;
    for (const [key,canvas] of Object.entries(canvases)) {
      canvas.style.transform="matrix3d("+project(plates[key],width).join(",")+")";
    }
    plate.classList.add("ready");
  }
  new ResizeObserver(position).observe(plate);
  for (const [key,label] of gauges) {
    const box=document.createElement("div");
    box.innerHTML='<small>'+label+'</small><output id="read-'+key+'">—</output>';
    $("pitMeters").append(box);
  }
  for (const [key,[name,,,keycap]] of Object.entries(toggles)) {
    const b=document.createElement("button");
    b.id="switch-"+key;
    b.title=name+" ("+keycap+")";
    b.innerHTML=name+"<output></output>";
    b.onclick=()=>tap(key);
    $("pitSwitches").append(b);
    switches[key]=b;
  }
  for (const b of all("[data-lab]")) b.onclick=()=>tap(b.dataset.lab);
  function axis(key,value) {send(key,clamp(value)*2-1);}
  for (const [key,id] of Object.entries(sliders)) {
    $(id).oninput=e=>axis(key,Number(e.target.value)/100);
  }

  function hot(id,label,x,y,w,h,onClick) {
    const b=document.createElement("button");
    b.id="hot-"+id;
    b.className="hot";
    b.title=label;
    b.setAttribute("aria-label",label);
    b.style.left=x/1552*100+"%";
    b.style.top=y/873*100+"%";
    b.style.width=w/1552*100+"%";
    b.style.height=h/873*100+"%";
    b.onpointerenter=b.onfocus=()=>{$("pitHint").textContent=label;};
    b.onpointerleave=b.onblur=hint;
    b.onclick=onClick;
    plate.append(b);
    return b;
  }
  function dial(key,b) {
    b.classList.add("dial");
    b.setAttribute("role","slider");
    b.setAttribute("aria-valuemin","0");
    b.setAttribute("aria-valuemax","100");
    b.onpointerdown=e=>{
      if (e.button!==0 || locked() || drag) return;
      drag={id:e.pointerId,y:e.clientY,start:state[key]};
      b.setPointerCapture(e.pointerId);
    };
    b.onpointermove=e=>{
      if (drag?.id===e.pointerId) axis(key,drag.start+(drag.y-e.clientY)/110);
    };
    b.onlostpointercapture=e=>{if (drag?.id===e.pointerId) drag=undefined;};
    b.onwheel=e=>{
      if (locked()) return;
      e.preventDefault();
      axis(key,state[key]-Math.sign(e.deltaY)*.05);
    };
    b.onkeydown=e=>{
      const values={ArrowUp:.05,ArrowRight:.05,ArrowDown:-.05,ArrowLeft:-.05,Home:-1,End:1};
      if (!Object.hasOwn(values,e.key)) return;
      e.stopPropagation();
      e.preventDefault();
      axis(key,state[key]+values[e.key]);
    };
    knobs[key]=b;
  }
  let testHot;
  for (const cmd of commands) {
    for (const {target,x,y,w,h} of cmd.areas) {
      const title=cmd.label+(cmd.mode==="axis"?" · Drag up or down, or scroll":"");
      const b=hot(target,title,x,y,w,h);
      b.dataset.command=String(cmd.id);
      if (cmd.mode==="axis") dial(cmd.name,b);
      else if (cmd.mode==="hold") {
        b.dataset.hold=cmd.name;
        if (cmd.name==="lampTest") testHot=b;
      } else {
        if (cmd.mode==="select") b.classList.add("pageHot");
        b.onclick=()=>tap(cmd.name);
      }
    }
  }
  hot("hud","Show the head-up display",586,0,380,156,()=>choose("hud")).classList.add("zoomHot");
  for (const [key,x,y,w,h] of [["left",324,410,235,220],["centre",660,585,231,183],["right",994,410,233,220]]) {
    hot(key,"Enlarge "+key+" display",x,y,w,h,()=>choose(key)).classList.add("zoomHot");
  }
  function select(side,page) {
    if (!online || !state.panelPower) return;
    tap(side+names[page]);
  }
  Object.entries(names).forEach(([page,title])=>{
    const b=document.createElement("button");
    b.textContent=title;
    b.dataset.page=page;
    b.onclick=()=>select(view,page);
    $("pageButtons").append(b);
  });
  $("routePrev").onclick=()=>tap("prevPoint");
  $("routeNext").onclick=()=>tap("nextPoint");
  const ackHot=hot("ack","Acknowledge signal loss",1192,237,45,48,acknowledge);
  const led=[];
  for (let i=0;i<5;i++) {
    const light=document.createElement("i");
    light.className="panelLed";
    light.style.left=((350+i*38)/1552*100)+"%";
    plate.append(light);
    led.push(light);
  }
  function acknowledge() {
    if (disabled || !lastSignals?.canAck) return;
    signals.acknowledge();
    render(state,cycle);
  }
  $("ack").onclick=acknowledge;
  function enableLamps() {
    ackHot.disabled=$("ack").disabled=disabled || !lastSignals?.canAck;
    $("testLights").disabled=testHot.disabled=disabled || !lastSignals?.powered;
  }
  function showLamps(d) {
    lastSignals=signals.evaluate(state,d);
    const {warning,noted,testing,indicators}=lastSignals;
    indicators.forEach(([label,color],index)=>{
      const lamp=$("lamp"+index);
      lamp.dataset.tone=color;
      if (power) {
        const field=["battery","cautionLamp","starterLamp","runningLamp","fuelLamp"][index];
        led[index].dataset.tone=power[field]?["green","red","blue","green","amber"][index]:"off";
      } else led[index].dataset.tone=color;
      if (lamp.textContent!==label) lamp.textContent=label;
      led[index].style.opacity=state.night?".66":".92";
    });
    ackHot.classList.toggle("warning",warning);
    $("ack").classList.toggle("warning",warning);
    $("ack").textContent=noted?"ACK ✓":"ACK";
    press($("testLights"),testing);
    enableLamps();
  }
  function move(e) {
    if (e.pointerId!==pointer) return;
    const r=stick.getBoundingClientRect();
    const value=x=>Math.round(clamp((x-.5)/.4,-1,1)*100)/100;
    send("pitch",value((e.clientY-r.top)/r.height));
    send("roll",value((e.clientX-r.left)/r.width));
  }
  stick.onpointerdown=e=>{
    if (pointer!==undefined || locked() || e.button!==0) return;
    pointer=e.pointerId;
    stick.setPointerCapture(pointer);
    move(e);
  };
  stick.onpointermove=move;
  stick.onlostpointercapture=e=>{
    if (pointer===e.pointerId) {pointer=undefined;centre();}
  };
  function choose(key) {
    view=key;
    for (const b of all("[data-seat]")) press(b,key===b.dataset.seat);
    plate.hidden=key!=="panel";
    $("pitZoom").hidden=!sides.includes(key);
    $("pitHud").hidden=key!=="hud";
    $("pageStrip").hidden=!sides.includes(key);
    $("pitFind").hidden=key!=="panel";
    hint();
    if (state) render(state,cycle);
  }
  function hint() {
    $("pitHint").textContent=view==="panel" ? hints :
      view==="hud" ? "Static runway study · The HUD follows the selected readings." :
      names[pages[view]]+" · Choose a page above or press Escape to return.";
  }
  for (const b of all("[data-seat]")) b.onclick=()=>choose(b.dataset.seat);
  $("pitFind").onclick=()=>press($("pitFind"),plate.classList.toggle("show"));
  source.onchange=()=>render(state,cycle);
  $("pitZoom").onclick=()=>choose("panel");
  window.addEventListener("keydown",e=>{
    if (!$("cockpit").hidden && e.key==="Escape") choose("panel");
  });
  function pageLock(powered) {
    for (const b of all(".pageHot,[data-page],#routeStrip button")) b.disabled=!online || !powered;
  }
  for(const id of ["cold","start","shutdown"]) $(id).onclick=()=>tap(id);
  function sequenceLock() {
    const ready=state?.stage===2;
    if (power && !power.battery) {
      for (const id of ["cold","start","shutdown","hot-hudPower"]) $(id).disabled=true;
      for(const button of all('[data-lab="hudPower"],[data-lab="panelPower"],#hot-panelPower')) button.disabled=true;
      return;
    }
    $("cold").disabled=disabled || state?.stage===0;
    $("start").disabled=disabled || state?.stage===1;
    $("shutdown").disabled=disabled || !state?.panelPower || state?.stage===3;
    $("hot-hudPower").disabled=disabled || !ready;
    all('[data-lab="hudPower"]')[0].disabled=disabled || !ready;
  }
  function mode(lockedNow,playing,connected) {
    online=connected;
    pageLock(state?.panelPower && state?.stage===2);
    disabled=lockedNow;
    for (const item of all(".pitRack button, .pitRack input, .hot:not(.zoomHot,.pageHot)")) item.disabled=disabled;
    source.disabled=!online || playing;
    stick.inert=disabled;
    sequenceLock();
    enableLamps();
  }
  function release() {drag=pointer=undefined;}
  function reset(play) {
    signals.reset();
    source.value="manual";

    if (!play) {
      press($("pitFind"),false);
      plate.classList.remove("show");
      choose("panel");
    }
  }

  function render(snapshot,frame) {
    if (snapshot!==state) originalState=snapshot;
    state=power && !power.battery ? {...originalState,panelPower:0,hudPower:0,stage:0} : originalState;
    cycle=frame;
    const previous=pages[view];
    for (const side of sides) pages[side]=Object.keys(names)[state[side+"Page"]-1];
    point=state.point-1;
    if (previous!==pages[view]) hint();
    const d=sample(state,cycle,source.value);
    if (power && !cycle && source.value==="manual") {
      // Cold and start are a stationary display fixture. Do not imply
      // flight or derive airspeed from the engine illustration.
      if (power.ramp) d.iasKt=d.altFt=d.verticalSpeedFpm=0;
      d.rpmPct=power.rpmPct;
      d.fuelKg=Math.round(16.36*power.fuelPct);
    }
    const powered=Boolean(state.panelPower);
    const changing=state.stage===1 || state.stage===3;
    const progress=changing?state.stageTick/(state.stage===1?72:48):Number(powered);
    const status=["Cold","Starting",powered?"Ready":"Power off","Shutting down"][state.stage];
    if ($("stageLabel").textContent!==status) $("stageLabel").textContent=status;
    $("stageBar").value=progress;
    if (power && !power.battery) $("stageLabel").textContent="Battery off";
    $("stageBar").hidden=!changing;
    $("start").textContent=state.stage===2 && powered?"Restart":"Start";
    $("sequence").dataset.stage=state.stage;
    sequenceLock();
    showLamps(d);
    const level=powered?state.brightness:0;
    const mode=cycle?"Cycle "+cycle:source.selectedOptions[0].textContent;
    const ramp=power?.ramp && !cycle && source.value==="manual";
    $("pitMode").textContent=(ramp?"Simulated ramp · ":"Simulated · ")+mode;
    plate.querySelector("img").style.filter="brightness("+((state.night ? .15 : .53)+state.flood*(state.night ? .32 : .59))+")";
    for (const [key,b] of Object.entries(switches)) {
      const [,off,on]=toggles[key];
      const moving=key!=="light" && state[key+"Travel"]!==state[key];
      b.querySelector("output").textContent=moving?"→ "+(state[key]?on:off):state[key]?on:off;
      press(b,state[key]);
    }
    for (const b of all("[data-lab]")) press(b,state[b.dataset.lab]);
    for (const [key,id] of Object.entries(sliders)) {
      if (!$(id).matches(":active")) $(id).value=Math.round(state[key]*100);
      $(id+"Read").textContent=pct(state[key]);
      if (knobs[key]) {
        knobs[key].style.setProperty("--angle",(state[key]*260-130)+"deg");
        knobs[key].setAttribute("aria-valuenow",Math.round(state[key]*100));
      }
    }
    stick.firstChild.style.left=50+state.roll*40+"%";
    stick.firstChild.style.top=50+state.pitch*40+"%";
    for (const [key] of gauges) {
      const v=level && !changing?d[key]:null;
      const suffix=key.endsWith("Deg") && Number.isFinite(v)?"°":"";
      $("read-"+key).textContent=key==="headingDeg"?heading(v):digit(v)+suffix;
    }
    pageLock(powered && !changing);
    const routeShown=view==="panel"?Object.values(pages).includes("route"):pages[view]==="route";
    $("routeStrip").hidden=changing || !routeShown;
    const fix=level?(point+1)+" / "+points.length+" · "+points[point][0]:"—";
    if ($("routeFix").textContent!==fix) $("routeFix").textContent=fix;
    for (const side of sides) {
      $("hot-"+side).setAttribute("aria-label","Enlarge "+side+" · "+(level?names[pages[side]]:"Dark"));
    }
    for (const b of all("[data-page]")) press(b,pages[view]===b.dataset.page);
    const hudLevel=powered && state.hudPower ? state.hudLevel : 0;
    $("combiner").hidden=!hudLevel;
    if (view==="hud") {
      $("pitHud").querySelector("img").style.filter=state.night?"brightness(.32) saturate(.65)":"none";
      $("combiner").style.opacity=hudLevel;
      if (hudLevel) drawHud($("combiner"),d);
    }
    for (const [key,canvas] of Object.entries(canvases)) {
      canvas.hidden=!level;
      if (!level) continue;
      canvas.style.opacity=level;
      canvas.style.filter=state.night?"brightness(.72) saturate(.82)":"none";
      const original=originals[key];
      if (changing) transition(original,key,state.stage,progress);
      else if (key==="status" && power?.checkState===2 && !cycle && source.value==="manual") {
        const result=power.link===1?"LINKED":power.link===-1?"MISSING":power.link===-2?"TIMEOUT":"WAIT";
        list(original,"3D CHECK", [["LINK",result],["GRIPS",power.link===1?"6":"—"],
          ["FACES",power.link===1?"6":"—"],["LAMPS",power.link===1?"5":"—"]]);
      } else if (key==="status") {
        list(original,"DEMO  /  "+(cycle?"CYCLE":source.value==="manual"?"LUA":"CASE"),
          [...sides.map(s=>[s.toUpperCase(),names[pages[s]].toUpperCase()]),["LIGHT",state.light?"ON":"OFF"]]);
      } else if (pages[key]==="route") route(original,point);
      else face(original,pages[key]??key,d);
      const ctx=canvas.getContext("2d",{alpha:false});
      ctx.imageSmoothingQuality="high";
      ctx.drawImage(original,0,0,canvas.width,canvas.height);
    }
    // Studio needs the same sample even when the browser HUD is closed.
    changed?.({faces:originals,sample:d,level,hudLevel,night:state.night});
    if (sides.includes(view)) {
      $("activeScreen").textContent=view+" MFD";
      const zoom=$("pitDetail");
      zoom.style.opacity=level;
      zoom.style.filter=canvases[view].style.filter;
      zoom.setAttribute("aria-label",changing?status:level?view+" · "+names[pages[view]]:"Display dark");
      if (level) zoom.getContext("2d").drawImage(originals[view],0,0);
    }
  }
  hint();
  return {mode,release,reset,render,onPaint:fn=>{changed=fn;},power:data=>{
    const redraw=!power || power.battery!==data.battery || power.running!==data.running ||
      power.checkState!==data.checkState || power.link!==data.link || power.ramp!==data.ramp ||
      ["cautionLamp","starterLamp","runningLamp","fuelLamp"].some(key=>power[key]!==data[key]) ||
      Math.round(power.rpmPct)!==Math.round(data.rpmPct) ||
      Math.round(power.fuelPct*16.36)!==Math.round(data.fuelPct*16.36);
    power=data;
    if (redraw && originalState) render(originalState,cycle);
  }};
}
