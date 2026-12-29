"""V86 side cushion study. The finer weave and dye depth are provisional."""

import numpy as np


def _ease(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3. - 2.*t)


def _rows(field):
    # Estimate only the long crosswise marks. Compare seven texels along
    # a thread with one C15 row pitch across it, retaining the slower wear.
    window = np.lib.stride_tricks.sliding_window_view
    run = window(field, 7, axis=1).mean(axis=-1, dtype='f')
    ground = window(run, 9, axis=0).mean(axis=-1, dtype='f')
    return np.pad(run[4:-4] - ground, ((4, 4), (3, 3)))


def adjust(tag, colour, surface):
    """Return new C09 colour and height/roughness/metal cores in PNG row order."""
    if tag not in ('bolster:L', 'bolster:R'):
        raise ValueError('Expected bolster:L or bolster:R')
    colour, surface = np.asarray(colour), np.asarray(surface)
    if any(a.shape != (512, 704, 3) or a.dtype != np.uint8 for a in (colour, surface)):
        raise ValueError('Expected two unpadded 704 x 512 RGB byte tiles')

    # Same texel centres and inner roll as C15 twill._cheek. Fade out
    # before the stitched welt and the different gathers at the two ends.
    x = np.arange(704, dtype='f')[None, :] + .5
    y = np.arange(512, dtype='f')[:, None] + .5
    crown, rear = (328, 328) if tag == 'bolster:L' else (326, 324)
    face = _ease((x - 125)/46) * (1 - _ease((x - crown + 17)/22))
    face = face * _ease((y - 39)/31) * (1 - _ease((y - rear)/43))

    # Two crossings per old rib. Let the original threads deflect the
    # weave and expose the raised yarn tips without adding random grain.
    row = _rows(colour.mean(axis=2, dtype='f'))
    height, rough = surface[..., 0], surface[..., 1]
    u = x/5.25 + .026*y + .12*np.sin(.077*y + .014*x)
    v = y/4.6 + .09*np.sin(.103*x + .043*y) + .18*np.cos(.015*x) + .032*row
    crossing = np.cos(2*np.pi*u) * np.cos(2*np.pi*v)
    yarn = crossing * np.clip(1 + .038*(height.astype('f') - 128), .45, 1.45)

    # Keep C09's three-byte dye steps and the exact channel differences.
    depth = np.clip(9. + .87*row - 4.*yarn, 0., 18.)
    offset = 3*np.rint(face*depth/3)
    paint = colour - np.minimum(offset, colour.min(axis=2)).astype('uint8')[..., None]

    finish = surface.copy()
    for channel, base, change, limit in (
        (0, height, 4.8*yarn - .84*_rows(height), 12),
        (1, rough, 1.8*yarn - .80*_rows(rough), 8),
    ):
        delta = 4*np.rint(face*np.clip(change, -limit, limit)/4)
        finish[..., channel] = np.clip(base + delta, 0, 255)
    return paint, finish
