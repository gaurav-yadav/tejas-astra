"""C21 vacant seat study. Provisional pilot-left fold and dark backing, art mm.

Append two closed shells to the C10 left end. The existing C09 lap edge,
grey web, keeper, face and original turnbacks keep their geometry and UVs.
"""
from math import dist, exp, hypot


def _frame(u, t, z):
    # Same local coordinates as lap_hardware and turnbacks.
    return 3088 + .8*u + .6*t, 33 + .6*u - .8*t, 2263.5 + z


def _fold(shape):
    # Paired outer and inner curves through the returning ply. The tail
    # rolls over the rise of the olive band, dips at a transverse crease,
    # then turns down into the original curl just behind the keeper.
    profile = (
        (-50.8, 9.12, -50.5, 8.12), (-50.25, 10.4, -50, 7.85),
        (-48.95, 11.0, -49, 7.54), (-46.8, 10.86, -47, 6.78),
        (-44.75, 9.72, -44.4, 5.77), (-42.65, 9.98, -42.4, 5.08),
        (-39.7, 9.58, -39.6, 4.24), (-35.6, 9.1, -35.6, 3.92),
        (-30, 9.35, -30, 4.57), (-24.6, 10.63, -24.6, 5.31),
        (-19.5, 12.49, -19.5, 6.17), (-15.3, 14.12, -15.4, 7.49),
        (-12.3, 14.58, -12.4, 8.18), (-9.53, 14.37, -10.1, 8.29),
        (-7.1, 13.47, -8.15, 8.08), (-4.96, 11.96, -6.9, 7.45),
        (-3.15, 9.87, -5.9, 6.55), (-2.12, 7.82, -5.12, 5.36),
        (-1.78, 6.16, -4.7, 4.41), (-1.81, 4.74, -4.47, 3.64),
        (-2.24, 3.53, -4.16, 3.03), (-2.93, 2.97, -3.65, 2.79),
    )
    # Fraction of half width, then depth at each surface. A shallow
    # channel sits just inside each round selvage, following the C09 stitch.
    half = ((0, 0, 1), (.42, .012, 1), (.74, .03, 1), (.87, .068, 1),
            (.928, .01, .97), (.977, .12, .87), (1, .35, .68))
    lanes = [(-a, b, c) for a, b, c in half[:0:-1]] + list(half)
    n = len(lanes)
    vertices, faces, patches, uvs = [], [], [], []
    length = [0.]
    for j, (t, z, back, bed) in enumerate(profile):
        if j:
            length.append(length[-1] + dist(profile[j-1][:2], (t, z)))
        tail = min(1., max(0., (-t-35)/15))
        arch = exp(-((t+21)/12)**2)
        lip = max(0., 1-(z-3)/11) if j >= 12 else 0.
        centre = 8.55 + 1.38*tail + 1.85*arch - 1.32*lip
        width = 14.5 - .88*lip
        for a, top, bottom in lanes:
            # The far corner falls away with the original drape. Toward
            # the nose, let the near edge uncurl first and expose a narrow
            # shadow. The centre stays pressed into the layer below.
            skew = 1.65*tail*a - (.34 + .57*lip)*a*a
            twist = -tail*(1.63*a + .77*a*a)
            lift = arch*(.96*a*a - 1.38*a)
            for depth in (top, bottom):
                vertices.append(_frame(
                    centre + width*a, t + (back-t)*depth + skew,
                    z + (bed-z)*depth + twist + lift))

    def quad(indices, paint, coords):
        faces.append(indices)
        patches.append(paint)
        uvs.append(coords)

    # Split the turned end caps along the warp. Keep UVs inside the C09
    # cores even on the little rounded flanks and the underside.
    binding = ('binding', None)
    for i, (a, _, _) in enumerate(lanes[:-1]):
        b = lanes[i+1][0]
        u, v = .5+.48*a, .5+.48*b
        for j in range(len(profile)-1):
            k = 2*(j*n+i)
            h = k+2*n
            lo, hi = (.34+s/210 for s in length[j:j+2])
            fabric = ('webbing', 'lap:L') if max(abs(a), abs(b)) < 1 else binding
            quad((k, k+2, h+2, h), fabric, [(u, lo), (v, lo), (v, hi), (u, hi)])
            quad((k+1, h+1, h+3, k+3), binding, [(u, lo), (u, hi), (v, hi), (v, lo)])
        k = 2*i
        h = k+2*n*(len(profile)-1)
        quad((k, k+1, k+3, k+2), binding, [(u, .44), (u, .51), (v, .51), (v, .44)])
        quad((h, h+2, h+3, h+1), binding, [(u, .44), (v, .44), (v, .51), (u, .51)])
    for j in range(len(profile)-1):
        k = 2*j*n
        h = k+2*n
        lo, hi = (.13+s/86 for s in length[j:j+2])
        quad((k, h, h+1, k+1), ('webedge', None),
             [(.41, lo), (.41, hi), (.5, hi), (.5, lo)])
        quad((h-2, h-1, h+2*n-1, h+2*n-2), ('webedge', None),
             [(.41, lo), (.5, lo), (.5, hi), (.41, hi)])
    shape.append(vertices, faces, patches, uvs, [True]*len(faces))


def _backing(shape):
    # A short dark taper between the keeper and the round face. Broader
    # through the shoulders, then lost under the rim on the loop side.
    side = ((14, -2.8), (15.8, -2.4), (17.2, -1.2), (17.94, .65),
            (18.48, 3.9), (19.5, 7.1), (21.49, 11), (23.45, 15.5),
            (24.65, 20.2), (24.95, 24.4), (24.32, 28.8), (22.69, 33),
            (20.12, 36.9), (16.62, 40.1), (12.4, 42.22), (7.1, 43.4))
    outline = list(side) + [(-u, t) for u, t in reversed(side)]
    # Inset successive bevels along the outline normals. The low sole
    # sinks slightly into the cushion. The dark upper plane slopes away
    # from the bar, leaving the complete rolled disc and its artwork clear.
    levels = ((1.46, 0), (.63, .038), (.13, .108), (0, .21),
              (0, .76), (.16, .875), (.58, .956), (1.29, 1))
    bands = ('gasket', 'gasket', 'rubber', 'black', 'rubber', 'graphite', 'black')
    n = len(outline)
    vertices, faces, patches, uvs = [], [], [], []
    for inset, fraction in levels:
        for i, (x, y) in enumerate(outline):
            a, b = outline[i-1]
            c, d = outline[(i+1) % n]
            scale = inset/hypot(c-a, d-b)
            u, t = x-(d-b)*scale, y+(c-a)*scale
            base = -6.59 + .012*u + .005*t
            top = 3.37 - .074*t
            vertices.append(_frame(u, t, base + (top-base)*fraction))
    for j, colour in enumerate(bands):
        for i in range(n):
            a, b = n*j+i, n*j+(i+1) % n
            faces.append((a, b, b+n, a+n))
            patches.append((colour, None))
            u, v = (.05+.9*k/n for k in (i, i+1))
            p, q = (.26+.46*h[1] for h in levels[j:j+2])
            uvs.append([(u, p), (v, p), (v, q), (u, q)])
    smooth = [True]*len(faces)
    for offset, step in ((0, -1), (n*(len(levels)-1), 1)):
        for i in range(n//2-1):
            indices = (i, i+1, n-2-i, n-1-i)[::step]
            faces.append(tuple(offset+k for k in indices))
            patches.append(('black', None))
            uvs.append([(.5+outline[k][0]/55, .1+outline[k][1]/52) for k in indices])
            smooth.append(False)
    shape.append(vertices, faces, patches, uvs, smooth)


def apply(kit):
    shape = kit.parts['SM_TJ_In_LapTab_L']
    _fold(shape)
    _backing(shape)
