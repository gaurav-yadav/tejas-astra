"""Optional visual tank shell, authored as an X-axis surface of revolution.

All dimensions are editable visual estimates in the project's model units.
The shell is centred on Y=0; the coordinator supplies left/right instances.
"""

from math import cos, pi, sin


def build(api):
    # Axial profile samples: x, lateral radius, vertical radius, centre height.
    # The short ends stay rounded; the aft section rises gently while tapering.
    # Coordinator's second pass after comparing both taxi end masks. The
    # broad forward shoulder continues much closer to the nose in 05/06/08.
    profile = [
        (-3.360, .014, .014, .066),
        (-3.348, .065, .062, .064),
        (-3.296, .109, .101, .056),
        (-3.172, .161, .149, .046),
        (-2.935, .237, .221, .028),
        (-2.576, .303, .286, .013),
        (-2.111, .339, .323, .004),
        (-1.635, .353, .343, .000),
        (-1.190, .359, .350, .000),
        (-.350,  .360, .352, .000),
        ( .420,  .357, .351, .000),
        ( 1.060, .346, .340, .000),
        ( 1.436, .317, .312, .002),
        ( 1.667, .269, .264, .004),
        ( 1.812, .220, .215, .006),
        ( 1.882, .183, .179, .007),
        ( 1.945, .131, .128, .009),
        ( 1.980, .073, .071, .010),
        ( 1.990, .010, .010, .010),
    ]

    angular_steps = 40
    axial_steps_per_span = 3
    verts = []
    ring_x = []

    # Catmull-Rom interpolation keeps the silhouette smooth while retaining
    # the broad middle and gently changing end tapers from the control profile.
    def sample(a, b, c, d, t):
        return 0.5 * (
            (2.0 * b)
            + (-a + c) * t
            + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t
            + (-a + 3.0 * b - 3.0 * c + d) * t * t * t
        )

    rings = []
    for span in range(len(profile) - 1):
        p0 = profile[max(0, span - 1)]
        p1 = profile[span]
        p2 = profile[span + 1]
        p3 = profile[min(len(profile) - 1, span + 2)]
        for step in range(axial_steps_per_span):
            t = step / axial_steps_per_span
            values = [sample(p0[i], p1[i], p2[i], p3[i], t) for i in range(4)]
            x, ry, rz, zc = values
            ry = max(0.008, ry)
            rz = max(0.008, rz)
            ring = []
            for angle_index in range(angular_steps):
                angle = 2.0 * pi * angle_index / angular_steps
                ring.append(len(verts))
                verts.append((x, ry * cos(angle), zc + rz * sin(angle)))
            rings.append(ring)
            ring_x.append(x)

    # Include the final profile ring exactly.
    x, ry, rz, zc = profile[-1]
    ring = []
    for angle_index in range(angular_steps):
        angle = 2.0 * pi * angle_index / angular_steps
        ring.append(len(verts))
        verts.append((x, ry * cos(angle), zc + rz * sin(angle)))
    rings.append(ring)
    ring_x.append(x)

    # Choose three well-spaced, narrow seam lines on the artist shell.
    seams = []
    for x0 in (-2.11, -.35, .42):
        index = min(range(len(ring_x)), key=lambda i:abs(ring_x[i]-x0))
        seams.append(index)
    for k in sorted(seams,reverse=True):
        for direction in (1,-1):
            adjacent = k+direction
            radius = .006/abs(ring_x[k]-ring_x[adjacent])
            row=[]
            for a,b in zip(rings[k],rings[adjacent]):
                row.append(len(verts))
                verts.append(tuple(v+(w-v)*radius for v,w in zip(verts[a],verts[b])))
            insert=k+int(direction>0)
            rings.insert(insert,row)
            ring_x.insert(insert,ring_x[k]+direction*.006)
    faces = []
    face_materials = []
    for ring_index in range(len(rings) - 1):
        x_mid = 0.5 * (ring_x[ring_index] + ring_x[ring_index + 1])
        if x_mid > 1.882:
            mat = "TankCap"
        elif any(abs(x_mid-x)<.005 for x in (-2.111,-.35,.42)):
            mat = "TankJoin"
        else:
            mat = "TankGrey"
        for angle_index in range(angular_steps):
            nxt = (angle_index + 1) % angular_steps
            faces.append((rings[ring_index][angle_index],
                          rings[ring_index][nxt],
                          rings[ring_index + 1][nxt],
                          rings[ring_index + 1][angle_index]))
            face_materials.append(mat)

    # Small polygonal closures avoid open ends while keeping their visible
    # outline rounded rather than presenting broad flat end plates.
    faces.append(tuple(reversed(rings[0])))
    face_materials.append("TankJoin")
    faces.append(tuple(rings[-1]))
    face_materials.append("TankCap")

    mats = ["TankGrey","TankCap","TankJoin"]
    api.mesh("TankShell",verts,faces,mats,smooth=True,
             indices=[mats.index(a) for a in face_materials])
