// Controller math and portable assignments. No DOM, storage or device access.
const format = "tejas-bench-bindings/1";
const limits = ["min","centre","max","deadzone","flip"];
const fraction = x => Number.isFinite(x) && x >= -1 && x <= 1;
const cap = x => Math.max(-1,Math.min(x,1));
export const singleEnded = row => ["throttle","wheelBrake"].includes(row.name);
export const defaults = () => ({min:-1,centre:0,max:1,deadzone:0,flip:false});

function requireKeys(item, keys) {
  if (!item || typeof item !== "object" || Array.isArray(item) ||
      Object.keys(item).length !== keys.length || !keys.every(key => Object.hasOwn(item,key)))
    throw Error("Unexpected profile fields.");
}

export function validateTune(tune, single) {
  requireKeys(tune,limits);
  const {min,centre,max,deadzone,flip} = tune;
  if (![min,centre,max].every(fraction) || min >= max)
    throw Error("Set distinct low and high limits between −1 and +1.");
  if (single ? centre !== 0 : centre <= min || centre >= max)
    throw Error(single ? "This axis uses only low and high limits." : "Place the centre strictly between the limits.");
  if (!(Number.isFinite(deadzone) && deadzone >= 0 && deadzone <= 0.5))
    throw Error("Dead zone must be between 0 and 50%.");
  if (typeof flip !== "boolean") throw Error("Invalid direction.");
}

// Signed inputs have independent spans on each side of the centre. Throttle
// and brakes instead suppress movement near the output's idle end, even flipped.
export function calibrated(raw,tune,single) {
  if (!Number.isFinite(raw)) throw Error("Controller layout changed.");
  const {min,centre,max,deadzone,flip} = tune;
  const x = Math.max(min,Math.min(max,raw));
  const expand = distance => Math.max(0,(distance-deadzone)/(1-deadzone));
  let value;
  if (single) {
    const travel = (x-min)/(max-min);
    value = 2*expand(flip ? 1-travel : travel)-1;
  } else {
    const delta = x-centre;
    const span = delta >= 0 ? max-centre : centre-min;
    value = (flip ? -1 : 1)*Math.sign(delta)*expand(Math.abs(delta)/span);
  }
  return Math.round(cap(value)*1000)/1000 || 0;
}

export function assignments(entries, rows, pad) {
  if (!Array.isArray(entries) || !entries.length || entries.length > rows.length)
    throw Error("Choose at least one button or axis, up to one per command.");
  const commands = new Set(), inputs = new Map();
  return entries.map(entry => {
    const row = rows.find(r => r.id === entry?.id);
    if (!row || commands.has(row.id)) throw Error("Unknown or duplicate command.");
    commands.add(row.id);
    const axis = row.mode === "axis";
    requireKeys(entry, axis ? ["id","index","tune"] : ["id","index"]);
    const {id,index} = entry;
    const kind = axis ? "Axis" : "Button";
    const key = kind+" "+index;
    if (!Number.isInteger(index) || index < 0 || index >= (axis ? pad.axes.length : pad.buttons.length))
      throw Error(row.label+" needs a valid "+kind.toLowerCase()+" on this device.");
    if (inputs.has(key))
      throw Error(key+" has two assignments. Choose a different input for "+row.label+" or "+inputs.get(key)+".");
    inputs.set(key,row.label);
    if (!axis) return {id,index,axis};
    const single = singleEnded(row);
    try { validateTune(entry.tune,single); }
    catch (error) { throw Error(row.label+" · "+error.message); }
    return {id,index,axis,single,tune:{...entry.tune}};
  });
}

export function encodeProfile(entries,rows,pad) {
  assignments(entries,rows,pad);
  return JSON.stringify({format,axes:pad.axes.length,buttons:pad.buttons.length,entries});
}

export function decodeProfile(text,rows,pad) {
  if (typeof text !== "string" || text.length > 16384) throw Error("Profile is too large.");
  let profile;
  try { profile = JSON.parse(text); }
  catch { throw Error("Paste a complete JSON profile."); }
  requireKeys(profile,["format","axes","buttons","entries"]);
  if (profile.format !== format) throw Error("Unsupported profile version.");
  if (profile.axes !== pad.axes.length || profile.buttons !== pad.buttons.length)
    throw Error("Profile axis or button count differs from this controller.");
  return assignments(profile.entries,rows,pad);
}

export function changes(mapping,pad,previous) {
  const next = new Map(), events = [];
  for (const {id,index,axis,tune,single,invert} of mapping) {
    const raw = axis ? pad.axes[index] : pad.buttons[index]?.pressed;
    if (!axis && typeof raw !== "boolean") throw Error("Controller layout changed.");
    const value = axis ? calibrated(raw,tune ?? {...defaults(),flip:invert},single) : Number(raw);
    next.set(id,value);
    // Never send a press for a button already held while input was enabled.
    if (previous.has(id) ? previous.get(id) !== value : axis) events.push([id,value]);
  }
  return {next,events};
}
