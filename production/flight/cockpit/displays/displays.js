"use strict";

// The only reading fixtures. Null explicitly means that a reading is invalid.
const presets = Object.freeze({
  level:    Object.freeze({ label: "Level",    iasKt: 245, verticalSpeedFpm: 0 }),
  climb:    Object.freeze({ label: "Climb",    iasKt: 286, verticalSpeedFpm: 1500 }),
  descent:  Object.freeze({ label: "Descent",  iasKt: 312, verticalSpeedFpm: -1000 }),
  zero:     Object.freeze({ label: "Zero",     iasKt: 0,   verticalSpeedFpm: 0 }),
  lost:     Object.freeze({ label: "Lost",     iasKt: null, verticalSpeedFpm: null }),
  restored: Object.freeze({ label: "Restored", iasKt: 268, verticalSpeedFpm: 500 })
});

const presetIds = Object.keys(presets);
const faces = Object.freeze({
  left: document.getElementById("left-face"),
  right: document.getElementById("right-face"),
  centre: document.getElementById("centre-face")
});
const contexts = Object.fromEntries(Object.entries(faces).map(([side, canvas]) => [
  side, canvas.getContext("2d", { alpha: false })
]));
const presetGroup = document.getElementById("presets");
const pageCaption = document.getElementById("page-caption");
const brightnessInput = document.getElementById("brightness");
const brightnessValue = document.getElementById("brightness-value");
const dimButton = document.getElementById("dim");
const brightenButton = document.getElementById("brighten");
const status = document.getElementById("status");

// All drawing coordinates are in this square, scaled to the actual canvas.
const size = 768;
const background = [9, 19, 16];
const palette = {
  ivory: [241, 248, 232],
  mint: [163, 241, 183],
  muted: [155, 189, 168],
  line: [66, 105, 83],
  scale: [105, 166, 132],
  amber: [255, 208, 145]
};
let selectedId = "level";
let page = "instruments";
let brightness = Number(brightnessInput.value);

function colour(name) {
  const channels = palette[name].map((channel, index) =>
    Math.round(background[index] + (channel - background[index]) * brightness / 100)
  );
  return `rgb(${channels.join(",")})`;
}

function label(ctx, value, x, y, fontSize, tone = "ivory", align = "center", weight = 700) {
  ctx.font = `${weight} ${fontSize}px Arial, Helvetica, sans-serif`;
  ctx.textBaseline = "alphabetic";
  ctx.textAlign = align;
  ctx.fillStyle = colour(tone);
  ctx.fillText(value, x, y);
}

function line(ctx, x1, y1, x2, y2, tone, width) {
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.strokeStyle = colour(tone);
  ctx.lineWidth = width;
  ctx.lineCap = "butt";
  ctx.stroke();
}

function beginFace(side, title) {
  const ctx = contexts[side];
  const scale = faces[side].width / size;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.fillStyle = `rgb(${background.join(",")})`;
  ctx.fillRect(0, 0, size, size);
  label(ctx, "TEST DATA", size / 2, 76, 66, "ivory");
  line(ctx, 34, 104, size - 34, 104, "line", 3);
  label(ctx, title, size / 2, 166, 62, "mint");
  return ctx;
}

function unavailable(ctx, reason, detail) {
  // Use the same complete opaque repaint on loss and on every page switch.
  ctx.strokeStyle = colour("amber");
  ctx.lineWidth = 7;
  ctx.strokeRect(36, 264, 696, 250);
  label(ctx, reason, size / 2, 361, 82, "amber");
  label(ctx, "UNAVAILABLE", size / 2, 453, 86, "amber");
  label(ctx, detail, size / 2, 641, 54, "muted");
}

function signed(value) {
  if (value > 0) return "+" + value;
  if (value < 0) return "−" + Math.abs(value);
  return String(value);
}

function drawAirspeed(preset) {
  const ctx = beginFace("left", "INDICATED AIRSPEED");
  if (page !== "instruments") {
    unavailable(ctx, "PAGE", "NOT PROVIDED");
    faces.left.setAttribute("aria-label", "Test data. Indicated airspeed page unavailable.");
    return;
  }
  if (preset.iasKt === null) {
    unavailable(ctx, "DATA LOST", "IAS · KT");
    faces.left.setAttribute("aria-label", "Test data. Indicated airspeed unavailable.");
    return;
  }

  label(ctx, String(preset.iasKt), size / 2, 482, 324, "ivory");
  label(ctx, "KT", size / 2, 584, 92, "mint");
  line(ctx, 34, 647, size - 34, 647, "line", 3);
  label(ctx, selectedId === "restored" ? "RESTORED" : "VALID", size / 2, 717, 50, "mint");
  faces.left.setAttribute("aria-label", `Test data. Indicated airspeed ${preset.iasKt} KT. ${preset.label}.`);
}

function drawNeedle(ctx, value) {
  // A symmetric, purely graphic sweep, with zero horizontal.
  const centreX = 173;
  const centreY = 384;
  const radius = 292;
  const limit = 2000;
  const halfSweep = 39 * Math.PI / 180;
  const angle = reading => -reading / limit * halfSweep;
  const point = (theta, distance) => [
    centreX + Math.cos(theta) * distance,
    centreY + Math.sin(theta) * distance
  ];

  ctx.beginPath();
  ctx.arc(centreX, centreY, radius, -halfSweep, halfSweep);
  ctx.strokeStyle = colour("scale");
  ctx.lineWidth = 6;
  ctx.stroke();

  for (let reading = -limit; reading <= limit; reading += 500) {
    const theta = angle(reading);
    const major = reading % 1000 === 0;
    const [outerX, outerY] = point(theta, radius);
    const [innerX, innerY] = point(theta, radius - (major ? 29 : 15));
    line(ctx, innerX, innerY, outerX, outerY, major ? "mint" : "muted", major ? 8 : 5);
    if (major) {
      label(ctx, signed(reading), outerX + 24, outerY + 20, 56, "mint", "left");
    }
  }

  ctx.save();
  ctx.translate(centreX, centreY);
  ctx.rotate(angle(value));
  ctx.beginPath();
  ctx.moveTo(-29, -9);
  ctx.lineTo(radius - 61, -9);
  ctx.lineTo(radius - 61, -17);
  ctx.lineTo(radius - 29, 0);
  ctx.lineTo(radius - 61, 17);
  ctx.lineTo(radius - 61, 9);
  ctx.lineTo(-29, 9);
  ctx.closePath();
  ctx.fillStyle = colour("ivory");
  ctx.fill();
  ctx.restore();

  ctx.beginPath();
  ctx.arc(centreX, centreY, 18, 0, Math.PI * 2);
  ctx.fillStyle = colour("ivory");
  ctx.fill();
  ctx.beginPath();
  ctx.arc(centreX, centreY, 8, 0, Math.PI * 2);
  ctx.fillStyle = `rgb(${background.join(",")})`;
  ctx.fill();
}

function drawVerticalSpeed(preset) {
  const ctx = beginFace("right", "VERTICAL SPEED");
  if (page !== "instruments") {
    unavailable(ctx, "PAGE", "NOT PROVIDED");
    faces.right.setAttribute("aria-label", "Test data. Vertical speed page unavailable.");
    return;
  }
  if (preset.verticalSpeedFpm === null) {
    unavailable(ctx, "DATA LOST", "FT/MIN");
    faces.right.setAttribute("aria-label", "Test data. Vertical speed unavailable.");
    return;
  }

  drawNeedle(ctx, preset.verticalSpeedFpm);
  line(ctx, 34, 594, size - 34, 594, "line", 3);

  const reading = signed(preset.verticalSpeedFpm);
  // Centre the number and units as one group, keeping the unit letter size fixed.
  ctx.font = "700 118px Arial, Helvetica, sans-serif";
  const numberWidth = ctx.measureText(reading).width;
  ctx.font = "700 62px Arial, Helvetica, sans-serif";
  const unitsWidth = ctx.measureText("FT/MIN").width;
  const start = (size - numberWidth - 24 - unitsWidth) / 2;
  label(ctx, reading, start, 687, 118, "ivory", "left");
  label(ctx, "FT/MIN", start + numberWidth + 24, 687, 62, "mint", "left");
  label(ctx, selectedId === "restored" ? "RESTORED" : "VALID", size / 2, 742, 50, "mint");
  faces.right.setAttribute("aria-label", `Test data. Vertical speed ${reading} FT/MIN. ${preset.label}.`);
}

function drawCentre() {
  const ctx = beginFace("centre", "CENTRE DISPLAY");
  unavailable(ctx, "PAGE", "NOT ASSIGNED");
  faces.centre.setAttribute("aria-label", "Test data. Centre display unavailable.");
}

function render() {
  const preset = presets[selectedId];
  drawAirspeed(preset);
  drawVerticalSpeed(preset);
  drawCentre();

  for (const button of presetGroup.children) {
    button.setAttribute("aria-pressed", String(button.dataset.preset === selectedId));
  }
  pageCaption.textContent = page === "instruments" ? "Instrument page" : "Unavailable page";
  pageCaption.classList.toggle("unavailable", page !== "instruments");
  brightnessValue.textContent = brightness + "%";
  brightnessInput.value = brightness;
  dimButton.disabled = brightness === Number(brightnessInput.min);
  brightenButton.disabled = brightness === Number(brightnessInput.max);
  status.textContent = page !== "instruments" ? `${preset.label} preset · Page unavailable` :
    preset.iasKt === null ? "Lost preset · Data unavailable" : `${preset.label} preset · Test readings available`;
}

function select(id) {
  if (!Object.prototype.hasOwnProperty.call(presets, id)) {
    throw new RangeError("Unknown preset: " + id);
  }
  selectedId = id;
  page = "instruments";
  render();
}

function face(side) {
  if (!Object.prototype.hasOwnProperty.call(faces, side)) {
    throw new RangeError("Unknown display: " + side);
  }
  return faces[side];
}

function changePage() {
  page = page === "instruments" ? "unavailable" : "instruments";
  render();
}

function setBrightness(value) {
  brightness = Math.min(Number(brightnessInput.max), Math.max(Number(brightnessInput.min), value));
  render();
}

for (const id of presetIds) {
  const button = document.createElement("button");
  button.type = "button";
  button.dataset.preset = id;
  button.textContent = presets[id].label;
  button.addEventListener("click", () => select(id));
  presetGroup.append(button);
}
for (const button of document.querySelectorAll("[data-page]")) {
  button.addEventListener("click", changePage);
}
brightnessInput.addEventListener("input", () => setBrightness(Number(brightnessInput.value)));
dimButton.addEventListener("click", () => setBrightness(brightness - Number(brightnessInput.step)));
brightenButton.addEventListener("click", () => setBrightness(brightness + Number(brightnessInput.step)));

document.addEventListener("keydown", event => {
  if (event.metaKey || event.ctrlKey || event.altKey || event.isComposing) return;
  const key = event.key.toLowerCase();
  const presetIndex = "123456".indexOf(key);
  if (key.length === 1 && presetIndex >= 0) {
    event.preventDefault();
    select(presetIds[presetIndex]);
  } else if (key === "p") {
    event.preventDefault();
    if (!event.repeat) changePage();
  } else if (key === "-" || key === "+" || key === "=") {
    event.preventDefault();
    const step = Number(brightnessInput.step);
    setBrightness(brightness + (key === "-" ? -step : step));
  }
});

window.tejasDemo = Object.freeze({ presets, select, face });
select("level");
