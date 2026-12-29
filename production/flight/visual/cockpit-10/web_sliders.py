"""Shoulder hardware in the V82 web and neck-fold frames, in model mm."""
from math import cos, hypot, pi, sin


def _frame(origin, slope, side, skew=0):
    # x runs down the belt, y across it, z faces out from the cloth.
    a, b, c = origin
    scale = hypot(1, slope)

    def place(x, y, z):
        return (a + (slope*x + z)/scale,
                side*(b + y - skew*x),
                c + (slope*z - x)/scale)

    return place


def _rim(part, centre, width, radius, back, front, finish):
    """Sweep a recessed lip continuously around the opening and outer edge."""
    # Inset from perimeter, height, finish leading to next loop.
    profile = (
        (1, back, 'oxide'), (.28, back+.28, 'gunmetal'),
        (0, back+1, finish), (0, front-1.45, finish),
        (.18, front-.78, 'gunmetal'), (.64, front-.25, 'steel'),
        (1.12, front, finish), (1.68, front, finish),
        (1.98, front-.32, 'oxide'), (2.32, front-.32, 'gunmetal'),
        (2.62, front-.07, finish), (3.88, front-.07, 'gunmetal'),
        (4.48, front-.31, finish), (4.9, front-.84, 'oxide'),
        (5.05, front-1.48, 'oxide'), (5.05, back+.72, 'oxide'),
        (4.42, back, 'oxide'),
    )
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    steps = 4
    count = len(corners)*(steps+1)
    vertices, faces, patches, uv, smooth = [], [], [], [], []
    for level, (inset, z, material) in enumerate(profile):
        for quadrant, (sx, sy) in enumerate(corners):
            for step in range(steps+1):
                angle = (quadrant + step/steps)*pi/2
                x = centre + sx*(20-radius) + (radius-inset)*cos(angle)
                y = sy*(width-radius) + (radius-inset)*sin(angle)
                vertices.append(part.frame(x, y, z))
        row = level*count
        following = (level+1) % len(profile)*count
        for i in range(count):
            j = (i+1) % count
            faces.append((row+i, row+j, following+j, following+i))
            patches.append((material, None))
            uv.append([(0, 0), (1, 0), (1, 1), (0, 1)])
            smooth.append(level not in (10, 16))
    part.shape.append(vertices, faces, patches, uv, smooth)


def _roll(part, x, z, radius, half_span, finish):
    """A worn crown with narrow dark channels just inside the two ends."""
    axis = part.space(lambda u, v, t: (x+u, t, z+v))
    end = [(half_span-4.5, radius), (half_span-3.3, radius-.12),
           (half_span-2.95, radius-.47), (half_span-2.45, radius-.47),
           (half_span-2.1, radius+.05), (half_span-.65, radius+.05),
           (half_span, radius-.55)]
    profile = [(-t, r) for t, r in reversed(end)] + end
    segments = 16
    patches = part.shape.patches
    start = len(patches)+1
    axis.turn(0, 0, profile, 'gunmetal', n=segments)
    for band in range(len(profile)-1):
        distance = abs(band-6)
        for i in range(segments):
            material = finish
            if distance in (3, 4):
                material = 'oxide'
            elif distance == 5:
                material = 'gunmetal'
            elif distance == 6 or (distance == 1 and i in (2, 3, 5)):
                material = 'steel'
            patches[start + band*segments + i] = (material, None)


def build(kit):
    for tag, side, lower_origin in (
        ('L', 1, (2903.087, 109, 2525.641)),
        ('R', -1, (2900.159, 109, 2537.280)),
    ):
        upper = kit.part('SM_TJ_In_WebSlider_'+tag,
                         _frame((2852.889, 126, 2631.971), 1.665, side, .22))
        _rim(upper, .94, 28.8, 7.4, -4.23, 3.77, 'oxide')
        _roll(upper, -8.06, 2.27, 4.3, 25, 'gunmetal')
        _roll(upper, 10.94, 2.26, 4.2, 25, 'steel')
        # Keep the short cloth insert and pale patch within the original window.
        upper.box(3.94, .2, 2.77, 15, 43, 5, 'webbing', r=2, b=.7, n=2)
        upper.box(3.94, -1.8, 5.27, 9, 26, 1.2, 'thread', r=1, b=.22, n=2)
        upper.box(-18.06, .22, -.23, 4, 43, 10, 'gunmetal', r=1, b=.55, n=2)

        lower = kit.part('SM_TJ_In_Adjuster_'+tag, _frame(lower_origin, .25, side))
        _rim(lower, 10.78, 28.5, 6.5, -2.55, 2.65, 'gunmetal')
        lower.box(1.78, 0, 2.12, 9, 48.6, 9, 'oxide', r=2, b=1.25, n=2)
        lower.box(9.77, 0, 3.12, 11, 43, 5, 'webbing', r=1.5, b=.82, n=2)
        _roll(lower, 20.78, 1.15, 3.66, 24.5, 'steel')
        # Existing transverse cloth band above the frame.
        lower.box(-27.22, 0, -.92, 9, 42, 3, 'webedge', r=2, b=.55, n=2)
