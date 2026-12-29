"""Optional V86 satin study for the C11 liners. All wear is provisional.

DDR 2019 and Frontlines 03:26 give visual context only. Keep the original
enamel colour, relief and metal. Soften roughness where the folds catch light.
"""

import numpy as np


# Local U, V, half-width, half-length, peak roughness reduction in bytes.
# Follow the breaks in each cheek. The lower roll spans just two texel centres.
_RUBS = {
    ('wall', 'L'): (
        (.250, .178, .018, .086, 11), (.246, .398, .015, .047, 9),
        (.249, .565, .019, .096, 15), (.254, .747, .016, .054, 12),
        (.256, .856, .014, .083, 17), (.248, .904, .011, .037, 8),
        (.475, .234, .005, .052, 12), (.474, .468, .005, .086, 15),
        (.476, .611, .005, .038, 9), (.475, .781, .005, .077, 17),
        (.474, .923, .005, .032, 10),
    ),
    ('wall', 'R'): (
        (.254, .127, .015, .049, 9), (.248, .352, .018, .058, 13),
        (.244, .505, .014, .087, 11), (.253, .702, .017, .044, 10),
        (.255, .794, .015, .075, 16), (.250, .918, .017, .046, 12),
        (.475, .195, .005, .071, 13), (.476, .404, .005, .052, 11),
        (.474, .579, .005, .054, 12), (.475, .741, .005, .062, 15),
        (.476, .858, .005, .081, 14),
    ),
    # Both seals share this strip. Its V runs opposite to the wall panels.
    ('edge', None): (
        (.869, .102, .012, .065, 8), (.866, .284, .009, .048, 5),
        (.870, .430, .011, .090, 7), (.868, .754, .011, .056, 4),
    ),
}


def _handling(u, v, side):
    # One soft sector just outside each washer. The UV footprint is elliptical.
    directions = ((-.6, .8), (.9, .4), (-.2, -1.)) if side == 'L' else (
        (.4, -.9), (-.8, -.6), (.7, .7))
    x = (u - .3993) / .0509
    wear = 0.
    for centre, (a, b) in zip((.7294, .79595, .8625), directions):
        y = (v - centre) / .00742
        rim = (np.hypot(x, y) - 1.19) / .19
        sector = np.clip(a*x + b*y - .25, 0., 1.)
        wear += 6. * sector * np.maximum(0., 1. - rim**2)**2
    return wear


def adjust(kind, key, rgb, surface):
    """Return two independent uint8 RGB cores in PNG row order, without gutters."""
    colour, packed = np.asarray(rgb), np.asarray(surface)
    if (colour.ndim != 3 or colour.shape[-1] != 3 or packed.shape != colour.shape
            or colour.dtype != np.uint8 or packed.dtype != np.uint8):
        raise ValueError('Expected matching RGB byte tiles')
    rubs = _RUBS.get((kind, key))
    if rubs is None:
        return colour.copy(), packed.copy()

    h, w = colour.shape[:2]
    if (h, w) != ((604, 204) if kind == 'wall' else (65, 178)):
        raise ValueError('Expected an unpadded C11 tile')
    u = np.linspace(0., 1., w)
    v = np.linspace(1., 0., h)[:, None]
    wear = _handling(u, v, key) if kind == 'wall' else np.zeros((h, w))
    for x, y, width, length, peak in rubs:
        d2 = ((u - x) / width)**2 + ((v - y) / length)**2
        wear = np.maximum(wear, peak * np.maximum(0., 1. - d2)**2)

    # Let the original grain interrupt the sheen without painting new noise.
    grain = np.clip(.88 + .045 * (packed[..., 0] - 128.), .7, 1.)
    result = packed.copy()
    result[..., 1] = np.maximum(0., packed[..., 1] - np.rint(wear * grain))
    return colour.copy(), result
