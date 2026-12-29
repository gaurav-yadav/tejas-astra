"""C10 matte upholstery deltas in atlas texels and byte units."""

from hashlib import sha256

import numpy as np
from PIL import Image


def _centred(field, contrast):
    field = field - field.mean()
    return field * (contrast / max(float(field.std()), 1e-6))


def texture(tag, w, h):
    """Return zero-centred colour, height and roughness for one cloth island."""
    seed = sha256(f"C10/nap/{tag}".encode()).digest()[:8]
    rng = np.random.default_rng(int.from_bytes(seed, "little"))

    def patch(dx, dy):
        grid = rng.standard_normal((max(3, h // dy), max(3, w // dx)), dtype="f")
        return np.asarray(Image.fromarray(grid).resize((w, h), Image.Resampling.BICUBIC))

    # Rub follows the long grain more loosely than individual fibres.
    rub = _centred(patch(34, 55) + .8 * patch(7, 19), 2.5)
    # Drift the short tufts sideways by fractions of a texel. Local changes
    # of direction keep the ends from lining up across a row.
    y, x = np.ogrid[:h, :w]
    y = y.astype("f")
    offset = .23 * y + 2.1 * patch(23, 27) + .55 * patch(6, 8)
    u = x.astype("f") + (offset - offset.min())
    left = np.floor(u).astype(np.int32)
    blend = u - left.astype("f")
    width = left.max().item() + 2
    strands = rng.standard_normal((max(3, h // 4), width), dtype="f")
    fibres = np.asarray(Image.fromarray(strands).resize((width, h), Image.Resampling.BICUBIC))
    rows = np.arange(h)[:, None]
    tufts = fibres[rows, left] * (1 - blend) + fibres[rows, left + 1] * blend
    pile = _centred(tufts + .52 * patch(3, 3), 1)
    # Small clusters of exposed tips interrupt the softer, rubbed areas.
    tips = rng.standard_normal((h, w), dtype="f")
    density = np.clip(1 + .26 * patch(9, 12) - .06 * rub, .45, 1.65)
    nap = density * (pile + .52 * tips)
    colour = _centred(rub + 4.4 * nap, 5.2)
    height = _centred(nap, 8)
    roughness = _centred(4.6 * nap - 2.2 * rub, 7)
    return colour, height, roughness
