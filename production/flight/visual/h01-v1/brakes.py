"""H01-V1 paired rear brake well artwork. Coordinator calls apply() at frame 1.

Mk1-fZs1dI_lHNo detail f05346/7 and frames 0667/8 show a pale side,
round shadow and a fine stroke below the diagonal. Their depth and the
mirrored treatment are provisional. See f04308 and f20162 for scale.
"""
from math import atan2, cos, dist, sin, tau

# Linear base colour, roughness, metallic. Keep the pale side below the
# brightest satin glints and let the raised panel cast its own shadow.
FINISHES = {
    "Side": ((.365, .424, .423), .56, .08),
    "Lip": ((.215, .264, .269), .44, .25),
    "Recess": ((.009, .015, .020), .74, .04),
    "Dot": ((.086, .104, .107), .60, .09),
    "Bed": ((.086, .112, .122), .63, .13),
    "Step": ((.138, .167, .176), .55, .19),
    "Shade": ((.050, .068, .078), .68, .08),
    "Line": ((.032, .042, .048), .48, .26),
    "Satin": ((.46, .47, .445), .30, .67),
    "Joint": ((.145, .164, .168), .36, .61),
    "Highlight": ((.58, .589, .558), .29, .57),
    "Inset": ((.078, .102, .112), .51, .17),
}

# Existing H01 material slots, shared across the two sides.
ACCENTS = {
    "Diagonal": {"Glint": "Satin", "Rail": "Joint", "Paint": "Highlight", "Pin": "Satin"},
    "Return": {"Glint": "Satin", "Rail": "Inset"},
    "Lining": {"Glint": "Satin", "Pin": "Highlight", "Paint": "Lip",
               "Rail": "Step", "Well": "Bed", "Inner": "Step", "Deep": "Shade"},
}


def _wall():
    """Fixed liner in the H01 left axis basis. Seat ends on Body quad 1775."""
    # Lower and upper boundaries of the r10 wall from geo1, forward to aft.
    low = ((-.226369, .314953, -.160049), (-.239959, .684088, -.182794))
    high = ((-.265118, .318798, -.083931), (-.276835, .688609, -.105896))

    def point(u, v, relief):
        result = []
        for i in range(3):
            a = low[0][i] + u * (low[1][i] - low[0][i])
            b = high[0][i] + u * (high[1][i] - high[0][i])
            result.append(a + v * (b - a))
        result[0] += relief
        return tuple(result)

    # The perimeter and shadow share topology. Spread samples along the long
    # edges so the dark centre stays round beside the existing bright stroke.
    outline = []
    stations = [.006, .25, .40, .48, .53, .56, .59, .615, .64,
                .665, .69, .72, .75, .80, .87, .994]
    outline.extend((u, .10) for u in stations)
    outline.extend((1., v) for v in (.36, .64))
    outline.extend((u, .90) for u in reversed(stations))
    outline.extend((0., v) for v in (.64, .36))

    vertices = [point(.5, .5, .002)]
    faces = []

    def dotted_face(corners):
        # f05347: small dark marks near the high edge. Partition the face
        # itself so there are no loose pieces or overlapping surface marks.
        a, b, c, d = (vertices[k] for k in corners)
        edge = dist(a, b)
        depth = dist(a, d) * .5 + dist(b, c) * .5
        start = len(vertices)
        for i in range(8):
            angle = (i - 3) * tau / 8
            u = .50 + .0028 * cos(angle) / edge
            v = (.0043 + .0027 * sin(angle)) / depth
            vertices.append(tuple((1 - v) * ((1 - u) * x + u * y) +
                                  v * ((1 - u) * w + u * z)
                                  for x, y, z, w in zip(a, b, c, d)))
        for i in range(4):
            j = 2 * i
            left, right = corners[i], corners[(i + 1) % 4]
            mid = start + j + 1
            faces.append(((left, right, mid), "Side"))
            faces.append(((left, mid, start + j), "Side"))
            faces.append(((right, start + (j + 2) % 8, mid), "Side"))
        for i in range(1, 7):
            faces.append(((start, start + i, start + i + 1), "Dot"))

    previous = None

    def band(loop, finish, dotted=False):
        nonlocal previous
        first = len(vertices)
        vertices.extend(loop)
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            if first == 1:
                faces.append(((0, first + j, first + i), finish))
            else:
                corners = (previous + i, previous + j, first + j, first + i)
                if dotted and i in (18, 19, 20, 21, 22, 27, 28, 29, 30, 31, 32):
                    dotted_face(corners)
                else:
                    faces.append((corners, finish))
        previous = first

    # Rest on both end edges. The centre of the original quad is warped,
    # so relieve the back for either triangulation of the old surface.
    band([point(u, v, .001 if v in (.10, .90) else 0) for u, v in outline], "Inset")
    band([point(u, v, .005) for u, v in outline], "Lip")
    band([point(.5 + (u - .5) * .99, .5 + (v - .5) * .95, .007)
          for u, v in outline], "Side")

    for radius, relief, tone in [(.029, .007, "Side"), (.026, .005, "Lip"),
                                 (.025, .0035, "Recess")]:
        ring = []
        for u, v in outline:
            angle = atan2((v - .50) * .085, (u - .64) * .37)
            ring.append(point(.64 + radius * cos(angle) / .37,
                              .50 + radius * sin(angle) / .085, relief))
        band(ring, tone, dotted=tone == "Side")
    centre = len(vertices)
    vertices.append(point(.64, .50, .0035))
    for i in range(len(outline)):
        faces.append(((centre - len(outline) + i,
                       centre - len(outline) + (i + 1) % len(outline), centre), "Recess"))
    return vertices, faces


def _stroke():
    """A single bent dark line seated on the two exposed lining steps."""
    vertices, faces = [], []
    sections = [
        (.113, .394, -.116, .0045),
        (.113, .401, -.108, .0045),
        (.111, .420, -.105, .0036),
        (.085, .546, -.113, .0036),
        (.087, .587, -.118, .0036),
        (.099, .616, -.127, .0045),
        (.099, .622, -.138, .0045),
    ]
    count = 8
    for row, (x, y, z, radius) in enumerate(sections):
        for i in range(count):
            angle = tau * i / count
            if row in (0, len(sections) - 1):
                direction = 1 if row == 0 else -1
                offset = (cos(angle), sin(angle) * direction, 0)
            else:
                offset = (cos(angle), 0, -sin(angle))
            vertices.append(tuple(a + radius * b for a, b in zip((x, y, z), offset)))
        if row:
            start = (row - 1) * count
            tone = "Joint" if row in (1, len(sections) - 1) else "Line"
            for i in range(count):
                a = start + i
                b = start + (i + 1) % count
                faces.append(((a, b, b + count, a + count), tone))
    # Leave the rim seated but lift the centres off the two existing flats.
    for row in (0, len(sections) - 1):
        x, y, z, _ = sections[row]
        centre = len(vertices)
        vertices.append((x, y, z + .001))
        for i in range(count):
            a = row * count + i
            b = row * count + (i + 1) % count
            faces.append(((centre, a, b) if row else (centre, b, a), "Joint"))
    return vertices, faces


def _finish(label):
    import bpy

    rgb, rough, metal = FINISHES[label]
    material = bpy.data.materials.new("M_TJ_V1_Brake" + label)
    material.use_nodes = True
    shader = next(node for node in material.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')
    material.diffuse_color = (*rgb, 1)
    material.roughness = rough
    material.metallic = metal
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    return material


def _smooth_diagonal(mesh):
    """H01 has five disjoint twelve-sided runs. Keep every cap flat."""
    rims = [set(face.vertices) for face in mesh.polygons if len(face.vertices) == 12]
    lateral = []
    for face in mesh.polygons:
        if len(face.vertices) != 4:
            continue
        ends = [rim for rim in rims if len(rim.intersection(face.vertices)) == 2]
        if len(ends) == 2 and ends[0].isdisjoint(ends[1]):
            lateral.append(face)
    if len(rims) != 10 or len(lateral) != 60:
        return 0
    for face in lateral:
        face.use_smooth = True
    mesh.update()
    return len(lateral)


def _attach(name, geometry, axis, lining, root, materials, mirror):
    import bpy
    from mathutils import Vector

    vertices, faces = geometry
    # Both mirrored designs are expressed in the left fixed reference basis.
    left = bpy.context.scene.objects["REF_TJ_AirBrakeAxis_L"]
    root_inverse = root.matrix_world.inverted()
    left_to_root = root_inverse @ left.matrix_world
    to_parent = (root_inverse @ axis.matrix_world).inverted()
    points = [left_to_root @ Vector(v) for v in vertices]
    for point in points:
        point.y *= mirror
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([to_parent @ p for p in points], [],
                     [indices if mirror > 0 else indices[::-1] for indices, _ in faces])
    labels = list(dict.fromkeys(label for _, label in faces))
    for label in labels:
        mesh.materials.append(materials[label])
    for polygon, (_, label) in zip(mesh.polygons, faces):
        polygon.material_index = labels.index(label)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    lining.users_collection[0].objects.link(obj)
    obj.parent = axis
    return obj.name


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe != 0:
        raise ValueError("Apply the H01 well study at frame 1")
    objects = scene.objects
    root = objects["TJ • Root"]
    assignments = []
    diagonals = []
    additions = []
    for side, mirror in (("L", 1), ("R", -1)):
        axis = objects["REF_TJ_AirBrakeAxis_" + side]
        lining = objects["SM_TJ_AirBrakeLining_" + side]
        diagonals.append(objects["SM_TJ_AirBrakeDiagonal_" + side])
        for part, accents in ACCENTS.items():
            obj = objects["SM_TJ_AirBrake" + part + "_" + side]
            slots = {slot.material.name: slot for slot in obj.material_slots}
            for source, label in accents.items():
                original = "M_TJ_Study_Brake" + source
                assignments.append((obj.name, slots[original], original, label))
        for suffix, geometry in (("Side", _wall()), ("Line", _stroke())):
            name = "SM_TJ_V1_Brake" + suffix + "_" + side
            if name in bpy.data.objects or name in bpy.data.meshes:
                raise ValueError("Existing brake artwork: " + name)
            additions.append((name, geometry, axis, lining, mirror))

    if any(mat.name.startswith("M_TJ_V1_Brake") for mat in bpy.data.materials):
        raise ValueError("Existing V1 brake palette")
    materials = {label: _finish(label) for label in FINISHES}
    created = []
    for name, geometry, axis, lining, mirror in additions:
        created.append(_attach(name, geometry, axis, lining, root, materials, mirror))
    changes = []
    for name, slot, original, label in assignments:
        slot.link = 'OBJECT'
        slot.material = materials[label]
        changes.append([name, original, materials[label].name])
    smooth = {obj.name: _smooth_diagonal(obj.data) for obj in diagonals if obj.data.users == 1}
    return {"objects": created, "materials": [m.name for m in materials.values()],
            "assignments": changes,
            "references": ["f05346", "f05347", "f04308", "0667", "0668", "f16040", "f20162", "f20180"],
            "smooth_lateral_faces": smooth,
            "provisional": "Mirrored wall relief, dot spacing and line path. Check both sides in rollout."}
