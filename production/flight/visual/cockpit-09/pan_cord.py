"""C09 pan loop. Provisional art contours in V81 root space, mm."""
from math import cos, sin, tau

import numpy as np


SIDES = 20

# Cubic spans from +Y to -Y. The crown leans a little toward -Y and
# the two shoulders take up the bend at different heights.
SPANS = (
    ((3144, 13.3, 2269), (3144, 13.3, 2278), (3149, 29, 2282), (3153, 29, 2291)),
    ((3153, 29, 2291), (3157, 29, 2300), (3162, 15, 2318), (3161, -3, 2317)),
    ((3161, -3, 2317), (3160, -21, 2316), (3157, -30, 2300), (3153, -30, 2290)),
    ((3153, -30, 2290), (3149, -30, 2280), (3144, -13.3, 2278), (3144, -13.3, 2269)),
)


def cord():
    rings = []
    for span, controls in enumerate(SPANS):
        a, b, c, d = np.array(controls, dtype=float)
        for step in range(16 + int(span == len(SPANS) - 1)):
            t = step / 16
            s = 1 - t
            centre = s**3*a + 3*s*s*t*b + 3*s*t*t*c + t**3*d
            tangent = s*s*(b-a) + 2*s*t*(c-b) + t*t*(d-c)
            tangent /= np.linalg.norm(tangent)
            # Project +X into the section plane to keep the seam behind the cord.
            across = np.cross(tangent, (1, 0, 0))
            across /= np.linalg.norm(across)
            back = np.cross(across, tangent)
            phase = tau * (span + t) / len(SPANS)
            radius = 4.39 + .09*sin(3*phase) - .06*cos(5*phase)
            ring = []
            for i in range(SIDES):
                angle = tau*i/SIDES
                depth = 4.06 + .13*sin(2*phase + .4)
                ring.append(tuple(centre + depth*cos(angle)*back + radius*sin(angle)*across))
            rings.append(ring)
    return rings


def root(side):
    # Each finish shares its last section with the next one.
    profile = (
        (2262.64, 6.45), (2263.65, 6.84), (2264.1, 6.96),
        (2264.65, 6.92), (2265.08, 6.58), (2265.2, 6.06),
        (2265.5, 5.98), (2266.25, 5.87), (2266.45, 5.68),
        (2266.55, 5.56), (2267.7, 5.27), (2268.12, 4.98), (2268.42, 4.45),
    )
    return [[(3144 + r*cos(tau*i/SIDES),
              side*(13.3 + r*sin(tau*i/SIDES)), z)
             for i in range(SIDES)] for z, r in profile]


def build(kit):
    part = kit.part('SM_TJ_In_PanLoop')
    part.box(3143, 0, 2258.69, 23.6, 42, 9.38, 'oxide', r=8, b=1.55, n=6)
    part.shape.patches[-1] = ('graphite', None)

    cloth = cord()
    rings = root(1) + cloth + root(-1)[::-1]
    shape = part.shape
    first = len(shape.faces) + 1
    part.rows(rings, 'gasket')
    # Preserve rows()' arc-length coordinates, resetting V at finish changes.
    trim = [(5, ('gasket', None)), (3, ('steel', 'slot')), (5, ('black', None))]
    runs = trim + [(len(cloth)-1, ('binding', 'braid'))] + trim[::-1]
    for count, patch in runs:
        end = first + count*SIDES
        start_v = min(v for _, v in shape.uvs[first])
        end_v = max(v for _, v in shape.uvs[end-1])
        for face in range(first, end):
            shape.patches[face] = patch
            shape.uvs[face] = [(u, (v-start_v)/(end_v-start_v)) for u, v in shape.uvs[face]]
        first = end
