"""C12 trial for the four unpadded C08 footwell swatches."""

import numpy as np


_SEEDS = {"toe:L": 841, "toe:R": 842, "heel:L": 843, "heel:R": 844}


def _mottle(rng, x, y, cells):
    """Interpolate irregular patches over the swatch."""
    grid = rng.standard_normal((cells + 1, cells + 1))
    u, v = x * cells, y * cells
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    top = grid[j, i] * (1 - a) + grid[j, i + 1] * a
    bottom = grid[j + 1, i] * (1 - a) + grid[j + 1, i + 1] * a
    return top * (1 - b) + bottom * b


def update(tag, maps, amount=1.):
    """Blend original C08 art towards the trial, preserving packed R/B and light."""
    if tag not in _SEEDS or amount == 0:
        return tuple(field.copy() for field in maps)
    colour, packed, light, height = maps
    rng = np.random.default_rng(_SEEDS[tag])
    h, w = height.shape
    row, col = np.ogrid[:h, :w]
    x, y = (col + .5) / w, (row + .5) / h
    cloud = _mottle(rng, x, y, 9)
    grain = _mottle(rng, x, y, 75)
    fine = rng.standard_normal((h, w))

    if tag.startswith("toe"):
        # One oblique rub, broad at entry and feathered towards the tip.
        side = 1 if tag == "toe:L" else -1
        along = y - (.62 if side == 1 else .57)
        across = x - .5 - side * (.055 + .39 * along) + .012 * cloud
        width = .125 + .085 * along
        rub = np.exp(-((across / width)**2 + (along / .235)**2))
        contact = np.exp(-((across / .32)**2 + (along / .33)**2))
        tone = (66, 70, 72)
        pigment = cloud * 1.6 + grain * 2 + fine * 2.6 + rub * 5
        rough = 163 + cloud * 4 + grain * 3 + fine * 4 - contact * 19 - rub * 9
        relief = 128 + (fine * 7 + grain * 2) * (1 - .24 * contact)
    else:
        # Keep a broad satin patch and a trace of the original brushed insert.
        contact = np.exp(-(((x - .5) / .34)**2 + ((y - .58) / .36)**2))
        tone = (54, 60, 64)
        pigment = cloud + grain + fine * 1.2 + contact * 2
        rough = 156 + cloud * 3 + grain * 2 + fine * 3 - contact * 12
        relief = 128 + fine * 3 + grain

    def blend(source, target):
        strength = amount if tag.startswith("toe") else .92 * amount
        mixed = source + strength * (target - source)
        return np.rint(mixed).clip(0, 255).astype(source.dtype)

    material = packed.copy()
    material[..., 1] = blend(packed[..., 1], rough)
    return (blend(colour, tone + pigment[..., None]), material,
            light.copy(), blend(height, relief))
