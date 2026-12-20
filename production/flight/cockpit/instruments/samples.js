(function (root) {
  "use strict";

  // Synthetic instrument readings for the 24 fps, 673-frame art montage.
  // All numbers are illustrative. Frame 1 and 673 are 28 seconds apart.
  //          Frame   IAS    VSI  Pitch Bank  BARO  HDG  RPM  FUEL
  //                    KT  FT/MIN    deg      FT    deg   %    KG
  // Heading keys are continuous through 360; samples wrap to [0, 360).
  const timeline = [
    [          1,      0,     0,    0,   0,   120,  348,  55, 1650],
    [        145,      0,     0,    0,   0,   120,  348,  55, 1648],
    [        169,     18,     0,    0,   0,   120,  348,  63, 1647],
    [        193,     65,     0,    0,   0,   120,  348,  78, 1646],
    [        205,    125,   450,    7,   0,   124,  348,  95, 1645],
    [        217,    150,   900,   11,   0,   130,  348,  97, 1644],
    [        241,    182,  1400,   12,   0,   150,  348,  96, 1642],
    [        289,    215,  1600,    9,   0,   200,  348,  92, 1639],
    [        337,    245,  1500,    7,   0,   255,  348,  87, 1636],
    [        349,    250,  1350,    6,   0,   268,  348,  88, 1635],
    [        373,    265,  1000,    5,  28,   288,  355,  89, 1633],
    [        397,    275,     0,    1,  30,   297,  359,  82, 1631],
    [        421,    265, -1200,   -5,  22,   287,  366,  73, 1629],
    [        445,    250, -1500,   -6,   0,   264,  370,  68, 1627],
    [        469,    232, -1400,   -5,   0,   239,  370,  63, 1625],
    [        517,    195, -1200,   -3,   0,   195,  370,  58, 1622],
    [        565,    160, -1000,    1,   0,   158,  370,  61, 1620],
    [        577,    148,  -800,    3,   0,   149,  370,  59, 1619],
    [        589,    136,  -500,    5,   0,   132,  370,  57, 1618],
    [        601,    115,     0,    0,   0,   120,  370,  55, 1617],
    [        625,     55,     0,    0,   0,   120,  370,  55, 1616],
    [        657,      0,     0,    0,   0,   120,  370,  55, 1615],
    [        673,      0,     0,    0,   0,   120,  370,  55, 1615]
  ];

  function sample([iasKt, verticalSpeedFpm, pitchDeg, bankDeg, altFt,
                   headingDeg, rpmPct, fuelKg], gear) {
    const heading = headingDeg === null ? null : ((headingDeg % 360) + 360) % 360;
    return Object.freeze({
      iasKt, verticalSpeedFpm, pitchDeg, bankDeg, altFt,
      headingDeg: heading, rpmPct, fuelKg, gear: Object.freeze(gear)
    });
  }

  const up = { nose: "up", left: "up", right: "up" };
  const down = { nose: "down", left: "down", right: "down" };
  const presets = Object.freeze({
    level:    sample([245,     0,  0,   0, 3200, 348, 85, 1636], up),
    climb:    sample([286,  1500, 12,  15, 4200, 355, 92, 1633], up),
    descent:  sample([312, -1000, -7, -18, 2900,  10, 68, 1627], up),
    zero:     sample([  0,     0,  0,   0,    0,   0,  0,    0], down),
    lost:     sample([null, null, null, null, null, null, null, null],
                     { nose: null, left: null, right: null }),
    restored: sample([268,   500,  4,   8, 3000,   5, 81, 1630], up),
    partial:  sample([168,  null,  2,  -8,  620,   0, 73, null],
                     { nose: "down", left: "transit", right: null }),
    approach: sample([145,  -700,  3,   0,  650,  10, 64, 1620], down)
  });

  // Source: production/gear_revision.py, front_pose, main_pose and sampled
  // keys (L345–374). Mac visual 10's recorded support keys confirm the
  // endpoints below. Both mains share timing. The return keys mirror at
  // frame 806 - f. DOWN and UP indicate visual leg pose only. Door motion
  // continues separately within 241–337 and 469–565.
  function legPose(f, lastDown, firstUp) {
    if (f <= lastDown || f >= 806 - lastDown) return "down";
    if (f >= firstUp && f <= 806 - firstUp) return "up";
    return "transit";
  }

  function frame(f) {
    if (typeof f !== "number" || Number.isNaN(f)) {
      throw new TypeError("Frame must be a number");
    }
    f = Math.max(1, Math.min(673, f));

    const index = timeline.findIndex(([at]) => at >= f);
    const start = timeline[Math.max(0, index - 1)];
    const end = timeline[index];
    const t = index === 0 ? 0 : (f - start[0]) / (end[0] - start[0]);
    const weight = t * t * (3 - 2 * t);
    const values = start.slice(1).map((value, i) => value + (end[i + 1] - value) * weight);

    const main = legPose(f, 250, 314);
    return sample(values, { nose: legPose(f, 264, 316), left: main, right: main });
  }

  function preset(id) {
    if (!Object.prototype.hasOwnProperty.call(presets, id)) {
      throw new RangeError("Unknown instrument preset: " + id);
    }
    return presets[id];
  }

  root.TejasSamples = Object.freeze({ frame, preset });
})(typeof window === "undefined" ? globalThis : window);
