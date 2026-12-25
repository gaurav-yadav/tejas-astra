"""V25 pale nose, original linear CHANNEL_PACKED data for SM_TJ_Nose.

Run offline with the art directory as the optional first argument.
R tint (152 neutral), G roughness (128 neutral), B narrow line and disc ink,
A amber disc coverage. Straight RGBA throughout, including transparent pixels.
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image


FILE = 'V25-cone.png'
SIZE = 2048

# V23 root X 4.82..6.60. The caller centres Z on each ring before taking
# v = (atan2(z - centre, y) / tau + .25) % 1. Sample at pixel centres.
U = (np.arange(SIZE, dtype=np.float32)[None, :] + .5) / SIZE
V = 1 - (np.arange(SIZE, dtype=np.float32)[:, None] + .5) / SIZE


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def wash(rng, columns, rows):
    """Soft irregularities with periodic angular interpolation across the belly."""
    knots = rng.standard_normal((rows, columns), dtype=np.float32)
    # A full tile on either side supplies the cubic kernel with wrapped rows.
    tiled = Image.fromarray(np.tile(knots, (3, 1)))
    return np.asarray(tiled.resize((SIZE, SIZE), Image.Resampling.BICUBIC,
                                  box=(0, rows, columns, 2 * rows)))


def finish(rng):
    # 0841 (14:01) and f20532 (14:16.356) show two soft transverse rubs.
    # Let them break up around the cone. Avoid a hard engraved ring or
    # the broad light/dark division that shifts in the taxi views.
    haze = wash(rng, 13, 22)
    drag = wash(rng, 7, 156)
    scuff = wash(rng, 96, 37)
    rub = np.zeros_like(haze)
    for centre, width, strength in ((.153, .010, 1.), (.542, .008, .84)):
        offset = U - centre - .003 * wash(rng, 3, 9)
        broken = smooth(-1.4, .95, wash(rng, 5, 12) + .22 * scuff)
        core = np.exp(-.5 * (offset / width) ** 2)
        fringe = np.exp(-.5 * (offset / (2.7 * width)) ** 2)
        rub += strength * broken * (.72 * core + .28 * fringe)

    # Short quiet return adjacent to the join in 0046. Keep the narrow
    # glint at the join itself under the control of the scene lighting.
    edge = np.exp(-.5 * ((U - .012) / .005) ** 2)
    tooth = rng.standard_normal(haze.shape, dtype=np.float32)
    fade = 1 - smooth(.76, .995, U)
    tint = 1.45 * haze + .78 * drag + .48 * scuff + .38 * tooth
    rough = 2.2 * haze + 1.8 * drag - 1.35 * scuff + 1.24 * tooth
    red = 152 + fade * (1.19 * tint - 6.4 * rub - 5.4 * edge)
    green = 128 + fade * (rough + 6.8 * rub + 3 * edge)
    return red, green


def marks():
    # Recording crops in source pixels (left, top, right, bottom),
    # References/Mk1-fZs1dI_lHNo. Centres are provisional game UVs.
    # 0046 (00:46) port (700,895,1530,1040), disc near (1480,977).
    # 0273 (04:33) starboard (2550,1290,3400,1440), near (2585,1357).
    # f06408 (04:27.267) (1260,1190,1780,1320) supports unequal runs.
    # HAL-LA5018 (Finish-19) (405,875,465,925) corroborates port disc.
    # PIL centres (x,y): L (55,1558), R (55,490). V23 base half-height
    # .436 gives an angular pixel about 1.58 times an axial pixel here.
    # The enlarged 0046 frame resolves three short warm rays. Their
    # exact width, hue and the smaller 0273 disc interior are provisional.
    alpha = np.zeros((SIZE, SIZE), dtype=np.float32)
    blue = np.zeros_like(alpha)
    for side, end, peak in ((.25, .447, .195), (.75, .998, .912)):
        along = (U - .027) * SIZE
        sign = 1 if side == .25 else -1
        # Both taxi crops put the disc just below the widest section.
        centre = side - .011 * sign
        up = (V - centre) * SIZE * 1.58 * sign
        radius = np.hypot(along, up)
        field = 1 - smooth(23, 26, radius)
        alpha += .94 * field
        spokes = np.cos(3 * np.arctan2(along, up))
        ink = np.maximum(smooth(.66, .91, spokes), 1 - smooth(2, 4, radius))
        blue += (.87 * ink + .055 * smooth(22, 26, radius)) * field

        # 0042/45/46 lose the port trace well before the tip. 0270/73
        # retain a darker, longer trace. Leave hue to the material.
        latitude = centre + .014 * sign
        distance = abs(V - latitude) * SIZE
        width = np.interp(U, [0, .4, .8, .965, 1], [1.82, 2.41, 4.8, 11., 17.])
        line = np.exp(-.5 * (distance / width) ** 2)
        extent = smooth(.007, .013, U) * (1 - smooth(end - .022, end, U))
        # 0046 has a pair of dots above the disc and a small dark
        # end point. 0273 shows a wider near-end of the strip.
        if side == .25:
            for along_u in (.018, .032):
                dot = np.hypot((U - along_u) * SIZE, distance * 1.58)
                blue += .23 * (1 - smooth(2.4, 5.5, dot))
        if side == .25:
            lap = np.hypot((U - .439) * SIZE, distance * 1.13)
            accent = .36 * (1 - smooth(3, 6, lap))
        else:
            # A short broadening of the stripe in the 04:33 crop.
            cap = smooth(.008, .012, U) * (1 - smooth(.015, .034, U))
            accent = .924 * cap * (1 - smooth(1.7, 4.93, distance))
        blue += np.maximum(peak * line * extent, accent)
    return 255 * blue, 255 * alpha


def main(art):
    red, green = finish(np.random.default_rng(250046))
    blue, alpha = marks()
    # Pack independently so A=0 preserves tint, roughness and line data.
    pixels = np.empty((SIZE, SIZE, 4), dtype=np.uint8)
    for index, field in enumerate((red, green, blue, alpha)):
        pixels[:, :, index] = np.clip(np.rint(field), 0, 255)
    Image.fromarray(pixels).save(Path(art) / FILE, compress_level=6)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.research/mk1-exterior/art')
