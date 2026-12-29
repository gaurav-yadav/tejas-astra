"""V85 fixed boot study. Provisional cloth folds in C12 model mm."""
from math import cos, sin, tau

import folds

NAME = folds.NAME

# C12 valley, direction to crest, relative depth, then drift in columns.
_GATHERS = ((22, -1, 1., 1.1), (50, 1, .76, -.77))
_WIDTH = (5.8, 4.1)  # Half widths at foot and collar, in columns
_EASE = .65


def boot(amount=1.):
    """Blend from exact V84 at zero. Compare .85 and 1 under the same light."""
    if not 0 <= amount <= 1:
        raise ValueError('Boot amount must be between 0 and 1')
    shape = folds.boot()
    if amount == 0:
        return shape
    points = shape.vertices
    n = len(shape.faces[0])
    if n != 64 or len(points) != 17*n or len(folds._PROFILE) != 6:
        raise ValueError('Expected the C12 boot loft')

    # Ease the two tight crosswise bends on the short side. Stagger their
    # centres and keep the intervening gathers at their original heights.
    for ring, centre in ((4, 33), (7, 35)):
        for i in range(centre-15, centre+16):
            k = ring*n + i
            w = amount * _EASE * (1 - ((i-centre)/16)**2)**2
            points[k] = tuple(p + w*((a+b)*.5 - p)
                              for p, a, b in zip(points[k], points[k-n], points[k+n]))

    # Replace just the angular pleat in C12, retaining its waist and drape.
    # One continuous crest and hollow narrow and fade towards the collar.
    # Rings 0–2 and 9–16, including the collar buffer, stay fixed.
    for ring, (_, strength) in enumerate(folds._PROFILE, 3):
        t = (ring-2)/7
        width = (1-t)*_WIDTH[0] + t*_WIDTH[1]
        for valley, direction, depth, drift in _GATHERS:
            for i in range(n):
                d = direction * (i-valley)
                q = (d - 1 - drift*(t-.64)) / width
                roll = (2*q + .08) * max(0., 1-q*q)**3 * (1-.4*t*t)
                delta = amount * strength * depth * (roll - folds._pleat(d))
                if delta:
                    k = ring*n + i
                    x, y, z = points[k]
                    angle = tau*i/n
                    points[k] = (x + 7.5*delta*cos(angle), y + 7.5*delta*sin(angle),
                                 z + 3.8*delta)
    return shape
