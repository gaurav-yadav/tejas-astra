"""C11 sill finishes. All colour and surface values are provisional art choices."""

import numpy as np


# C08-compatible sRGB, linear roughness and metal bytes, stable noise seed.
_FINISH = {
    'seal':     ((29, 33, 35), 177,   0, 1101),
    'rubber':   ((42, 46, 49), 161,   0, 1102),
    'edge':     ((38, 43, 47), 127,   5, 1103),
    'charcoal': ((51, 57, 62), 138,  45, 1104),
    'wall':     ((91, 105, 113), 143,  6, 1105),
    'return':   ((82, 95, 102), 147,  6, 1106),
    'alloy':    ((137, 145, 145), 118, 122, 1107),
    'rib':      ((67, 77, 81), 138,  19, 1109),
    'recess':   ((24, 28, 31), 182,   0, 1108),
}


def _axis(length, spacing, rng):
    position = np.arange(length) / spacing + rng.random()
    index = position.astype(np.intp)
    t = position - index
    return index, t * t * (3 - 2 * t)


def _field(rng, w, h, spacing):
    """Smooth random values at a fixed texel scale, independent of UV aspect."""
    x, u = _axis(w, spacing, rng)
    y, v = _axis(h, spacing, rng)
    grid = rng.uniform(-1, 1, (y[-1] + 2, x[-1] + 2))
    rows = grid[:, x] * (1 - u) + grid[:, x + 1] * u
    return rows[y] * (1 - v[:, None]) + rows[y + 1] * v[:, None]


def _bytes(values):
    return np.clip(np.rint(values), 0, 255).astype(np.uint8)


def sample(kind, tag, w, h):
    """Return (sRGB, linear height/roughness/metal), each h by w by 3 uint8."""
    tone, roughness, metal, seed = _FINISH[kind]
    if tag is not None:
        if kind != 'wall' or tag not in ('L', 'R'):
            raise ValueError((kind, tag))
        seed += 100 if tag == 'L' else 200
    rng = np.random.default_rng(seed)
    haze = _field(rng, w, h, 34)
    mottling = _field(rng, w, h, 9)
    grain = _field(rng, w, h, 2)
    elastomer = kind in ('seal', 'rubber')

    # Scattered burnishing can land anywhere within a padded swatch.
    rub = np.clip(haze + .5 * mottling - .35, 0, 1) if kind == 'edge' else 0
    tint = 2.9 * haze + 1.8 * mottling + (2.4 if elastomer else 1.3) * grain + 6 * rub
    colour = np.asarray(tone) + tint[..., None]
    height = 128 + (6 if elastomer else 3) * grain + 1.5 * mottling
    rough = roughness - 7 * haze + 5 * mottling + 4 * grain - 16 * rub
    surface = np.stack((height, rough, np.full_like(height, metal)), axis=-1)
    return _bytes(colour), _bytes(surface)
