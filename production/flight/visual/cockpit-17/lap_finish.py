"""Optional V86 finish for the V85 C09 round tile, in place of fibre's round pass.

The 2019 view suggests a black face against a brighter rolled lip. The tint
and matte finish are provisional. The lip uses separate C09 swatches.
"""

import numpy as np


def _marks(rgb):
    # Bare V85 paint peaks at 36. Protect the faint three-texel Lanczos
    # fringe too, including pixels too dark to separate by colour alone.
    light = rgb.max(axis=2) >= 48
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(light, 3), (7, 7))
    offset = np.arange(-3, 4)
    disk = offset[:, None]**2 + offset**2 <= 9
    return windows[..., disk].any(axis=-1)


def adjust(rgb, surface):
    """Return independent RGB byte arrays for the two unpadded V85 cores."""
    colour, packed = np.asarray(rgb), np.asarray(surface)
    if any(a.shape != (296, 296, 3) or a.dtype != np.uint8 for a in (colour, packed)):
        raise ValueError('Expected two unpadded 296 x 296 C09 round RGB byte tiles')

    # The face reaches the outer texel centres. Reserve two full texels
    # around the circle and feather the finish over the next four.
    axis = np.arange(296) - 147.5
    inset = 147.5 - np.hypot(axis[:, None], axis)
    face = (inset > 2.) & ~_marks(colour)
    t = np.minimum((inset[face] - 2.) / 4., 1.)
    weight = t*t*(3. - 2.*t)

    # Reuse the sparse high and low points of the existing grain. A matte
    # field breaks up the broad reflection without adding painted shading.
    grain = np.sign(packed[..., 0][face].astype(np.int16) - 128)
    tint = np.array([6, 7, 9]) + 2*grain[:, None]
    matte = 236 + 6*grain
    paint, finish = colour.copy(), packed.copy()
    base, rough = colour[face], packed[..., 1][face]
    paint[face] = np.rint(base + (tint - base)*weight[:, None])
    finish[..., 1][face] = np.rint(rough + (matte - rough)*weight)
    return paint, finish
