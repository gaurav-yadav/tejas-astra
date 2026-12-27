// Device packets only. No transport, timers, UI state or persistent storage.
export const limits = Object.freeze({
  durationMs:600000, packets:20000, bytes:8*1024*1024, events:96, ticks:192, selections:32
});
const version = "tejas-bench-tape/1";
const modes = new Set(["axis","press","hold","toggle","select"]);
const gear = new Set(["up","down","transit"]);
const encoder = new TextEncoder();
const bytes = text=>encoder.encode(text).byteLength;
const integer = (x,min,max)=>Number.isSafeInteger(x) && x>=min && x<=max;
function check(condition,reason) {
  if (!condition) throw new Error(reason);
}
function exact(obj,keys) {
  return obj && typeof obj==="object" && !Array.isArray(obj) &&
    Object.keys(obj).length===keys.length && keys.every(key=>Object.hasOwn(obj,key));
}
function sameList(a,b) {
  return Array.isArray(a) && a.length===b.length && b.every((v,i)=>a[i]===v);
}
function equal(a,b) {
  return a===b || (Number.isFinite(a) && Number.isFinite(b) &&
    Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(a),Math.abs(b)));
}
// JSON.parse silently keeps the last of duplicate keys. Count the separators
// outside strings against the exact validated object shapes to reject duplicates.
function propertyCount(text) {
  let total=0, quoted=false;
  for (let i=0;i<text.length;i++) {
    const c=text[i];
    if (quoted && c==="\\") i++;
    else if (c==='"') quoted=!quoted;
    else if (!quoted && c===":") total++;
  }
  return total;
}

export function createTape(catalog,initial) {
  check(Array.isArray(catalog) && catalog.length,"Missing command catalog");
  const byId=new Map();
  const commands=catalog.map(({id,mode,name})=>{
    check(Number.isSafeInteger(id) && id>0 && !byId.has(id) && modes.has(mode),"Invalid local command catalog");
    check(name===undefined || typeof name==="string","Invalid local command name");
    byId.set(id,mode);
    return [id,mode,name??""];
  }).sort((a,b)=>a[0]-b[0]);
  const fields=Object.keys(initial).sort();
  check(fields.length && exact(initial,fields),"Missing reset snapshot");
  const reset=fields.map(k=>initial[k]);
  check(reset.every(v=>Number.isFinite(v) || gear.has(v)),"Invalid reset values");
  const prefix=JSON.stringify({version,commands,fields,reset,frames:[]}).slice(0,-2);
  const baseBytes=bytes(prefix)+2;

  function checkValues(values,where) {
    check(Array.isArray(values) && values.length===fields.length,where+" output count changed");
    for (let j=0;j<fields.length;j++) {
      const ok=typeof reset[j]==="number" ? Number.isFinite(values[j]) : gear.has(values[j]);
      check(ok,where+" invalid output for "+fields[j]);
    }
    return values;
  }
  function pack(state,where) {
    check(exact(state,fields),where+" output fields changed");
    return checkValues(fields.map(k=>state[k]),where);
  }
  function compare(expected,actual,where) {
    for (let j=0;j<fields.length;j++) {
      if (!equal(expected[j],actual[j]))
        throw Error(where+" · "+fields[j]+" expected "+expected[j]+", got "+actual[j]);
    }
    return true;
  }
  function packet(src,where) {
    if (src?.op==="release" && exact(src,["op"])) return Object.freeze({op:"release"});
    if (src?.op==="select" && exact(src,["op","ids"])) {
      check(Array.isArray(src.ids) && integer(src.ids.length,1,limits.selections),where+" invalid selection count");
      const ids=Array.from(src.ids,id=>{
        check(byId.get(id)==="select",where+" invalid selection");
        return id;
      });
      return Object.freeze({op:"select",ids:Object.freeze(ids)});
    }
    check(src?.op==="step" && exact(src,["op","ticks","events"]),where+" invalid packet");
    check(integer(src.ticks,1,limits.ticks),where+" invalid ticks");
    check(Array.isArray(src.events) && src.events.length<=limits.events,where+" invalid event count");
    const events=Array.from(src.events,pair=>{
      check(Array.isArray(pair) && pair.length===2,where+" invalid event");
      const [id,value]=pair;
      check(byId.has(id),where+" unknown command");
      check(byId.get(id)==="axis" ? Number.isFinite(value) && Math.abs(value)<=1 : value===0 || value===1,
        where+" invalid command value");
      return Object.freeze([id,value]);
    });
    return Object.freeze({op:"step",ticks:src.ticks,events:Object.freeze(events)});
  }

  function record() {
    const frames=[];
    let last=0, size=baseBytes;
    return Object.freeze({
      get count() {return frames.length;},
      get durationMs() {return Math.round(last);},
      get bytes() {return size;},
      add(ms,src,result) {
        check(frames.length<limits.packets,"Tape packet limit reached");
        check(Number.isFinite(ms) && ms>=last && ms<=limits.durationMs,"Invalid or expired recording time");
        const where="Frame "+(frames.length+1);
        const encoded=JSON.stringify({at:Math.round(ms),packet:packet(src,where),values:pack(result,where)});
        const newSize=size+bytes(encoded)+(frames.length?1:0);
        check(newSize<=limits.bytes,"Tape size limit reached");
        frames.push(encoded);
        size=newSize;
        last=ms;
        return frames.length;
      },
      json() {
        check(frames.length,"No device packets recorded");
        return prefix+frames.join(",")+"]}";
      }
    });
  }

  function parse(text) {
    check(typeof text==="string" && text.length<=limits.bytes && bytes(text)<=limits.bytes,"Invalid tape size");
    let doc;
    try { doc=JSON.parse(text); } catch { throw Error("Invalid tape JSON"); }
    check(exact(doc,["version","commands","fields","reset","frames"]) && doc.version===version,
      "Invalid tape format or version");
    check(sameList(doc.fields,fields),"Tape output fields changed");
    check(Array.isArray(doc.commands) && doc.commands.length===commands.length &&
      commands.every((row,i)=>sameList(doc.commands[i],row)),"Tape command catalog changed");
    compare(reset,checkValues(doc.reset,"Reset"),"Reset");
    check(Array.isArray(doc.frames) && integer(doc.frames.length,1,limits.packets),"Invalid tape packet count");
    let last=0, expectedProperties=5;
    const frames=doc.frames.map((row,i)=>{
      const where="Frame "+(i+1);
      check(exact(row,["at","packet","values"]) && integer(row.at,last,limits.durationMs),
        where+" invalid timestamp or fields");
      const clean=packet(row.packet,where);
      expectedProperties+=3+Object.keys(clean).length;
      last=row.at;
      return Object.freeze({at:last,packet:clean,values:Object.freeze(checkValues(row.values,where))});
    });
    check(propertyCount(text)===expectedProperties,"Duplicate tape property");
    return Object.freeze({durationMs:last,frames:Object.freeze(frames)});
  }

  function verifyReset(actual) {
    return compare(reset,pack(actual,"Reset"),"Reset");
  }
  function verify(frame,actual) {
    const where="At "+frame.at+" ms";
    return compare(checkValues(frame.values,where),pack(actual,where),where);
  }
  return Object.freeze({record,parse,verifyReset,verify});
}
