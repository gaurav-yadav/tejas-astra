"""Optional V86 console returns. The folds and rake are provisional art in model mm."""
from math import cos, radians, sin


def apply(kit):
    """Modify the two C14 SidePanel shapes in place, once, after station.build()."""
    from forms import Part

    left, right = (kit.parts['SidePanel_' + side] for side in 'LR')
    if (len(left.solids) != 73 or len(right.solids) != 57
            or [n for _, n, _, _ in left.solids[17:37]] != [48, 48] + [48, 16, 48]*6
            or left.patches[left.solids[19][2] - 1] != ('black', 'group:DISPLAY')
            or right.solids[1][1] != 24):
        raise ValueError('Expected the unmodified C14 left and C15 right cheeks')

    # Pivot the left shoulder, insert and six keys about the C13 toe. Keep the
    # buried skirt ring, LIGHT group and deck fixings in their original places.
    angle = radians(3.5)
    c, s = cos(angle), sin(angle)
    for i in range(left.solids[17][0] + 8, left.solids[37][0]):
        x, y, z = left.vertices[i]
        a, b = x - 3334, z - 2275.7
        left.vertices[i] = (3334 + c*a + s*b, y, 2275.7 - s*a + c*b)

    # Cross-section from the buried heel over a low step and a rolled edge
    # into the shadow against the cheek. Each finish follows the outgoing edge.
    # The first coordinate is a fraction of the available flange width.
    profile = ((-.18, -.32, 'black'), (1., -.32, 'rubber'), (1., .32, 'panel'),
               (.92, .58, 'frame'), (.72, .58, 'black'), (.68, .76, 'black'),
               (.68, 1.24, 'black'), (.81, 1.42, 'frame'), (.85, 1.61, 'frame'),
               (.85, 2.55, 'frame'), (.78, 2.91, 'darkmetal'), (.66, 3.10, 'frame'),
               (.34, 3.10, 'panel'), (.26, 2.86, 'black'), (.26, 2.21, 'black'),
               (-.18, 2.21, 'black'))

    # Sweep from the inboard tip across the two clipped corners, finishing
    # short on the wall side. Each station gives the skirt foot (x, inboard),
    # the full offset to the outer lip (dx, du) and the section scale. The port
    # cheek flares into its plate. The other cheek meets the lower C09 trim.
    port = ((3342.2, 25.17, 0, 4.07, .40),
            (3343.1, 25.35, 0, 4.07, .62),
            (3345.4, 25.80, 0, 4.07, .87),
            (3350.0, 26.70, 0, 4.07, 1.),
            (3364.02, 29.46, 1.08, 4.28, 1.),
            (3367.85, 26.32, 4., 1.90, 1.),
            (3367.85, -26.81, 4., -1.64, 1.),
            (3365.62, -29.08, 1.67, -4., 1.),
            (3356.6, -29.08, 0, -4., 1.),
            (3354.2, -29.08, 0, -4., .67),
            (3353.2, -29.08, 0, -4., .40))
    starboard = ((3338., 33., 0, 2.80, .40),
                 (3339., 33., 0, 2.80, .62),
                 (3341., 33., 0, 2.80, .87),
                 (3345., 33., 0, 2.80, 1.),
                 (3360., 33., 1.16, 2.80, 1.),
                 (3366., 27., 2.80, 1.16, 1.),
                 (3366., -27., 2.80, -1.16, 1.),
                 (3360., -33., 1.16, -2.80, 1.),
                 (3351., -33., 0, -2.80, 1.),
                 (3348.6, -33., 0, -2.80, .67),
                 (3347.6, -33., 0, -2.80, .40))

    for shape, sign, floor, path in ((left, 1, 0., port), (right, -1, -.7, starboard)):
        # Put the section axes first for planar cap UVs. Let C08 handle the
        # reversed winding on the other side and unwrap the sweep by length.
        trim = Part(shape, lambda u, h, x: (x, sign*(227-u), 2272 + .065*(x-3290) + floor + h))
        # Scale width and rise together to keep the tapered facets planar.
        rake = .15 if sign == 1 else 0.
        rings = []
        for x, u, dx, du, taper in path:
            lean = .74 if sign == 1 and u > 0 else 0.
            rings.append([(u + (du*w - lean*h)*taper, h*taper, x + (dx*w - rake*h)*taper)
                          for w, h, _ in profile])
        first = len(shape.faces) + 1
        trim.rows(rings, 'panel', smooth=False)
        shape.patches[first:-1] = [(kind, None) for _, _, kind in profile] * (len(rings)-1)
