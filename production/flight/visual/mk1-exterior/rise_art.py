"""V55 port rise. Rebuild the V29 sheet, then retouch the scoop join.

0104 and f02530 guide the broken pairs and lower edge. 0100 locates
the opening. The glint moves across the panels, including on 0296.
The individual centres and rubbed paint are art estimates.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import spine_paint as spine


JOIN = -2.404


def centre(s, x, down, radius, tone):
    """Recoat an existing seat or add a small painted or polished centre."""
    y = -down
    s.ellipse(x, y, radius, radius, (163, 118, 135))
    s.ellipse(x, y, .84 * radius, .84 * radius, (120, 139, 108))
    rough = 83 if tone > 175 else 124
    height = 143 if tone > 175 else 124
    s.ellipse(x, y, .66 * radius, .64 * radius, (tone, rough, height))


def joint(s):
    # Keep the V29 seats on the front and back lips. The short group
    # just forward of the corner is more pronounced than the lower row.
    step = (spine.lower(JOIN) - .058) / 7
    for index, front, back in [
        (1, 157, 131), (2, 186, 151), (3, 144, 188), (4, 132, None),
        (5, 167, None), (6, 147, 138), (7, 128, None),
    ]:
        down = .036 + index * step
        centre(s, JOIN + .0173, down, .0064, front)
        if back is not None:
            centre(s, JOIN - .018, down - .007, .0062, back)

    for x, down, radius, tone in [
        (-2.382, .211, .0078, 185),
        (-2.331, .205, .0068, 126),
        (-2.281, .194, .0063, 154),
        (-2.215, .184, .0052, 139),
        (-2.454, .127, .0047, 155),
        (-2.502, .108, .0052, 144),
        (-2.570, .093, .0068, 196),
        (-2.575, .223, .0053, 151),
        (-2.584, .393, .0051, 143),
        (-2.798, .119, .0070, 187),
        (-2.802, .221, .0043, 159),
        (-2.806, .417, .0049, 148),
    ]:
        centre(s, x, down, radius, tone)


def lower_row(s):
    # Reface selected V29 dots in place on either side of the join.
    # Follow the changing contour index rather than a straight sheet row.
    for x, radius, tone in [
        (-2.8185, .0069, 149), (-2.6696, .0072, 166),
        (-2.6200, .0069, 126), (-2.5206, .0076, 174),
        (-2.4710, .0069, 143), (-2.3280, .0071, 137),
        (-2.2710, .0070, 187), (-2.1570, .0066, 151),
    ]:
        centre(s, x, spine.lower(x) - .029, radius, tone)

    for x, inset, length, width, strength, drift in [
        (-2.354, .013, -.106, .005, 16, -.004),
        (-2.407, .019, -.052, .008, -9, -.002),
        (-2.496, .011, -.082, .004, 12, -.007),
        (-2.690, .012, -.089, .005, 14, -.003),
        (-2.729, .016, -.038, .004, -8, -.003),
    ]:
        s.streak(x, inset - spine.lower(x), length, width, strength, drift)


def bend(s):
    # The section itself supplies most of the turn. Bow the line and
    # both lips together, tapering to zero before the adjoining rows.
    left, top = s.pt(JOIN - .052, -.512)
    right, bottom = s.pt(JOIN + .052, -.065)
    region = (left, top, right, bottom)
    strip = np.asarray(s.img.crop(region))
    distance = abs(np.arange(left, right) - s.pt(JOIN, 0)[0]) / s.p
    down = -(s.y + np.arange(top, bottom) / s.q)
    shift = np.interp(down, [.065, .151, .235, .321, .422, .512],
                      [0, -.004, -.009, -.003, .005, 0])
    fade = np.interp(distance, [.026, .050], [1, 0])
    offset = np.rint(s.p * shift[:, None] * fade).astype(int)
    source = np.arange(right - left) - offset
    curved = strip[np.arange(bottom - top)[:, None], source]
    s.img.paste(Image.fromarray(curved), region)


def artwork(folder):
    s = spine.Sheet(spine.BOUNDS, spine.SIZE, 29271)
    spine.grounds(s)
    spine.transverse(s)
    spine.flanks(s)
    spine.wedge(s)

    # These marks use only fixed coordinates. V29's random stream and
    # the seed used for the final three-channel grain stay intact.
    joint(s)
    lower_row(s)
    s.streak(-2.384, -.212, -.072, .012, 8, -.007)
    s.streak(-2.418, -.271, -.037, .006, -10, .002)
    s.streak(-2.369, -.355, -.064, .009, 6, .004)
    bend(s)
    s.save(folder / 'V55-rise.png', noise=(3.71, 2.15, 1.26), rough=1.23)


if __name__ == '__main__':
    artwork(Path(sys.argv[1]))
