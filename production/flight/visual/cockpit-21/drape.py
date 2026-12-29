"""C21 pressed gaiter. Provisional cloth shapes in V85 model mm."""
from math import exp, hypot

import supple

NAME = supple.NAME

# Pressure across the free rings, running from the foot to the collar.
_PRESS = (.10, .37, .72, 1., .63, .24)


def _draw(i, ring):
    """Unequal shoulders give each diagonal a long face and a short return."""
    t = ring - 6

    def fold(centre, width, bias):
        d = (i - centre + 32) % 64 - 32
        if d < 0:
            width *= bias
        return exp(-.5 * (d / width)**2)

    # The long front panel turns in beside the old left crest. On the back
    # cut across the bulge itself and let the last fold cross the UV seam.
    return (4.40 * fold(17.4 - 1.7*t, 1.80 - .07*t, 1.45)
            + 4.40 * fold(25.95 - 1.2*t, 1.68 - .14*t, 1.02)
            + 2.82 * fold(47 + .87*t, 1.50 - .10*t, 1.45)
            + 5.00 * fold(54.35 - 2.1*t, 1.70 - .19*t, 1.12)
            + 3.85 * fold(1.9 + 1.47*t, 2.40 - .16*t, .66))


def _settle(points, i):
    """Press down the raised elbows between the two fixed ends of one strip."""
    span, least, most = [], [], []
    for step, (a, b) in enumerate(zip(points, points[1:])):
        run = hypot(b[0] - a[0], b[1] - a[1])
        rise = b[2] - a[2]
        # Wide steps can take more of the fold. Preserve a little extra
        # height where the cloth rolls off the foot at rings 2–4.
        minimum = max(1., .69*rise - .07*run**2/rise)
        if step < 2:
            minimum = max(minimum, min(.9*rise, (.66, .34)[step]*run))
        span.append(run)
        least.append(minimum)
        most.append(1.45*rise + .25*run)

    z = [p[2] for p in points]
    for j, weight in enumerate(_PRESS, 1):
        z[j] -= weight * _draw(i, j + 2)

    # Carry a deep tuck into its neighbours before limiting it at each end.
    for j in range(2, 7):
        z[j] = min(z[j], z[j-1] + most[j-1])
    for j in range(5, 0, -1):
        z[j] = min(z[j], z[j+1] - least[j])

    def fit():
        for j in range(1, 7):
            z[j] = max(z[j], z[j-1] + least[j-1])
        for j in range(6, 0, -1):
            z[j] = max(z[j], z[j+1] - most[j])

    fit()
    for _ in range(3):
        # Follow the actual horizontal spacing of the V85 rings. Only press
        # proud points down towards the chord, leaving the hollows in place.
        old = z.copy()
        for j in range(1, 7):
            t = span[j-1] / (span[j-1] + span[j])
            chord = old[j-1] + t*(old[j+1] - old[j-1])
            z[j] += .82 * min(0., chord - old[j])
        fit()
    return [p[2] - h for p, h in zip(points, z)]


def boot(amount=1.):
    """Blend linearly from an untouched V85 boot without moving its footprint."""
    if not 0 <= amount <= 1:
        raise ValueError('Boot amount must be between 0 and 1')
    shape = supple.boot()
    if amount == 0:
        return shape
    if shape.solids != [(0, 17*64, 0, 16*64 + 2)] or len(shape.faces[0]) != 64:
        raise ValueError('Expected the V85 gaiter loft')

    points = shape.vertices
    drops = [_settle(points[2*64+i:10*64:64], i) for i in range(64)]
    # Ease the change across each return, wrapping continuously at column 0.
    for i in range(64):
        for j in range(1, 7):
            depth = (drops[i-1][j] + 6*drops[i][j] + drops[(i+1) % 64][j]) / 8
            k = (j + 2)*64 + i
            x, y, z = points[k]
            points[k] = (x, y, z - amount*depth)
    return shape
