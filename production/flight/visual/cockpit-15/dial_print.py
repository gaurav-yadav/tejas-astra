"""V85 right rotary face paint. The broken prints are visual estimates from DDR 2019."""
import numpy as np


def mark(tag, pages):
    """Paint a blank C08 tile, retaining the original light page."""
    if tag == 'dialUpper':
        h, height, centre = 158, 26.38, 3192.1
    elif tag == 'dialLower':
        h, height, centre = 146, 24.08, 3165.4
    else:
        raise ValueError(tag)
    w = 324
    rgb, rm, lamp, relief = pages
    if (rgb.shape != (h, w, 3) or rm.shape != rgb.shape or
            relief.shape != (h, w) or lamp.shape != relief.shape or
            any(np.any(p) for p in pages)):
        raise ValueError('Require a clear C08 canvas for ' + tag)

    iy, ix = np.ogrid[:h, :w]
    x = -11.4 + 53.88*(ix/(w-1) - .5)
    y = centre + height*(.5 - iy/(h-1))
    ink = np.zeros((h, w))

    def cover(distance):
        return np.clip(.5 - distance/.17, 0, 1)

    def dash(u, v, length, width, strength=1.):
        stroke = cover(abs(x-u)-length/2) * cover(abs(y-v)-width/2)
        np.maximum(ink, strength*stroke, out=ink)

    if tag == 'dialUpper':
        # Short, uneven runs in the pockets above and below the two small caps.
        for v, pieces in (
            (3200.35, [(-32.1, 1.68), (-29.8, 1.95), (-27.94, .66), (-26.23, 1.54)]),
            (3199.52, [(4.85, 2.36), (7.16, .94), (9.16, 1.88)]),
            (3184.58, [(-30.2, .86), (-28.28, 1.84), (-25.86, 1.54)]),
            (3184.08, [(5.94, 1.72), (8.55, 2.13)]),
        ):
            for u, span in pieces:
                dash(u, v, span, .86 if v > centre else .65, .94 if v > centre else .77)

        # Keep the existing raised scale dominant. Only its four exposed
        # shoulders have room for a little interrupted outer paint.
        dx, dy = abs(x+11.2), abs(y-centre)
        angle = np.arctan2(dy, dx)
        rim = cover(abs(np.hypot(dx, dy)-13.53)-.18)
        for start, end, strength in ((.43, .66, .62), (.73, 1.03, .79)):
            arc = cover(13.53*np.maximum(start-angle, angle-end))
            np.maximum(ink, strength*rim*arc, out=ink)
        base = (24, 30, 36)
    else:
        # Two quiet rounded outlines share one fine divider. Break the
        # return below each wheel for a heavier, isolated ivory tab.
        dy = y-centre
        for u in (-20.6, 2.):
            dx = abs(x-u)
            corner = np.hypot(np.maximum(dx-8.1, 0), np.maximum(abs(dy)-7.94, 0))
            frame = cover(abs(corner-3.2)-.16)
            frame *= 1 - cover(dx-2.04)*cover(dy+10)
            np.maximum(ink, .5*frame, out=ink)
            dash(u, 3154.3, 2.48, .89)
        # The outer return runs past the two original slotted heads.
        for v in (3156.6, 3174.1):
            ink *= cover(2.12-np.hypot(x-12.8, y-v))
        base = (22, 28, 34)

    rng = np.random.default_rng(8515+h)
    grain = rng.standard_normal((h, w))
    ink *= np.clip(1 - .095*abs(grain), 0, 1)
    pigment = np.array(base) + (1.36*grain)[..., None]
    colour = pigment + ink[..., None]*(np.array([196, 192, 175])-pigment)
    rough = 157 + 5.2*grain - 15*ink
    packed = np.stack((np.full_like(rough, 255), rough, np.full_like(rough, 5)), axis=2)

    def pixel(value):
        return np.rint(value).clip(0, 255).astype('uint8')

    return pixel(colour), pixel(packed), lamp, pixel(128 + 1.1*grain + 3*ink)
