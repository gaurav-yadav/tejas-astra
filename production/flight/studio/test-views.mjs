// Standalone Node interaction checks for the browser camera strip.
import assert from "node:assert/strict";
import {studio, views, c08Views, c09Views, c10Views, c12Views, c14Views, c17Views, c19Views, c21Views, c23Views, c25Views, c27Views, c29Views, c31Views, detailViews} from "../testbench/web/studio.mjs";

const expected = [
  "Pilot", "Panel", "Chase", "Port wing", "Starboard wing", "Exterior", "Trailing edges",
  "Tail", "Underside", "Nose wheels", "Main wheels", "Nose bay", "Canopy", "Canopy hinge", "Air brakes",
  "Port light", "Starboard light", "Fin lights", "Nose lights", "Rear rim", "Door edges", "HUD", "Upper panel"
];
assert.deepEqual(views,expected);

class Element {
  constructor(tag) {
    this.tag = tag;
    this.children = [];
    this.dataset = {};
    this.attributes = {};
  }
  append(...children) { this.children.push(...children); }
  setAttribute(key,value) { this.attributes[key] = value; }
  toggleAttribute(key,on) {
    if (on) this.attributes[key] = "";
    else delete this.attributes[key];
  }
  closest(selector) { return selector.split(", ").includes(this.tag) ? this : null; }
  find(id) { return this.id === id ? this : this.children.map(child=>child.find(id)).find(Boolean); }
}
const cockpit = new Element("section"), layout = new Element("div");
cockpit.id = "cockpit";
cockpit.append(layout);
cockpit.querySelector = selector => selector === ".pitLayout" ? layout : null;
layout.before = (...items) => cockpit.children.unshift(...items);
const byId = id => cockpit.find(id);
const listeners = {};
globalThis.document = {createElement:tag=>new Element(tag), getElementById:byId};
globalThis.window = {addEventListener(type,fn) {listeners[type] = fn;}};

const sent = [];
let accept, reject;
studio({sendView(name) {
  sent.push(name);
  return new Promise((resolve,fail)=>{accept=resolve; reject=fail;});
}});
const panel = byId("studioPanel"), select = byId("studioView"), status = byId("studioStatus");
const quick = byId("studioQuick").children;
assert.deepEqual(cockpit.children,[panel,byId("studioExtras"),layout]);
assert.equal(byId("studioExtras").children.length,0);
assert.deepEqual(select.children.map(item=>item.value),expected);
assert.deepEqual(quick.map(b=>b.dataset.studioView),expected.slice(0,5));
assert.ok(quick.every((b,i)=>b.attributes["aria-keyshortcuts"]==="Alt+"+(i+1)));
assert.equal(status.attributes.role,"status");
assert.equal(select.value,"Pilot");
assert.equal(quick[0].attributes["aria-pressed"],"true");
assert.equal(sent.length,0);

function key(n, options = {}) {
  let prevented = false;
  listeners.keydown({
    code:"Digit"+n, key:"¡", altKey:true, target:cockpit,
    preventDefault() { prevented=true; }, ...options
  });
  return prevented;
}
for (const options of [
  {altKey:false},{shiftKey:true},{ctrlKey:true},{metaKey:true},{isComposing:true},{defaultPrevented:true},
  {repeat:true},{code:"Numpad1"},{code:"Digit10"},{target:{isContentEditable:true}},
  ...["input","select","textarea","form"].map(tag=>({target:new Element(tag)}))
]) assert.equal(key(2,options),false);
for (const target of [document,cockpit]) {
  target.hidden = true;
  assert.equal(key(2),false);
  target.hidden = false;
}
assert.equal(key(6),false);
await quick[0].onclick();
assert.deepEqual(sent,[]);

const first = quick[2].onclick();
assert.equal(panel.dataset.phase,"pending");
assert.equal(byId("studioControls").attributes["aria-busy"],"true");
assert.match(status.textContent,/Selecting Chase/);
assert.ok(select.disabled && quick.every(b=>b.attributes["aria-disabled"] === "true"));
assert.equal(quick[0].attributes["aria-pressed"],"true");
assert.ok("data-pending" in quick[2].attributes);
await quick[3].onclick();
key(2);
assert.deepEqual(sent,["Chase"]);
accept();
await first;
assert.equal(panel.dataset.phase,"ready");
assert.equal(select.value,"Chase");
assert.equal(quick[2].attributes["aria-pressed"],"true");
assert.ok(!("data-pending" in quick[2].attributes));

select.value = "Nose bay";
const failed = select.onchange();
reject(new Error("Preview offline."));
await failed;
assert.equal(panel.dataset.phase,"error");
assert.equal(status.textContent,"Could not select Nose bay. Preview offline.");
assert.equal(select.value,"Chase");
assert.equal(select.disabled,false);
assert.equal(quick[2].attributes["aria-pressed"],"true");
select.value = "Nose bay";
const retry = select.onchange();
accept();
await retry;
assert.equal(panel.dataset.phase,"ready");
assert.equal(select.value,"Nose bay");
assert.ok(quick.every(b=>b.attributes["aria-pressed"]==="false"));
const count = sent.length;
select.value = c08Views[0];
await select.onchange();
assert.equal(sent.length,count);
assert.equal(select.value,"Nose bay");

for (let i=0;i<5;i++) {
  assert.ok(key(i+1));
  assert.equal(sent.at(-1),expected[i]);
  accept();
  await Promise.resolve();
  assert.equal(select.value,expected[i]);
  assert.equal(quick[i].attributes["aria-pressed"],"true");
}
for (const name of expected.slice(5)) {
  select.value = name;
  const change = select.onchange();
  assert.equal(sent.at(-1),name);
  accept();
  await change;
  assert.equal(status.textContent,name+" selected");
}

assert.ok(Object.isFrozen(c08Views));
assert.deepEqual(c08Views,["Look down","Throttle grip","Throttle slot","Footwells","Left console","Right console","Right rail"]);
cockpit.children = [layout];
studio({revision:"V81", sendView:async name=>sent.push(name)});
const extended = byId("studioView");
assert.deepEqual(extended.children.map(item=>item.value),[...expected,...c08Views]);
assert.deepEqual(byId("studioQuick").children.map(b=>b.dataset.studioView),expected.slice(0,5));
for (const name of c08Views) {
  extended.value = name;
  await extended.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
assert.ok(Object.isFrozen(c09Views));
assert.deepEqual(c09Views,["Centre grip","Stick travel","Lap straps","Vacant seat"]);
studio({revision:"V82",sendView:async name=>sent.push(name)});
const newer=byId("studioView");
assert.deepEqual(newer.children.map(item=>item.value),[...expected,...c08Views,...c09Views]);
for (const name of c09Views) {
  newer.value=name;
  await newer.onchange();
  assert.equal(sent.at(-1),name);
}
assert.deepEqual(c10Views,["Head pad","Shoulder web","Left ledge","Right ledge"]);
studio({revision:"V83",sendView:async name=>sent.push(name)});
const cabin=byId("studioView");
assert.deepEqual(cabin.children.map(item=>item.value),[...expected,...c08Views,...c09Views,...c10Views]);
for (const name of c10Views) {
  cabin.value=name;
  await cabin.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
assert.deepEqual(c12Views,["Pedal face","Left keys","Right lenses","Grip back"]);
assert.deepEqual(c14Views,["Throttle shell","Right dials","Right pedal","Boot folds"]);
const through84=[...c08Views,...c09Views,...c10Views,...c12Views];
assert.deepEqual(c17Views,["Tray edge","Left shelf","Left bolster","Right bolster"]);
const through85=[...through84,...c14Views];
const through86=[...through85,...c17Views];
assert.deepEqual(c19Views,["Left liner","Right liner","Left corner","Right corner"]);
const through87=[...through86,...c19Views];
assert.deepEqual(c21Views,["Low strap","Over keeper","Pan cover","Heel plates"]);
const through88=[...through87,...c21Views];
assert.deepEqual(c23Views,["Tray return","Right plates","Left joint","Right joint"]);
const through89=[...through88,...c23Views];
assert.deepEqual(c25Views,["Right fitting","Upper return","Below mirror","Across frame"]);
const through90=[...through89,...c25Views];
assert.deepEqual(c27Views,["Dial clearance","Crown seam","Left pedal fold","Right pedal fold"]);
const through91=[...through90,...c27Views];
assert.deepEqual(c29Views,["Key clearance","Left end","Front inserts","Rear inserts"]);
const through92=[...through91,...c29Views];
assert.deepEqual(c31Views,["Left sill end","Right sill end"]);
assert.deepEqual(detailViews,[...through92,...c31Views]);
assert.equal(new Set(detailViews).size,detailViews.length);
studio({revision:"V84",sendView:async name=>sent.push(name)});
const station=byId("studioView");
assert.deepEqual(station.children.map(item=>item.value),[...expected,...through84]);
for (const name of c12Views) {
  station.value=name;
  await station.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V85",sendView:async name=>sent.push(name)});
const detailed=byId("studioView");
assert.deepEqual(detailed.children.map(item=>item.value),[...expected,...through85]);
for (const name of c14Views) {
  detailed.value=name;
  await detailed.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V86",sendView:async name=>sent.push(name)});
const edges=byId("studioView");
assert.deepEqual(edges.children.map(item=>item.value),[...expected,...through86]);
for (const name of c17Views) {
  edges.value=name;
  await edges.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V87",sendView:async name=>sent.push(name)});
const menu87=byId("studioView");
assert.deepEqual(menu87.children.map(item=>item.value),[...expected,...through87]);
for (const name of c19Views) {
  menu87.value=name;
  await menu87.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V88",sendView:async name=>sent.push(name)});
const menu88=byId("studioView");
assert.deepEqual(menu88.children.map(item=>item.value),[...expected,...through88]);
for (const name of c21Views) {
  menu88.value=name;
  await menu88.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V89",sendView:async name=>sent.push(name)});
const menu89=byId("studioView");
assert.deepEqual(menu89.children.map(item=>item.value),[...expected,...through89]);
for (const name of c23Views) {
  menu89.value=name;
  await menu89.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V90",sendView:async name=>sent.push(name)});
const menu90=byId("studioView");
assert.deepEqual(menu90.children.map(item=>item.value),[...expected,...through90]);
for (const name of c25Views) {
  menu90.value=name;
  await menu90.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V91",sendView:async name=>sent.push(name)});
const menu91=byId("studioView");
assert.deepEqual(menu91.children.map(item=>item.value),[...expected,...through91]);
for (const name of c27Views) {
  menu91.value=name;
  await menu91.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V92",sendView:async name=>sent.push(name)});
const menu92=byId("studioView");
assert.deepEqual(menu92.children.map(x=>x.label),["Pilot and displays","Throttle and left console","Centre stick and pedals","Right console","Seat and harness","Sills and canopy","Airframe","Landing gear","Exterior lights"]);
assert.ok(menu92.children.every(group=>group.tag==="optgroup" && group.children.length));
const choices = menu92.children.flatMap(group=>group.children.map(item=>item.value));
assert.equal(choices[0],"Pilot");
assert.deepEqual([...choices].sort(),[...expected,...through92].sort());
assert.equal(new Set(choices).size,74);
assert.ok(["Key clearance","Left end"].every(name=>menu92.children[1].children.some(x=>x.value===name)));
assert.ok(menu92.children[2].children.some(x=>x.value==="Right pedal fold"));
assert.ok(["Front inserts","Rear inserts"].every(name=>menu92.children[3].children.some(x=>x.value===name)));
for (const name of choices.slice(1)) {
  menu92.value=name;
  await menu92.onchange();
  assert.equal(sent.at(-1),name);
}
cockpit.children = [layout];
studio({revision:"V93",sendView:async name=>sent.push(name)});
const menu93=byId("studioView");
const current = menu93.children.flatMap(group=>group.children.map(item=>item.value));
assert.deepEqual([...current].sort(),[...expected,...detailViews].sort());
assert.equal(new Set(current).size,76);
const canopy=menu93.children.find(group=>group.label==="Sills and canopy");
for (const name of c31Views) {
  assert.ok(canopy.children.some(x=>x.value===name));
  menu93.value=name;
  await menu93.onchange();
  assert.equal(sent.at(-1),name);
}
console.log("PASS studio · 23 V80, 30 V81, 34 V82, 38 V83, 42 V84, 46 V85, 50 V86, 54 V87, 58 V88, 62 V89, 66 V90, 70 V91, 74 V92 and 76 V93 views, 5 shortcuts, focus guards, pending, failure and retry");
