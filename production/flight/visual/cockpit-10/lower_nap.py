"""C10 lower seat cloth on the three existing C09 cushion tiles."""

import numpy as np
import nap

import palette


# Provisional sRGB dyes and independent fibre patterns on the two rolls.
_CLOTH = {
    ('olive', 'pan'): (45, 47, 45),
    ('bolster', 'bolster:L'): (48, 50, 46),
    ('bolster', 'bolster:R'): (48, 50, 46),
}


def _pan_marks(w, h):
    """Retain the C09 cloth.sample crown projection and stitch phase."""
    x = np.arange(w, dtype='f')[None, :] + .5
    y = np.arange(h, dtype='f')[:, None] + .5
    a = (x / w - .5) * 1104
    b = (1 - y / h - .572) * 493
    side = abs(abs(a) - 74) - 13.5
    end = abs(b + 36) - 34
    panel = np.maximum(side, end)
    run = np.where(side > end, b, a)
    dash = np.clip(.56 + .77 * np.cos(run * 1.43), 0, 1)
    thread = 6.7 * np.exp(-.5 * (panel / 1.19)**2) * dash
    thread -= .86 * np.exp(-.5 * (panel / 2.7)**2)
    rolled = np.clip((b - 75) / 30, 0, 1) * np.clip((151 - b) / 25, 0, 1)
    thread += rolled * (1.98 * np.exp(-((abs(a) - 88) / 2.2)**2)
                        - 1.6 * np.exp(-((abs(a) - 83) / 2.8)**2))
    wear = -.68 * np.clip(.5 - panel / 3, 0, 1)
    wear -= .98 * np.exp(-.5 * (a / 1.04)**2) * np.clip((8 - b) / 4, 0, 1)
    return thread, wear


def sample(kind, tag, w, h):
    """Return sRGB and linear height / roughness / metal byte arrays."""
    dye = _CLOTH[kind, tag]
    colour,relief,finish = nap.texture(tag,w,h)
    height = 128 + relief
    rough = 206 + finish
    if tag == 'pan':
        thread, wear = _pan_marks(w, h)
        colour += 3.2 * thread + 3.9 * wear
        height += 4.1 * thread
        rough -= 2.3 * thread + 4 * wear

    rgb = palette.quantise(colour[..., None] + np.asarray(dye, dtype='f'), 3)
    surface = np.stack((height, rough, np.zeros_like(height)), axis=-1)
    return rgb, palette.quantise(surface, 4)
