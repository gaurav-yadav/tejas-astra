import { annunciator } from "./lamps.mjs";
import { drawHud } from "./hud.mjs";
import {points,advance,route,plates, project, sides, names, sample, face, digit, heading, pct, list} from "./instruments.mjs";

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

export function cockpit({tap,locked,send,centre}) {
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
  function dial(key,title,x,y) {
    const b=hot(key,title+" · Drag up or down, or scroll",x,y,63,61);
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
  dial("brightness","Display brightness",214,673);
  dial("flood","Panel light",285,673);
  dial("hudLevel","HUD brightness",192,731);
  hot("hudPower","Toggle HUD",730,491,33,34,()=>tap("hudPower"));
  hot("hud","Show the head-up display",586,0,380,156,()=>choose("hud")).classList.add("zoomHot");
  hot("panelPower","Toggle display power",1277,679,63,52,()=>tap("panelPower"));
  hot("night","Toggle night lighting",1205,679,63,52,()=>tap("night"));
  for (const [key,x,y,w,h] of [["left",324,410,235,220],["centre",660,585,231,183],["right",994,410,233,220]]) {
    hot(key,"Enlarge "+key+" display",x,y,w,h,()=>choose(key)).classList.add("zoomHot");
  }
  function select(side,page) {
    if (!online || !state.panelPower) return;
    pages[side]=page;
    hint();
    render(state,cycle);
  }
  const bezel={left:[351,389,428,466,505],centre:[689,732,776,819,863],right:[1046,1084,1123,1162,1200]};
  Object.entries(names).forEach(([page,title],index)=>{
    const b=document.createElement("button");
    b.textContent=title;
    b.dataset.page=page;
    b.onclick=()=>select(view,page);
    $("pageButtons").append(b);
    for (const side of sides) {
      const x=bezel[side][index];
      hot(side+"-"+page,side+" display · "+title,x-18,side==="centre"?540:361,36,38,
        ()=>select(side,page)).classList.add("pageHot");
    }
  });
  function changePoint(index) {
    if (!online || !state.panelPower) return;
    if (view==="panel" && !Object.values(pages).includes("route")) pages.centre="route";
    point=index;
    render(state,cycle);
  }
  function stepPoint(direction) {changePoint(advance(point,direction));}
  $("routePrev").onclick=()=>stepPoint(-1);
  $("routeNext").onclick=()=>stepPoint(1);
  for (const [index,[name]] of points.entries()) {
    const x=[615,655,695][index%3]+(index>2?2:0);
    const y=index>2?309:270;
    hot("point-"+(index+1),"Test point "+(index+1)+" · "+name,x-18,y-18,36,36,
      ()=>changePoint(index)).classList.add("pageHot");
  }
  hot("wp","Select centre Route page",675,212,39,37,()=>select("centre","route")).classList.add("pageHot");
  for (const [key,step,x] of [["prev",-1,624],["next",1,700]]) {
    hot(key,(step<0?"Previous":"Next")+" test point",x-17,432,34,36,
      ()=>stepPoint(step)).classList.add("pageHot");
  }
  const ackHot=hot("ack","Acknowledge signal loss",1192,237,45,48,acknowledge);
  const testHot=hot("lampTest","Hold for lamp test",630,488,39,38);
  testHot.dataset.hold="lampTest";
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
      lamp.dataset.tone=led[index].dataset.tone=color;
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
  function mode(lockedNow,playing,connected) {
    online=connected;
    pageLock(state?.panelPower);
    disabled=lockedNow;
    for (const item of all(".pitRack button, .pitRack input, .hot:not(.zoomHot,.pageHot)")) item.disabled=disabled;
    source.disabled=!online || playing;
    stick.inert=disabled;
    enableLamps();
  }
  function release() {drag=pointer=undefined;}
  function reset(play) {
    signals.reset();
    source.value="manual";
    if (!play) {Object.assign(pages,defaults);point=0;}
    if (!play) {
      press($("pitFind"),false);
      plate.classList.remove("show");
      choose("panel");
    }
  }

  function render(snapshot,frame) {
    state=snapshot;
    cycle=frame;
    const d=sample(state,cycle,source.value);
    const powered=Boolean(state.panelPower);
    showLamps(d);
    const level=powered?state.brightness:0;
    const mode=cycle?"Cycle "+cycle:source.selectedOptions[0].textContent;
    $("pitMode").textContent="Simulated · "+mode;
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
      const v=level?d[key]:null;
      const suffix=key.endsWith("Deg") && Number.isFinite(v)?"°":"";
      $("read-"+key).textContent=key==="headingDeg"?heading(v):digit(v)+suffix;
    }
    pageLock(powered);
    const routeShown=view==="panel"?Object.values(pages).includes("route"):pages[view]==="route";
    $("routeStrip").hidden=!routeShown;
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
      if (key==="status") {
        list(original,"DEMO  /  "+(cycle?"CYCLE":source.value==="manual"?"LUA":"CASE"),
          [...sides.map(s=>[s.toUpperCase(),names[pages[s]].toUpperCase()]),["LIGHT",state.light?"ON":"OFF"]]);
      } else if (pages[key]==="route") route(original,point);
      else face(original,pages[key]??key,d);
      const ctx=canvas.getContext("2d",{alpha:false});
      ctx.imageSmoothingQuality="high";
      ctx.drawImage(original,0,0,canvas.width,canvas.height);
    }
    if (sides.includes(view)) {
      $("activeScreen").textContent=view+" MFD";
      const zoom=$("pitDetail");
      zoom.style.opacity=level;
      zoom.style.filter=canvases[view].style.filter;
      zoom.setAttribute("aria-label",level?view+" · "+names[pages[view]]:"Display dark");
      if (level) zoom.getContext("2d").drawImage(originals[view],0,0);
    }
  }
  hint();
  return {mode,release,reset,render};
}
