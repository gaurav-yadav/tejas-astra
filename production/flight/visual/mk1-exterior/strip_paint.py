"""V16 fixed leading edges, shared from root to tip on both wings.

LA-5018 and LA-5020 guide the broken upper rub and six dark accents.
PIB, 0771 and SunMedia temper the contrast. The lower traces come
from f20533. Pair spacing, scuffs and satin response are art choices.
"""
from pathlib import Path


FILE = 'V16-swept-edge.png'
SIZE = (4096, 768)
BASE = (168, 128, 128)
LENGTHS = (2.12, 1.62, 1.31)


def generate():
    import numpy as np
    from PIL import Image

    width, height = SIZE
    rng = np.random.default_rng(160731)
    u = (np.arange(width, dtype=np.float32)[None, :] + .5) / width
    v = 1 - (np.arange(height, dtype=np.float32)[:, None] + .5) / height
    signed = (v - .5) / .334
    t = np.abs(signed)
    upper = signed > 0
    depth = np.where(upper, .245, .128).astype(np.float32)
    output = np.full((height, width, 3), BASE, dtype=np.uint8)

    def ramp(low, high, value):
        q = np.clip((value - low) / (high - low), 0, 1)
        return q * q * (3 - 2 * q)

    # Work through both internal cuts with a single continuous grain.
    # Stretch the source grid by the painted lengths to vary texel density.
    span = (u - .05) / .30
    x = sum(length * np.clip(span - i, 0, 1)
            for i, length in enumerate(LENGTHS))
    y = signed * depth

    def grain(along, across, slope=0):
        """Bilinear random field with a slight bias along the sweep."""
        col = x / along
        row = (y + slope * x + .5) / across
        ix = col.astype(np.int32)
        iy = row.astype(np.int32)
        grid = rng.standard_normal((int(iy.max()) + 2, int(ix.max()) + 2),
                                   dtype=np.float32)
        dx = col - ix.astype(np.float32)
        dy = row - iy.astype(np.float32)
        a = grid[iy, ix] * (1 - dx) + grid[iy, ix + 1] * dx
        b = grid[iy + 1, ix] * (1 - dx) + grid[iy + 1, ix + 1] * dx
        return a * (1 - dy) + b * dy

    def panel(values):
        a, b, c = values
        return (a + (b - a) * ramp(.991, 1.009, span)
                + (c - b) * ramp(1.989, 2.011, span))

    haze = grain(.19, .043)
    brush = grain(.042, .0022, .009)
    hair = grain(.014, .0011, -.017)
    grain_tip = np.clip(brush * .65 + hair * .55, -2, 2)
    polish = np.exp(-((t / .34) ** 2))
    face = 1 - ramp(.985, 1.007, t)
    red = face * (panel((2, 5, 4)) + 2.4 * haze + 2.6 * grain_tip + 6 * polish)
    green = face * (panel((-12, -19, -15)) + 4 * haze + 6 * grain_tip - 8 * polish)
    blue = face * (1.5 * grain_tip + 1.3 * np.maximum(brush - 1, 0))

    # Feather the rubbed paint into the surrounding wing. The join itself
    # is cut into the mesh. Keep the front boundary registered to that cut.
    wear = grain(.083, .016, -.01)
    reach = np.clip(1.265 + .024 * haze + .013 * wear, 1.19, 1.31)
    rub = upper * ramp(1, 1.012, t) * (1 - ramp(reach - .043, reach, t))
    broken = np.clip(.68 + .15 * haze + .18 * wear + .08 * brush, .1, 1)
    red += rub * (26 * broken + 5.0 * grain_tip)
    green += rub * (-31 * broken + 5 * grain_tip)
    blue += rub * (2 * grain_tip + wear)

    def dab(panel_id, fraction, row, length, breadth, tone):
        # Soft square ends with about one texel of antialiasing per side.
        distance = (span - panel_id - fraction) * LENGTHS[panel_id]
        across = (signed - row) * depth
        dx = (np.abs(distance) - length / 2) / (LENGTHS[panel_id] / (.30 * width))
        dy = (np.abs(across) - breadth / 2) / (depth / (.334 * height))
        mask = 1 - ramp(-.85, .85, np.maximum(dx, dy))
        for field, delta in zip((red, green, blue), tone):
            field += mask * delta

    # The tapered dark root line and short outer return read even
    # with the strip seated in the closer-to-neutral display pose.
    edge = ramp(.0, .17, t) * (1 - ramp(.83, 1.06, t))
    inset = (1 - ramp(.0041, .0091, np.abs(span + .001))) * (.995 - .414 * t)
    outside = (1 - ramp(.0014, .0036, np.abs(span - 3))) * .57
    accent = (inset + outside) * (1 - ramp(.85, 1.08, t))
    red -= 169 * accent
    green += 19 * accent
    blue -= 13 * accent * edge
    red -= 47 * np.exp(-((t-1.)/.014)**2)
    # A fine worn line follows the turns. At rest the enclosed bright
    # points are visible only in the closer views.
    for crossing in (1., 2.):
        stripe = np.exp(-((span - crossing) / .0027)**2)
        red -= stripe * (1 - ramp(.96, 1.028, t)) * 96.
        green += 14. * stripe * face
    for index in (1, 2):
        for f in (.20, .50, .80):
            middle = f == .50
            length = .040 if middle else .024
            breadth = .025 if middle else .031
            # Tiny turn of light, then a shadow and a darker seat. Keep
            # the bright interior pin confined to the wider centre mark.
            dab(index, f, 1.038, length+.005, breadth+.006, (16, -23, 10))
            dab(index, f, 1.036, length, breadth, (-124, 37, -60))
            dab(index, f-.001, 1.025, length-.003, .003, (39, -24, 18))
            if middle:
                dab(index, f + .004, 1.042, .006, .008, (143, -44, 31))

    # Faint paired touches under the join, partly obscured in the roll.
    for index, fraction in ((0, .74), (1, .48), (2, .27), (2, .78)):
        for offset in (-.009, .009):
            dab(index, fraction + offset, -1.067, .008, .032, (-62, 11, -9))

    fade = (ramp(.04, .05, u) * (1 - ramp(.95, .96, u))
            * (1 - ramp(1.31, 1.33, t)))
    for channel, field in enumerate((red, green, blue)):
        output[:, :, channel] = np.clip(np.rint(BASE[channel] + field * fade), 0, 255)

    store = Path(__file__).resolve().parents[4] / '.research/mk1-exterior/art'
    store.mkdir(parents=True, exist_ok=True)
    Image.fromarray(output).save(store / FILE, compress_level=6)


if __name__ == '__main__':
    generate()
