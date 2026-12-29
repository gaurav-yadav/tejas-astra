"""C12 fixed gaiter. Fold placement is provisional artwork in model mm."""
from math import cos, sin, tau

from forms import Part, Shape
import gaiter

NAME = 'SM_TJ_In_Boot'

# Inward waist (mm) and fold strength from the foot towards the collar.
_PROFILE = ((.05, .21), (.25, .51), (.65, .85),
            (1.20, 1.), (1.35, .79), (.60, .41))


def _pleat(d):
    """One narrow ridge two columns from the bottom of a broader valley."""
    ridge = max(0., 1 - abs(d - 2) / 2.5)
    valley = max(0., 1 - abs(d) / 3.25)
    return ridge - .8 * valley


def boot(amount=1.):
    """Blend from the original C09 boot at zero to the folded study at one."""
    if not 0 <= amount <= 1:
        raise ValueError('Boot amount must be between 0 and 1')
    shape = Shape(NAME)
    gaiter._boot(Part(shape, lambda x, y, z: (x, y, z)))
    n = 64
    if (shape.solids != [(0, 17*n, 0, 16*n + 2)] or
            shape.patches[1] != ('rubber', 'fold')):
        raise ValueError('Expected the C09 boot loft')
    if amount == 0:
        return shape

    # Work directly on the original vertices, retaining every UV and face.
    # Leave ring 9 intact as a buffer below the collar contact on rings 10 to 16.
    for i in range(n):
        angle = tau * i / n
        u, v = cos(angle), sin(angle)
        low, high = shape.vertices[2*n + i], shape.vertices[9*n + i]

        # Draw the rounded gathers taut near the creases. The smaller return
        # is offset around the opposite side and folds in the other direction.
        pleat = _pleat(22 - i) + .76 * _pleat(i - 50)
        left = max(0., 1 - ((i - 21) / 9)**2)**2
        right = max(0., 1 - ((i - 51) / 8)**2)**2
        tension = amount * .85 * (left + right)
        for ring, (waist, strength) in enumerate(_PROFILE, 3):
            k = ring*n + i
            t = (ring - 2) / 7
            x, y, z = (p + tension * (a + (b - a)*t - p)
                       for p, a, b in zip(shape.vertices[k], low, high))
            fold = amount * strength * pleat
            radial = 7.5 * fold - amount * waist * (1 + .3*v)
            shape.vertices[k] = (x + u*radial, y + v*radial, z + 3.8*fold)
    return shape
