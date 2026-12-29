"""V85 cloth option for the three V84 lower-seat swatches.

For each (kind, tag) in FACES, pass update(tag, (seat, surface), amount)
unpadded RGB uint8 crops of the original tj_c09_seat and tj_c09_surface
sheets in PNG row order. Surface channels are height, roughness and metal.
Return two new arrays in the same order. Keep the existing 10-pixel gutters
and use the parent's PNG compress_level=7 when comparing packed sizes.
Use 1 for the trial, 0.65 for a quieter comparison, 0 for the parent.

The 2019 portrait informs the dark inserts and broken crosswise grain only.
Their dye, relief and spacing are provisional. No image or scene I/O.
"""

import numpy as np
from PIL import Image


FACES = frozenset({('olive', 'pan'), ('bolster', 'bolster:L'), ('bolster', 'bolster:R')})
_SEEDS = {'pan': 8501, 'bolster:L': 8502, 'bolster:R': 8503}


def _ease(x, start, stop):
    t = np.clip((x - start) / (stop - start), 0, 1)
    return t * t * (3 - 2 * t)


def _pan(x, y):
    # Match C10 lower_nap._pan_marks exactly, including texel centres. C09
    # wraps the whole section. Only the middle of U lies on the top face.
    a = (x / 896 - .5) * 1104
    b = (1 - y / 576 - .572) * 493
    side = np.abs(a)
    # The binding crosses near row 75. Stay inside it and both side cords.
    face = (1 - _ease(side, 111, 132)) * _ease(b, -119, -89) * (1 - _ease(b, 119, 139))
    # Keep the centre run and both short details at the forward roll.
    face *= 1 - (1 - _ease(side, 2.8, 6)) * (1 - _ease(b, 8, 15))
    face *= 1 - (1 - _ease(abs(side - 85.5), 9, 14)) * _ease(b, 66, 75)

    # Original stitch centres (col, row) are (387.44, 288.09) and
    # (507.56, 288.09). With C09 fit's half-texel offset and (10, 10)
    # atlas origin these land at U=.194308 / .252958, V=.854205.
    # Protect a band on both sides of each stitch run, including corners.
    distance = np.maximum(abs(side - 74) - 13.5, abs(b + 36) - 34)
    cloth = face * _ease(distance, 3, 6)
    insert = face * _ease(-distance, 3, 4.6)
    return cloth, insert


def _cheek(tag, x, y):
    # C09 section 14 reaches the inner roll, 18 the crown. Stop before
    # the welt and its thread. The two charts differ near the gathered ends.
    left = tag == 'bolster:L'
    crown = 328 if left else 326
    rear = 328 if left else 324
    face = _ease(x, 125, 171) * (1 - _ease(x, crown - 17, crown + 5))
    return face * _ease(y, 39, 70) * (1 - _ease(y, rear, rear + 43))


def _weft(tag, w, h):
    """Short uneven bundles of thread, with no repeating grid or carrier."""
    rng = np.random.default_rng(_SEEDS[tag])
    # The cheek has almost twice as many texels across a given cloth width.
    span = 7 if tag == 'pan' else 13

    def field(dx, dy, ridges=False):
        grid = rng.standard_normal((round(h / dy), round(w / dx)), dtype='f')
        if ridges:
            # Interrupt each row and reject broad clouds in the new grain.
            grid = grid[1:-1] - .5 * (grid[2:] + grid[:-2])
        return np.asarray(Image.fromarray(grid).resize((w, h), Image.Resampling.BICUBIC))

    rows = field(span, 2.5, ridges=True)
    x = np.arange(w, dtype='f')
    drift = 1.25 * field(span * 3, 24) + .43 * field(span, 7)
    drift += .67 * (x - w * .5) / span
    v = np.clip(np.arange(h, dtype='f')[:, None] + drift, 0, h - 2)
    i = v.astype(np.int32)
    col = np.arange(w)
    first = rows[i, col]
    grain = first + (v - i.astype('f')) * (rows[i + 1, col] - first)
    return np.clip(grain, -2.1, 2.1)


def _shift(original, delta, step):
    # One common RGB increment preserves the existing quantised dye exactly.
    change = step * np.rint(delta / step)
    return np.clip(original + change, 0, 255).astype(np.uint8)


def update(tag, local, amount=1.0):
    """Blend the original 'pan', 'bolster:L' or 'bolster:R' pair by 0..1."""
    if tag not in _SEEDS or not 0 <= amount <= 1:
        raise ValueError('Expected a lower-seat tag and an amount in [0, 1]')
    h, w = (576, 896) if tag == 'pan' else (512, 704)
    seat, surface = map(np.asarray, local)
    if any(a.shape != (h, w, 3) or a.dtype != np.uint8 for a in (seat, surface)):
        raise ValueError(f'Expected two unpadded {w} x {h} RGB byte tiles for {tag}')
    if amount == 0:
        return seat.copy(), surface.copy()

    x = np.arange(w, dtype='f')[None, :] + .5
    y = np.arange(h, dtype='f')[:, None] + .5
    if tag == 'pan':
        cloth, insert = _pan(x, y)
        dye, darken = (45 + 47 + 45) / 3, 1.8
    else:
        cloth, insert = .79 * _cheek(tag, x, y), 0.
        dye, darken = 48., .9

    # Retain the parent tufts under the ribs. The smaller, darker inserts
    # have their own subdued pile inside the original stitched outlines.
    weft = _weft(tag, w, h)
    nap = seat.mean(axis=-1, dtype='f') - dye
    relief = surface[..., 0].astype('f') - 128
    matte = surface[..., 1].astype('f') - 206
    # Interrupt the crosswise grain where fewer original fibre tips show.
    thread = weft * np.clip(1 + relief / 35, .6, 1.4)
    # The middle cloth catches short, interrupted cross rows in the vacant
    # three-display photo. Carry the darker dye toward the binding without
    # painting belt shadows into the fabric. The smooth strip remains intact.
    pitch = 5.75 if tag=='pan' else 9.2
    phase = y/pitch + .037*np.sin(x*.103+y*.043) + .092*np.cos(x*.015)
    cords = np.cos(2*np.pi*phase)
    pickup = np.cos(2*np.pi*(x/4.45+.12*phase))
    loom = cords*(.68+.26*pickup) + .17*pickup
    dye_depth = 8.7 if tag=='pan' else 6.4
    tone = cloth * (5.6*thread + 4.5*loom - .54*nap - darken - dye_depth)
    tone += insert * (-16.5 - .39*nap)
    height = cloth * (6.4*weft + 5.2*loom - .36*relief) + insert * (3 - .34*relief)
    rough = cloth * (2.6*weft + 4.*loom - .40*matte - 5.) + insert * (7 - .28*matte)
    result = surface.copy()
    result[..., 0] = _shift(surface[..., 0], amount * height, 4)
    result[..., 1] = _shift(surface[..., 1], amount * rough, 4)
    return _shift(seat, amount * tone[..., None], 3), result
