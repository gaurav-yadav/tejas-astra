"""V85 cushion front. Provisional root-space art mm on the C12 pan."""
from math import sqrt

import nose_pad
from upholstery import _ease

NAME = nose_pad.NAME


def pad(shorten=23., rounding=1.):
    """Upper lip setback in mm and roll blend. Compare (14, .65) and (23, 1)."""
    if not (0 <= shorten <= 23 and 0 <= rounding <= 1):
        raise ValueError('Outside the cushion study')
    shape = nose_pad.pad()
    points = shape.vertices
    n = len(shape.faces[-1])
    start = len(points) - 8*n
    # Keep the stitch landing, loop and all earlier rows, including their UVs.
    anchor, _, height = points[start + n//2]
    front, _, base = points[-n]
    top = points[-n//2][2]
    if n != 88 or anchor != 3179 or front != 3221:
        raise ValueError('Expected the C12 front roll')

    drop = 14.
    end_height = top - base - drop*rounding
    for first in range(start+n, len(points), n):
        x, _, crown = points[first + n//2]
        t = (x-anchor)/(front-anchor)
        # A deeper quarter ellipse at the centre. Let the shoulders lead
        # slightly, fading the bow out at both ends of the roll.
        target = top-drop + (height-top+drop)*sqrt(1-t*t)
        for i in range(first, first+n):
            _, y, z = points[i]
            blend = rounding*_ease((z-base)/64)
            bow = .5*shorten*t*(1-t)*blend*_ease(abs(y)/165)
            z += blend*(target-crown) + bow*t*(1+t)
            # Rake the flat end as one plane. Leave more cloth below to
            # meet both heel trays without moving the underside vertically.
            rise = (z-base)/end_height
            points[i] = (x-shorten*t*(.6+.4*rise)+bow, y, z)
    return shape
