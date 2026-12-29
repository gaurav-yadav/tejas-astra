"""C19 B • short pale steps below the two outer display corners.

DDR 2019, Udayblr 2016 and panel-oblique support the break and round head.
The extents, rake and concealed seats are provisional art in V86 model mm.
"""
from math import atan, cos, pi, sin


def _cover(face):
    # A narrow, recessed dark edge beneath a rolled pale face. Larger radii
    # at the two corners nearest the deck. Keep both cap UVs in the face plane.
    # Height, inset, shift towards the deck and outgoing swatch. The shadow
    # line broadens at the foot while the upper edge stays close to the face.
    profile = ((-2.00, .54, .00, 'panel'), (-1.50, .20, .31, 'black'),
               (-1.30, .09, .48, 'black'), (-1.14, .04, .55, 'black'),
               (-1.02, .05, .53, 'panel'), (-.91, .11, .37, 'panel'),
               (-.83, .18, .16, 'black'), (-.74, .20, .04, 'black'),
               (-.62, .18, .00, 'paint'), (-.48, .06, .00, 'paint'),
               (-.32, .00, .00, 'paint'), (-.10, .10, .00, 'paint'),
               (0., .35, .00, 'paint'))
    rings = []
    for height, inset, shift, _ in profile:
        ring = []
        for j, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            radius = 1.35 if sy > 0 else 2.05
            for k in range(4):
                angle = (j + k/3)*pi/2
                ring.append((sx*(10.60-radius) + (radius-inset)*cos(angle),
                             sy*(6.35-radius) + (radius-inset)*sin(angle)-shift, height))
        rings.append(ring)
    shape = face.shape
    start = len(shape.faces)
    face.rows(rings, 'paint')
    shape.patches[start] = ('panel', None)
    for level, (_, _, _, swatch) in enumerate(profile[:-1]):
        first = start + 1 + level*len(rings[0])
        shape.patches[first:first+len(rings[0])] = [(swatch, None)]*len(rings[0])


def apply(controls):
    """Append only to the fixed C08 SidePanel shapes after cabin_parts.parts()."""
    from forms import Part

    panels = [controls.parts['SidePanel_' + side] for side in 'LR']
    # A separate study may already have appended its own shells.
    for panel, index in zip(panels, (73, 57)):
        sizes = [row[1] for row in panel.solids[index:]]
        if sizes[:1] != [176] or any(sizes[i:i+5] == [64, 64, 208, 64, 80]
                                   for i in range(1, len(sizes)-4)):
            raise ValueError('Expected V86 returns without corner steps')
    angle = atan(.21)
    c, s = cos(angle), sin(angle)
    for panel, sign in zip(panels, (1, -1)):
        # The seat enters the existing Sidebox beyond the rounded ConsoleReturn.
        # The foot follows the deck rake and stops clear of the V86 lip.
        base = Part(panel, lambda u, x, h: (x, sign*u, 2278.54 + .21*(x-3377.9) + h))
        base.box(246.20, 3386.25, -6.40, 18.90, 12.50, 12.80, 'frame', 1.55, .42, 3)
        foot = Part(panel, lambda u, x, h: (x, sign*u, 2278.99 + .065*(x-3377.9) + h))
        foot.box(244.95, 3378.15, -.52, 24.90, 9.50, 1.04, 'paint', 1.65, .29, 3,
                 tile='enamel')
        # Keep the inboard edge outside the lower rocker even in the obliques.
        face = Part(panel, lambda u, v, h: (3384.60 + c*v - s*h, sign*(246.15+u),
                                           2281.59 + s*v + c*h))
        _cover(face)
        face.turn(1.45, .55, [(-.29, 2.40), (.04, 2.43), (.24, 2.24), (.28, 2.05)],
                  'darkmetal', n=16)
        face.turn(1.45, .55, [(.14, 1.77), (.36, 1.86), (.66, 1.78),
                              (.86, 1.58), (.94, 1.32)], 'steel', n=16, tile='slot')
