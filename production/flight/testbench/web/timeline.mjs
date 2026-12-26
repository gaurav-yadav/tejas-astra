// Clock for the 673-frame art exercise. Frame 1 is the reset pose.
// Travel begins after the held endpoint. The lamp changes at the r14 on/off keys.
export const cues = new Map([
  [26, "canopy"], [98, "canopy"], [115, "light"], [169, "light"],
  [242, "gear"], [470, "gear"], [564, "light"], [578, "airbrake"],
  [626, "airbrake"], [653, "light"]
]);

export function batch(frame, steps, byName) {
  if (!Number.isInteger(frame) || frame < 1 || frame >= 673 || !Number.isInteger(steps) || steps < 1)
    throw new RangeError("Invalid playback interval");
  const name = cues.get(frame + 1);
  const events = name ? [[byName[name].id, 1], [byName[name].id, 0]] : [];
  let target = Math.min(673, frame + steps, frame + 192);
  for (const at of cues.keys()) if (at > frame + 1 && at <= target) target = at - 1;
  return { op: "step", events, ticks: target - frame };
}

export function archiveFrame(view, state) {
  // Use one fixed camera segment per control for reversible inspection.
  switch (view) {
    case "gear": return 241 + Math.round(state.gearTravel * 96);
    case "canopy": return 25 + Math.round(state.canopyTravel * 48);
    case "airbrake": return 577 + Math.round(state.airbrakeTravel * 24);
    default: throw new RangeError("Unknown study view");
  }
}

export function displaySample(sample, state) {
  // In manual mode gear comes from Lua. A missing preset leg must remain missing.
  const gear = {};
  for (const leg of ["nose", "left", "right"])
    gear[leg] = sample.gear[leg] === null ? null : state[leg];
  return { ...sample, gear };
}

// Artist's angle keys and tangents from visual/r12/pass_art.py and visual/r11/pass_art.py.
// The recorded curves use Bézier handles spaced at thirds of each time interval.
const canopyKeys = [[25,0,0], [35,8,1.2], [48,29,2.1], [62,62,2.15], [73,79,0],
  [97,79,0], [103,63,-3.25], [109,44,-3], [115,29,-2.05], [121,19,-1.45],
  [129,9.6,-1.03], [137,3,-.7], [145,0,0]];
const brakeKeys = [[577,0,0], [589,24,3], [601,50,0], [625,50,0], [641,24,-2.25], [657,0,0]];

function curve(keys, frame) {
  if (frame <= keys[0][0] || frame >= keys.at(-1)[0]) return 0;
  const i = keys.findIndex(([x]) => x > frame);
  const [a, y, m] = keys[i-1], [b, z, n] = keys[i];
  const dt = b - a, t = (frame - a) / dt, u = 1 - t;
  return y*u*u*(1+2*t) + z*t*t*(1+2*u) + dt*t*u*(m*u - n*t);
}

export function angleFraction(name, frame) {
  if (name === "canopy") return curve(canopyKeys, frame) / 79;
  if (name === "airbrake") return curve(brakeKeys, frame) / 50;
  throw new RangeError("No angle curve for " + name);
}

// Independent expected states for the complete review cycle. Never infer leg lock.
export function difference(f, actual, expectedGear) {
  const expected = {
    ...expectedGear,
    canopy: Number(f > 25 && f <= 97),
    gear: Number(f > 241 && f <= 469),
    airbrake: Number(f > 577 && f <= 625),
    light: Number((f >= 115 && f < 169) || (f >= 564 && f < 653))
  };
  if (f <= 25 || f >= 145) expected.canopyTravel = 0;
  if (f >= 73 && f <= 97) expected.canopyTravel = 1;
  if (f <= 577 || f >= 657) expected.airbrakeTravel = 0;
  if (f >= 601 && f <= 625) expected.airbrakeTravel = 1;
  if (f <= 241 || f >= 565) expected.gearTravel = 0;
  if (f >= 337 && f <= 469) expected.gearTravel = 1;
  for (const [key, value] of Object.entries(expected)) {
    if (actual[key] !== value) return "Frame " + f + " · " + key + " expected " + value + ", got " + actual[key];
  }
  return "";
}
