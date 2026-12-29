"""C09 loose lap ends. Provisional pan silhouettes in aircraft-root art mm."""

from math import cos, sin, tau


def _keeper(part):
    # Sink the back into the incoming roll. The narrow glints follow the
    # rounded sides of the keeper without adding separate trim objects.
    levels = [(-6, 2.1), (-5.7, 1.25), (-5, .55), (-4, 0),
              (3.4, 0), (4.4, .45), (4.75, 1.05), (5, 2.1)]
    rows = []
    for t, inset in levels:
        row = []
        for j, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(6):
                angle = tau * (j + i / 5) / 4
                radius = 2.65 - inset
                row.append((sx * 18.6 + radius * cos(angle),
                            t,
                            sz * 1.05 + radius * sin(angle)))
        rows.append(row)
    part.rows(rows, 'gunmetal')
    start = part.shape.solids[-1][2] + 1
    for band in (1, 5):
        for i in range(24):
            part.shape.patches[start + band * 24 + i] = ('steel', None)


def _round_end(part):
    # The low neck disappears under the broad dark rim.
    part.box(0, 5, .1, 26, 9, 5.6, 'graphite', r=3, b=.85)
    profile = [(-3.8, 19), (-3.55, 20.4), (-2.8, 21.45), (-1.7, 22),
               (.8, 22.25), (3.4, 22.25), (4.3, 22), (4.95, 21.45),
               (5.3, 20.7), (5.4, 19.65), (5.44, 17.85), (5.45, 17),
               (5.2, 16.65), (5.15, 16.25), (5.45, 15.85), (5.74, 15.1)]
    count = 64
    part.turn(0, 25, profile, 'black', n=count, tile='round')
    # Viewed from above, +X points forward and -Y is the reader's right.
    top = part.shape.faces[-1]
    part.shape.uvs[-1] = [(.5-(part.shape.vertices[k][1]-13)/30.2,
                           .5+(part.shape.vertices[k][0]-3103)/30.2) for k in top]
    first = part.shape.solids[-1][2] + 1
    # Keep the dark rolled lip separate from the printed disc.
    for level, mat in enumerate(('rubber', 'rubber', 'rubber', 'black',
                                 'black', 'black', 'gunmetal', 'graphite',
                                 'black', 'black', 'black', 'gasket',
                                 'gasket', 'graphite', 'graphite')):
        for i in range(count):
            part.shape.patches[first + level * count + i] = (mat, None)


def _open_end(part):
    # One closed ribbon around a rounded opening. Follow the rolled section
    # from the outer wall over the face, down the inside and under the tab.
    section = [(0, -.8), (0, .8), (.18, 1.24), (.65, 1.5),
               (1.2, 1.62), (4.8, 1.62), (5.35, 1.5), (5.82, 1.24),
               (6, .8), (6, -.8), (5.65, -1.4), (5, -1.62),
               (1, -1.62), (.35, -1.4)]
    rings = []
    for corner, (u, t) in enumerate(((9, 31), (-9, 31), (-9, 8), (9, 8))):
        for step in range(9):
            angle = tau * (corner + step / 8) / 4
            rings.append([(u + (8 - inset) * cos(angle),
                           t + (8 - inset) * sin(angle), z)
                          for inset, z in section])
    vertices = [part.frame(*point) for ring in rings for point in ring]
    faces, patches, uvs = [], [], []
    n, m = len(rings), len(section)
    for i in range(n):
        a, b = i * m, (i + 1) % n * m
        for j in range(m):
            k = (j + 1) % m
            faces.append((a + j, b + j, b + k, a + k))
            patches.append(('steel' if j == 2 else 'gunmetal', None))
            uvs.append([(i / n, j / m), ((i + 1) / n, j / m),
                        ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)])
    part.shape.append(vertices, faces, patches, uvs, [True] * len(faces))
    part.box(0, -11, .55, 40, 5, 2.4, 'binding', r=1.9, b=.65)


def build(kit):
    left = kit.part('SM_TJ_In_LapTab_L', lambda u, t, z: (
        3088 + .8*u + .6*t, 33 + .6*u - .8*t, 2263.5 + z))
    right = kit.part('SM_TJ_In_LapTab_R', lambda u, t, z: (
        3086 + .28*u + .96*t, -111 + .96*u - .28*t, 2264.2 + z))
    _keeper(left)
    _round_end(left)
    _keeper(right)
    _open_end(right)
