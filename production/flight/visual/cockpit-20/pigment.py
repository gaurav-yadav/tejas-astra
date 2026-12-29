"""C20 provisional satin paint for the V87 wallfold bands, in PNG row order.

The two cockpit photographs inform the contrast and wear only. Coordinates
run aft to fore on both sides, then down the painted arc to the returned lip.
"""
import numpy as np


# Seed, x limits, and one existing fixing per strip (x, row at lower rim,
# trail length in pixels). The lap stations approximate its slight end rake.
_BANDS = {
    "fold:L": (8701, 2897, 3425, 3128, 77, 8),
    "fold:R": (8702, 2902, 3425, 3149, 54, 13),
    "lap:L":  (8703, 3137, 3320, 3180, 41, 9),
    "lap:R":  (8704, 3227, 3336, 3313, 38, 12),
}


def paint(tag):
    """Return separate uint8 arrays for sRGB, [255, roughness, metal], height."""
    seed, aft, fore, fixing, rim, length = _BANDS[tag]
    rng = np.random.default_rng(seed)
    lap = tag.startswith("lap:")
    if lap:
        w, h, colour = 288, 64, (105, 117, 125)
        crease, bend, curl = 39.5, 48, 56
    else:
        w, h, colour = 956, 94, (93, 105, 113)
        crease, bend, curl = 54, 64, 88
    x = np.arange(w, dtype=np.float32)[None, :]
    y = np.arange(h, dtype=np.float32)[:, None]

    def field(dx, dy):
        # Smooth interpolation between sparse, independently seeded paint dabs.
        u, v = x / dx, y / dy
        i, j = u.astype(int), v.astype(int)
        u, v = u - i, v - j
        u, v = u*u*(3-2*u), v*v*(3-2*v)
        knots = rng.standard_normal((h//dy + 2, w//dx + 2))
        rows = knots[:, i[0]] * (1-u) + knots[:, i[0]+1] * u
        return rows[j[:, 0]] * (1-v) + rows[j[:, 0]+1] * v

    def unit(a):
        return np.clip(a, 0, 1)

    def dab(distance, radius):
        return np.exp(-np.square(distance / radius))

    # Slowly varying warmth of the enamel and wider, softly polished areas.
    tint = field(67, 34)
    tone = field(43, 23)
    wipe = field(22, 8)
    fleck = field(5, 3)
    tooth = field(2, 2)
    warmth = 1.65 * (tint - tint.mean()) + .45 * wipe
    value = 1.7 * (tone - tone.mean()) + .85 * wipe + .36 * fleck

    # A little dust gathers inside the first change of slope and at the
    # foot of the lip. Keep the convex turn between them mostly clean.
    drift = .75 * wipe + .46 * fleck + .26 * tooth
    residue = unit(.42 + .28 * tone + .24 * fleck + .16 * tooth)
    inside = dab(y - crease + drift, 2.1) * residue
    foot = dab(y - curl + 2.7 + drift, 2.8) * unit(.5 - .34 * wipe + .2 * tooth)
    lower = unit((y - bend + 1.5 + drift) / 6)
    dirt = .63 * inside + foot + .22 * lower * unit(.65 + .24 * tone)
    if lap:
        dirt += .37 * dab(np.minimum(x, w-1-x) + drift, 4.5) * residue

    # One short, feathered run starting just under a head. No painted heads.
    px = (fixing - aft) * (w-1) / (fore - aft)
    fall = (y - rim) / length
    run = dab(x - px + .9 * fall + .36 * fleck, 1.3 + 1.8 * unit(1-fall))
    dirt += run * unit(1-fall) * unit(2 + 6*fall) * unit(.83 + .17 * tooth)

    # Short broken rubs on the exposed knuckle and rolled edge. Localised
    # pinches through the warm primer reveal a trace of cooler steel.
    contact = unit(.21 + .37 * field(29, 9) + .23 * fleck)
    shoulder = dab(y - bend + drift, 1.75)
    edge = dab(y - curl - .55 + .7 * drift, 1.55)
    rub = (.74 * shoulder + edge) * contact
    chips = unit((rub * (1 + .31 * tooth) - .39) * 1.85)
    steel = unit((chips - .67) * 3)

    value += 1.35 - 15 * dirt - 2.8 * lower + 12 * rub
    warmth += 1.4 * dirt + 1.9 * rub
    base = np.stack((colour[0] + value + warmth, colour[1] + value,
                     colour[2] + value - .82 * warmth), axis=-1)
    base += chips[..., None] * ((156, 154, 142) - base)
    base += steel[..., None] * ((132, 141, 146) - base)
    base = np.rint(base).clip(0, 255).astype(np.uint8)

    response = np.empty_like(base)
    response[..., 0] = 255
    satin = (166 if lap else 170) + 3.3 * tone - 2.3 * wipe
    rough = satin + 14 * dirt - 17 * rub - 7 * chips
    response[..., 1] = 2 * np.rint(rough / 2).clip(75, 92)
    response[..., 2] = 8 + 8 * np.rint(steel * 9)
    height = np.rint(128 + .8 * foot - 3 * chips - steel).astype(np.uint8)
    return base, response, height
