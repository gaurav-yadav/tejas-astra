"""C11 fixed sill liners. V82 stations in model mm, provisional inner roll."""

from math import dist
from itertools import accumulate


def build(part, side, xyz):
    """Append one closed liner, retaining the original seven points per station."""
    direction = {"L": 1, "R": -1}[side]
    if len(xyz) % 7 or len(xyz) < 14:
        raise ValueError("Expected complete seven-point sill stations")

    # Walk from the inner shoulder over the crown and around both feet, then back
    # up the inner face. Reference the crown so the R foot jog stays local.
    rings = []
    for start in range(0, len(xyz), 7):
        ring = [*xyz[start + 1:start + 7], xyz[start]]
        x, y, z = ring[0]
        for inset, drop in ((0, 10.5), (.24, 9), (.24, 7.8),
                            (.90, 6.6), (1.10, 5.2), (1.10, 2.2)):
            ring.append((x, y - direction * inset, z - drop))
        rings.append(ring)

    # Each finish starts at the corresponding point and runs to the next.
    finishes = (
        "rubber", "rubber", "rubber", "seal", "seal", "charcoal", "rubber",
        "charcoal", "seal", "edge", "rubber", "rubber", "rubber",
    )
    width = len(finishes)
    vertices = [tuple(part.frame(*p)) for ring in rings for p in ring]
    faces, patches, uvs, smooth = [], [], [], []

    def face(indices, kind, coords, soft=False):
        faces.append(indices)
        patches.append((kind, None))
        uvs.append(coords)
        smooth.append(soft)

    # Cut the wrap at the shoulder. Use actual station spacing on both sides.
    lengths = list(accumulate((dist(a[0], b[0]) for a, b in zip(rings, rings[1:])),
                              initial=0.0))
    run = [length / lengths[-1] for length in lengths]
    steps = [sum(dist(r[i], r[(i + 1) % width]) for r in rings) for i in range(width)]
    perimeter = sum(steps)
    wrap = [length / perimeter for length in accumulate(steps, initial=0.0)]
    for station, (v0, v1) in enumerate(zip(run, run[1:])):
        base = station * width
        for i, kind in enumerate(finishes):
            a = base + i
            b = base + (i + 1) % width
            u0, u1 = wrap[i:i + 2]
            face((a, b, b + width, a + width), kind,
                 [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], i != 5)

    # Split the concave ends across the waist. Keep the crown's short
    # bevels out of the long lower fan and project each cap in its YZ plane.
    cap = [(5, 6, 7), (5, 7, 8), (5, 8, 9), (5, 9, 4),
           (4, 9, 10), (4, 10, 11), (4, 11, 12), (4, 12, 0),
           (4, 0, 1), (4, 1, 2), (4, 2, 3)]
    for station, winding in ((0, -1), (len(rings) - 1, 1)):
        ring = rings[station]
        lateral = [direction * p[1] for p in ring]
        height = [p[2] for p in ring]
        left, bottom = min(lateral), min(height)
        uv = [((y - left) / (max(lateral) - left), (z - bottom) / (max(height) - bottom))
              for y, z in zip(lateral, height)]
        for triangle in cap:
            indices = triangle[::winding]
            face(tuple(station * width + i for i in indices), "seal", [uv[i] for i in indices])

    part.shape.append(vertices, faces, patches, uvs, smooth)
