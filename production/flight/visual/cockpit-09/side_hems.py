"""V82 side bindings. The turned edges and overlap are visual estimates in mm."""
from math import sin

import upholstery
from forms import Part, Shape


def _crowns(sign, label):
    # Sample the same faceted cloth even when this module builds before the seat.
    sample = Shape('SM_TJ_Bolster_'+label)
    upholstery._bolster(Part(sample, lambda x, y, z: (x, y, z)), sign, label)
    _, size, _, _ = sample.solids[0]
    offset, count, _, _ = sample.solids[1]
    welt = {}
    for x, y, z in sample.vertices[offset:offset+count]:
        if x not in welt or z > welt[x][1]:
            welt[x] = y, z
    # _section has 18 points before the inboard tangent and 17 after the
    # outboard one. Use both tangents and the 13 intervening crown points.
    stride = 18 + 15 + 17
    for start in range(0, size, stride):
        crown = sample.vertices[start+18:start+33]
        if 2781 <= crown[0][0] <= 3126:
            yield crown, welt.get(crown[0][0])


def _lap(crown, welt, sign):
    x, centre, _ = crown[7]
    span = crown[-1][1]-crown[0][1]
    # Round the two cut ends. Pull in with the gather at the lap exit.
    turn = max(0., 1-min(x-2783.7, 3123.5-x)/13)
    width = min(11.4, .47*span)*(1-.17*turn)
    middle = centre + .32*sin(x/24+sign)*width/11.4

    def surface(y):
        u = min(14., max(0., (y-crown[0][1])*14/span))
        i = min(13, int(u))
        return crown[i][2]+(u-i)*(crown[i+1][2]-crown[i][2])

    # Bridge the pinched channel and bury the backing in the pad.
    bridge = (surface(centre-2)+surface(centre+8))*.5
    ring = []
    for t, lift in ((-1, -.46), (-.97, .31), (-.90, 1.02), (-.82, 1.22),
                    (-.74, .87), (-.64, .80), (-.48, .93), (-.30, 1.04),
                    (-.12, 1.08), (.05, 1.14), (.20, 1.24), (.32, 1.38),
                    (.44, 1.29), (.56, 1.10), (.69, .91), (.78, 1.12),
                    (.86, 1.27), (.94, 1.03), (.99, .46), (1, -.46)):
        y = middle+width*t
        z = surface(y)
        if lift > 0:
            z = max(z, bridge-.052*(y-centre-3)**2)
            lift *= 1-.26*turn
            if welt:
                # Follow the buried cord even where it rides up on a gather.
                z = max(z, welt[1]+.26-.16*(y-welt[0])**2-lift)
        ring.append((x, y, z+lift))
    for t in (.55, 0., -.55):
        y = middle+width*t
        ring.append((x, y, surface(y)-1.6))
    return ring


def build(kit):
    for sign, label in ((1, 'L'), (-1, 'R')):
        part = kit.part('SM_TJ_In_SideHem_'+label, lambda x, y, z: (x, sign*y, z))
        rings = [_lap(crown, welt, sign) for crown, welt in _crowns(sign, label)]
        part.rows(rings, 'binding')
        # Two softly contrasting rolled lips share the binding's continuous UVs.
        for row in range(len(rings)-1):
            first = 1+row*len(rings[0])
            for edge in (1, 2, 3, 15, 16, 17):
                part.shape.patches[first+edge] = ('piping', None)
