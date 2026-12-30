"""V90 right arch trial, in local artist mm. The caller supplies the bend.

LIMA 03:05.5, 03:07.5 and 03:18 show one narrow break with a wider foot.
The profile, finish and position relative to the old heads are provisional.
"""


def _loft(part, rings, *bands):
    """Keep the ends and returns dark. Colour only selected longitudinal faces."""
    first = len(part.shape.patches) + 1  # skip the starting cap
    part.rows(rings, 'graphite', smooth=False)
    for side, paint in bands:
        for row in range(len(rings) - 1):
            part.shape.patches[first + row * len(rings[0]) + side] = (paint, None)


def _field(part, start, stations, end):
    # A shallow fall across the painted face leaves a narrow satin inner edge.
    def ring(x, cut=0):
        lo, hi = -8.1 + cut, 5.25 - .45 * cut
        # Cut the ends on the same sloping plane as the broad middle.
        inner = 1.58 - .045 * (lo + 1.55)
        outer = 1.58 - .045 * (hi - .82)
        return [(x, y, z) for y, z in (
            (lo, -1.25), (hi, -1.25), (hi, outer - .58), (hi - .82, outer),
            (lo + 1.55, inner), (lo + .65, inner - .14), (lo, inner - .90))]

    rings = [ring(*start), *(ring(x) for x in stations), ring(*end)]
    _loft(part, rings, (3, 'ash'), (4, 'metal'))


def _shoulder(part, xs):
    def ring(x, drop):
        return [(x, y, z) for y, z in (
            (6.25, -1.30), (9.45, -1.30), (9.45, 1.70 - drop),
            (8.55, 2.45 - drop), (7.00, 2.45 - drop), (6.25, 1.80 - drop))]

    _loft(part, [ring(x, .72 if x in (xs[0], xs[-1]) else 0) for x in xs])


def apply(part):
    """Append the lining between the centre and right mirrors only."""
    # The dark shoulder continues over the exposed head at x = 95.88.
    # Keep the second field back from it and leave both rims of the liner bare.
    _shoulder(part, (2.6, 6.8, 27.88, 44.88, 61.88, 79.8, 82.05))
    _shoulder(part, (87.25, 89.5, 95.88, 112.88, 129.88, 149.1, 152.7))
    _field(part, (3.8, 2.1), (8.8, 27.88, 44.88, 61.88, 78.3), (81.15, 1.05))
    _field(part, (103.8, 1.95), (108.4, 129.88, 147.3), (151.8, 3.75))

    # One transverse rib. Let its crown spread and turn down at the inner edge.
    def rib(y, half, height):
        return [(84.55 + dx, y, z) for dx, z in (
            (-half, -1.35), (half, -1.35), (half, height - .8),
            (half - .7, height), (.7 - half, height), (-half, height - .8))]

    _loft(part, [rib(-9.1, 3.65, 2.08), rib(-7.7, 2.92, 3.32),
                 rib(-5.8, 2.02, 4.26), rib(-3.9, 1.81, 4.55),
                 rib(6.9, 1.61, 4.18), rib(9.05, 1.52, 2.60)],
          (2, 'ash'), (3, 'metal'), (4, 'ash'))
