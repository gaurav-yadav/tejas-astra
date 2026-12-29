"""V85 right window bank. The rake below the display is provisional."""
from math import atan, cos, sin

import bank


def _height(x):
    return 2272 + (x - 3290)*.065 + 13.2


def build(kit, drop=4.25):
    """Drop the forward shoulder in model mm. Try 4.25 for the key or 15 for its fixing."""
    name = 'SidePanel_R'
    if name in kit.parts or not 0 <= drop <= 15:
        raise ValueError('Repeated right panel or drop outside the study')
    panel = bank.station().parts[name]
    if drop == 0:
        kit.parts[name] = panel
        return
    # C13 lens.front follows the deck. Keep its original faces, caps and UVs.
    if [n for _, n, _, _ in panel.solids[1:8]] != [24, 48, 764, 48, 48, 48, 48]:
        raise ValueError('Review C13 skirt, seal, window plate and four fixings')
    points = panel.vertices
    slope = .44 - drop/56

    # Leave the buried ring and low shoulder fixed. Narrow the chamfer
    # to keep the seal inside the two clipped corners as the rake falls.
    start = panel.solids[1][0]
    for i in range(start + 8, start + 16):
        x, y, z = points[i]
        z -= drop*(x - 3310)/56
        points[i] = x, y, z
        a, b, _ = points[i + 8]
        a += (x - a)*drop/22
        b += (y - b)*drop/22
        points[i + 8] = a, b, z + 1.2 + (a - x)*(slope + .065)

    # Rotate the seal, plate and fasteners together in the C08 deck frame.
    angle = atan(slope) - atan(.44)
    c, s = cos(angle), sin(angle)
    for i in range(panel.solids[2][0], panel.solids[8][0]):
        x, y, z = points[i]
        v = x - 3338
        h = z - _height(x)
        x = 3338 + c*v - s*h
        z = _height(x) - drop/2 + s*v + c*h
        points[i] = x, y, z
    kit.parts[name] = panel
