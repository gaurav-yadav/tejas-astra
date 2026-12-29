"""V86 side casing trial on a completed C10 upper seat, in model mm.

LA5014 05:37 and LA5015 01:53 show a broken edge and small bright groups
on the port side. Plate outlines, spacing and the mirrored side are estimates.
"""

# In the raked (u, z) plane of shoulder_edges.CASE. The long facing tucks
# behind the short one. The two original heads sit above the sloping joint.
_FACING = ((96, 2369, 6), (139, 2385, 5), (138, 2535, 5), (102, 2546, 5))
_LAP = ((74, 2534, 5), (114, 2512, 5), (141, 2508, 5),
        (141, 2545, 5), (77, 2572, 5))


def _plate(part, corners, profile, finish):
    from shoulder_edges import _contour

    # Keep the ends and midpoint of each C10 corner arc. The first two
    # bands give a dark reveal under the narrow turned edge of the plate.
    arcs = [p for i, p in enumerate(_contour(corners)) if i % 7 in (0, 3, 6)]
    rings = [[(u + (r-cut)*a, z + (r-cut)*b, depth) for u, z, r, a, b in arcs]
             for depth, cut in profile]
    start = len(part.shape.faces) + 1
    part.rows(rings, finish, smooth=False)
    n = len(arcs)
    part.shape.patches[start:start+3*n] = [('gasket', None)]*(2*n) + [('gunmetal', None)]*n
    return profile[-1][0]


def apply(kit):
    """Append closed trim shells once, in place. Return the same UpperSeat."""
    from forms import Part
    from shoulder_edges import _screw

    cases = [kit.parts['SM_TJ_SeatSide_' + side] for side in 'LR']
    if any(case.triangles() != 1734 or len(case.solids) != 7 for case in cases):
        raise ValueError('Expected the two unmodified C10 side casings')

    for case, sign in zip(cases, (1, -1)):
        def frame(u, z, depth, side=sign):
            return 2779.5 + u - (z-2291.5)*116/333, side*depth, z

        # Stay in the recessed land at 238. Even the upper steel caps
        # finish inboard of the original 240 rim. Leave its roll untouched.
        part = Part(case, frame)
        facing = _plate(part, _FACING, (
            (237.6, 0), (238.12, 0), (238.2, 1.3), (238.64, 2)), 'graphite')
        lap = _plate(part, _LAP, (
            (237.8, 0), (238.72, 0), (238.8, 1.1), (239.02, 1.7)), 'oxide')
        _screw(part, 129, 2527, lap, 1)
        for z in (2428, 2405):
            _screw(part, 127, z, facing, 1)
    return kit
