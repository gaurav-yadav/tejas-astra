"""V86 passive dial indices. Lengths and ivory tints are visual estimates."""

import numpy as np


def adjust(tag, rgb):
    """Return a fresh RGB byte core in the unpadded V85 C08 PNG row order."""
    if tag == 'dialUpper':
        h, span, base = 158, 26.38, np.array([24, 30, 36])
    elif tag == 'dialLower':
        h, span, base = 146, 24.08, np.array([22, 28, 34])
    else:
        raise ValueError(tag)
    rgb = np.asarray(rgb)
    if rgb.shape != (h, 324, 3) or rgb.dtype != np.uint8:
        raise ValueError('Expected an unpadded V85 RGB byte tile for ' + tag)
    result = rgb.copy()
    row, col = np.ogrid[:h, :324]
    x = -11.4 + 53.88*(col/323 - .5)
    y = span*(.5 - row/(h-1))

    def tint(area, strength, pigment, end=None):
        # Recover the C15 print density from the original grain and soft edges.
        # Bare V85 paint never exceeds 30 red. Stay inside the old strokes.
        mask = area & (rgb[..., 0] > 30)
        old = rgb[mask].astype(float)
        stock = (np.array([196, 192, 175]) - base)*strength
        density = np.clip((old[:, :1] - base[0])/stock[0], 0., 1.)
        keep = 1.
        if end is not None:
            distance = np.broadcast_to(end, area.shape)[mask, None]
            keep = np.clip(.5 + distance/.17, 0., 1.)
        delta = (pigment - base)*keep - stock
        result[mask] = np.rint(old + density*delta).clip(0, 255).astype(np.uint8)

    if tag == 'dialUpper':
        # Trim only the free ends. Keep the four breaks and side legends intact.
        dx = x + 11.2
        angle = np.arctan2(abs(y), abs(dx))
        rim = abs(np.hypot(dx, y) - 13.53) < .265
        short = np.maximum(.43 - angle, angle - .66) < .085/13.53
        long = np.maximum(.73 - angle, angle - 1.03) < .085/13.53
        trim = np.where(y > 0, np.where(dx < 0, .14, .36), np.where(dx < 0, .28, .11))
        tint(rim & short, .62, (190, 189, 175), 13.53*(angle - .43) - trim)
        tint(rim & long, .79, (207, 202, 184), 13.53*(1.03 - angle) - (.48 - trim))
    else:
        # Keep the fine shared outline. Shorten the inboard tab symmetrically.
        strip = abs(y + 11.1) < .53
        tint(strip & (abs(x + 20.6) < 1.325), 1., (223, 218, 197), 1.16 - abs(x + 20.6))
        tint(strip & (abs(x - 2.) < 1.325), 1., (219, 218, 204))
    return result
