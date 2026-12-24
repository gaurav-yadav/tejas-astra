"""H01-V1 fixed upper-wing paint. Call apply() once on a frame-one branch.

Mk1-fZs1dI_lHNo frames/0104 and detail/f02530 show the pale dotted return.
detail/f18501 and f18506 show a pale spot outboard of the red disc and a
smaller dark spot towards the nose. V03 supports the paired pale spots.
Counts, paint values and mirrored placement are provisional visual choices.
"""

from math import cos, sin, tau


PREFIX = "SM_TJ_V1_SkinWing"
LIFT = 0.00032


def _marks():
    # Follow the existing paint.py break from (-3.834,1.411) to (-.719,1.49).
    # Stop short of the forward end and leave gaps at the crossing seams.
    yield -3.853, 1.239, .0056, 0
    yield -3.833, 1.320, .0056, 0
    for index in range(33):
        if index in (10, 11, 12, 26):
            continue
        x = -3.780 + .084 * index
        y = 1.375 + (x + 3.834) * .079 / 3.115
        yield x, y, .0056, 0

    yield -1.720, 1.978, .026, 1
    yield .280, 1.620, .010, 2


def _outline(x, y, radius):
    count = 16 if radius > .01 else 8
    for i in range(count):
        angle = tau * i / count
        yield x + radius * cos(angle), y + radius * sin(angle)


def _fit(wing, root, sign, graph):
    """Sample evaluated bevels in wing space, constructing faces in root space."""
    from mathutils import Vector

    surface = wing.evaluated_get(graph)
    to_root = root.matrix_world.inverted() @ surface.matrix_world
    to_local = to_root.inverted()
    down = to_local.to_3x3() @ Vector((0, 0, -1))

    def project(x, y):
        origin = to_local @ Vector((x, y, 3.0))
        hit, point, normal, face = surface.ray_cast(origin, down)
        if not hit or face < 0 or normal.dot(down) >= 0:
            raise ValueError(f"Missed upper skin on {wing.name} at {x}, {y}")
        if surface.data.polygons[face].material_index != 0:
            raise ValueError(f"Outside the fixed paint on {wing.name}")
        return to_root @ point

    vertices, faces, slots = [], [], []
    for x, y, radius, slot in _marks():
        center = project(x, sign * y)
        rim = [project(u, v) for u, v in _outline(x, sign * y, radius)]
        # All rims run counterclockwise from above, including starboard.
        # Reject a mark spanning a crease instead of bridging the skin.
        for a, b in zip(rim, rim[1:] + rim[:1]):
            middle = (a + b + center) / 3
            if abs(project(middle.x, middle.y).z - middle.z) > .00005:
                raise ValueError(f"Uneven skin under {wing.name} at {x}, {y}")
        start = len(vertices)
        vertices.extend((p.x, p.y, p.z + LIFT) for p in rim)
        faces.append(tuple(range(start, len(vertices))))
        slots.append(slot)
    return vertices, faces, slots


def _paint(label, rgb):
    import bpy

    mat = bpy.data.materials.new("M_TJ_V1_Skin" + label)
    mat.diffuse_color = (*rgb, 1.0)
    mat.roughness = .49
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = mat.roughness
    return mat


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1:
        raise ValueError("Fit H01-V1 wing paint at frame 1")
    graph = bpy.context.evaluated_depsgraph_get()
    packets = []
    for side, sign in (("L", 1), ("R", -1)):
        wing = scene.objects["SM_TJ_Wing_" + side]
        name = PREFIX + "_" + side
        if bpy.data.objects.get(name) or bpy.data.meshes.get(name):
            raise ValueError(f"Already present: {name}")
        if wing.parent is None or wing.parent.name != "TJ • Root":
            raise ValueError(f"Unexpected H01 parent for {wing.name}")
        packets.append((name, wing, _fit(wing, wing.parent, sign, graph)))

    paints = [
        _paint("Fastener", (.247, .287, .311)),
        _paint("PaleSpot", (.493, .498, .463)),
        _paint("DarkSpot", (.041, .060, .076)),
    ]
    notes = []
    for name, wing, (vertices, faces, slots) in packets:
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices, [], faces)
        for mat in paints:
            mesh.materials.append(mat)
        for polygon, slot in zip(mesh.polygons, slots):
            polygon.material_index = slot
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = wing
        obj.matrix_basis = (wing.parent.matrix_world.inverted() @ wing.matrix_world).inverted()
        wing.users_collection[0].objects.link(obj)
        notes.append({"object": obj.name, "parent": wing.name,
                      "fasteners": slots.count(0), "spots": len(slots) - slots.count(0)})
    return {"wings": notes, "materials": [mat.name for mat in paints],
            "lift_m": LIFT, "provisional": "Mirrored spacing, spot positions and tones"}
