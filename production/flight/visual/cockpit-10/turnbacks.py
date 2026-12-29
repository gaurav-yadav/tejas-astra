"""Provisional folded cloth at the V82 lap ends, in model mm."""
from math import dist

from forms import Part
import lap_hardware


def _fold(part, centre, width, profile, fabric, bow, tilt=0):
    # Sweep a rounded nose across the strap. Roll the outer yarns down into
    # the binding and let the middle of the crease lead the edges slightly.
    lanes = (-1, -.986, -.954, -.91, -.83, -.55, 0, .55, .83, .91, .954, .986, 1)
    rings = []
    for lane in lanes:
        edge = max(0, (abs(lane)-.954)/.046)
        crown = bow*(1-lane*lane) + tilt*lane
        ring = []
        for t, z in profile:
            ring.append((centre + width*lane, t - .36*edge,
                         z + crown - .31*edge))
        rings.append(ring)

    # Keep the atlas lockstitch at the margins. Only sample a short length
    # of the existing weave across the curl, with the seam on the underside.
    shape = part.shape
    start = len(shape.faces) + 1
    part.rows(rings, 'webedge')
    length = 0.
    for i, point in enumerate(profile):
        following = profile[(i+1) % len(profile)]
        v = .62 + length/165
        length += dist(point, following)
        end = .62 + length/165
        for j, (left, right) in enumerate(zip(lanes, lanes[1:])):
            index = start + j*len(profile) + i
            if abs(left+right) <= 1.94:
                shape.patches[index] = ('webbing', fabric)
                a, b = (left+1)/2, (right+1)/2
                shape.uvs[index] = [(a, v), (a, end), (b, end), (b, v)]


def build(kit):
    lap_hardware.build(kit)
    # Reuse the two C09 keeper frames. Negative t runs back up the cloth.
    left = Part(kit.parts['SM_TJ_In_LapTab_L'], lambda u, t, z: (
        3088 + .8*u + .6*t, 33 + .6*u - .8*t, 2263.5 + z))
    right = Part(kit.parts['SM_TJ_In_LapTab_R'], lambda u, t, z: (
        3086 + .28*u + .96*t, -111 + .96*u - .28*t, 2264.2 + z))

    # The olive band is offset over the left web. Curl its cut face down
    # behind the metal, keeping the far corner clear of the round end.
    _fold(left, 8, 14.84, [
        (-8.1, 5.3), (-8.1, 7.3), (-6.1, 7.25), (-5.2, 6.99),
        (-4.40, 6.42), (-3.86, 5.65), (-3.68, 4.86), (-3.73, 3.88),
        (-4.10, 2.90), (-4.78, 2.54), (-5.63, 2.68), (-6.66, 3.85),
    ], 'lap:L', .21)

    # On the right the olive end sits farther back, over the dark binding.
    _fold(right, -.02, 14.84, [
        (-12, 3.3), (-12, 5.1), (-10.45, 5.49), (-9.38, 5.54),
        (-8.28, 5.36), (-7.3, 4.98), (-6.49, 4.38), (-5.59, 3.6),
        (-4.97, 2.84), (-4.83, 2.22), (-5.57, 1.75), (-7.2, 1.61),
        (-8.45, 1.97), (-10.7, 2.62),
    ], 'lap:R', .22)

    # Let the broader grey layer swell just before the keeper. The right
    # ridge starts beyond the existing transverse binding.
    _fold(left, 0, 19.85, [
        (-14, -.55), (-14, .14), (-10, 1.64), (-8.25, 2.2),
        (-7.3, 2.37), (-6.61, 2.33), (-6.12, 2.1), (-5.76, 1.55),
        (-5.64, .82), (-6, .18),
    ], 'web:L', .27, -.18)
    _fold(right, 0, 19.85, [
        (-8.8, .04), (-8.8, .47), (-8.18, .98), (-7.44, 1.4),
        (-6.8, 1.55), (-6.31, 1.49), (-5.95, 1.26), (-5.72, .73),
        (-5.7, .24), (-6.15, -.04),
    ], 'web:R', .27, -.24)
