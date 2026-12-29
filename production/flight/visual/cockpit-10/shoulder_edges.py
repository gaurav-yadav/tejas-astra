"""C10 shoulder surrounds. Provisional profiles in the V82 seat rake, model mm."""
from math import atan2, cos, sin, tau


# Counterclockwise in the side view. Each corner carries its own fillet radius.
CASE = (
    (31, 2292, 17), (161, 2292, 18), (159, 2586, 21),
    (134, 2623, 24), (60, 2611, 20),
)
INSERT = (
    (99, 2464, 12), (108, 2373, 10), (159, 2417, 11),
    (157, 2579, 12), (108, 2586, 13),
)


def _contour(corners):
    """Concentric corner arcs keep the width of the reveal around the crown."""
    arcs = []
    for i, (u, z, radius) in enumerate(corners):
        start = corners[i-1][:2]
        end = corners[(i+1) % len(corners)][:2]
        before = atan2(z-start[1], u-start[0]) - tau/4
        after = atan2(end[1]-z, end[0]-u) - tau/4
        sweep = (after-before) % tau
        length = radius / cos(sweep/2)
        center_u = u - length*cos(before+sweep/2)
        center_z = z - length*sin(before+sweep/2)
        for j in range(7):
            angle = before + sweep*j/6
            arcs.append((center_u, center_z, radius, cos(angle), sin(angle)))
    return arcs


def _shell(part, corners, sections, flat, shadow):
    # Sections run from the inboard cap to the outboard cap. Split shading
    # across the flat lands so the broad faces stay quiet in grazing light.
    arcs = _contour(corners)
    rings = [[(u+(r-cut)*a, z+(r-cut)*b, depth) for u,z,r,a,b in arcs]
             for depth,cut in sections]
    first = len(part.shape.faces) + 1
    part.rows(rings, 'graphite')
    for index in flat:
        start = first + index*len(arcs)
        part.shape.smooth[start:start+len(arcs)] = [False]*len(arcs)
    for index in shadow:
        start = first + index*len(arcs)
        part.shape.patches[start:start+len(arcs)] = [('gasket', None)]*len(arcs)


def _screw(part, u, z, depth, direction):
    # Dark seat under a low, turned rim. Both overlap their support.
    def local(x, y, height):
        return u+x, z+y, depth+direction*height

    head = part.space(local)
    head.turn(0, 0, [(-0.55, 3.9), (0.1, 3.9), (0.3, 3.6)], 'black', n=12)
    head.turn(0, 0, [(0.05, 2.95), (0.48, 2.95), (0.85, 2.5)],
              'steel', n=12, tile='slot')


def build(kit):
    for tag, sign in (('L', 1), ('R', -1)):
        def frame(u, z, depth, side=sign):
            return 2779.5 + u - (z-2291.5)*116/333, side*depth, z

        case = kit.part('SM_TJ_SeatSide_'+tag, frame)
        _shell(case, CASE, [
            (186, 9), (186.6, 6), (188.6, 3.1), (191.5, 1),
            (195, 0), (220, 0), (221, 0.4), (221.6, 1.35),
            (223, 1.35), (223.7, 0.4), (225, 0), (232, 0),
            (235.5, 0.8), (238.2, 3), (240, 6.5), (240, 11),
            (239.6, 12), (238.2, 13.2), (238, 14.3),
        ], flat=(14,), shadow=(6, 7, 8, 16))
        for u, z in ((79, 2582), (131, 2558)):
            _screw(case, u, z, 238, 1)

        # Orient the front head across the sloping face, clear of the web.
        def front(across, height, relief):
            return 161 - (height-2292)*2/294 + relief, height, across

        _screw(case.space(front), 206, 2556, 0, 1)

        panel = kit.part('SM_TJ_In_TrimPanel_'+tag, frame)
        _shell(panel, INSERT, [
            (166.4, 8), (166, 7), (164.4, 5.8), (164, 5.1),
            (164, 3.6), (164.5, 1.8), (165.8, 0.5), (167.5, 0),
            (185, 0), (187.5, 1), (189, 3),
        ], flat=(3,), shadow=(1,))
