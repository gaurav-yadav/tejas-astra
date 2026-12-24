"""Fixed right shoulder artwork. Aviation Wall 04:37, 04:40, f06701 and V08."""

from math import cos, sin, tau


NAME = "SM_TJ_V1_Shoulder_R"
PAINTS = ("M_TJ_Seal", "M_TJ_ReturnGrey", "M_TJ_GrilleEdge", "M_TJ_GrilleWell")

# Root X, Z, visible width. Register the pair and the converging run against
# the three moving tabs in the closed view. The port shot at 00:46 differs.
MARKS = (
    (2.620, 2.322, .017),
    (2.698, 2.315, .015),
    (3.122, 2.307, .016),
    (3.246, 2.300, .015),
    (3.361, 2.294, .016),
    (3.414, 2.293, .014),
    (3.459, 2.292, .013),
)


def _artwork(sill, body):
    vertices, faces, slots = [], [], []

    def ring(profile, surface, lift):
        first = len(vertices)
        for x, z in profile:
            vertices.append((x, surface(x, z) - lift, z))
        return list(range(first, len(vertices)))

    def face(indices, slot):
        faces.append(tuple(indices))
        slots.append(slot)

    def bridge(inner, outer, slot, flecks=False):
        for i in range(len(inner)):
            material = 3 if flecks and i % 4 == 1 else slot
            face((inner[i-1], inner[i], outer[i], outer[i-1]), material)

    # Counterclockwise in XZ faces starboard. Seat each thin patch into the
    # fixed skin, following its changing slope across the rounded lower edge.
    for x, z, width in MARKS:
        half = width / 2
        flat = half - .002
        outline = [(x + dx, z + dz - .05*dx) for dx, dz in (
            (-flat, -.0034), (flat, -.0034), (half, -.0015), (half, .0015),
            (flat, .0034), (-flat, .0034), (-half, .0015), (-half, -.0015))]
        back = ring(outline, sill, -.0005)
        front = ring(outline, sill, .00038)
        face(reversed(back), 0)
        bridge(back, front, 0)
        face(front, 0)

    # Small pale projection forward of the existing red diamond. Its base
    # follows the skin. The rounded tip leans aft in both 04:37 and V08.
    # Narrow angular intervals pick out the flecks on the flat surround.
    angles = [tau * i/6 + a for i in range(6) for a in (.43, .60, .89, 1.18)]

    def oval(radius, aft=0, rise=0):
        return [(1.516 - aft + radius*cos(a), 2.355 + rise + .84*radius*sin(a))
                for a in angles]

    previous = ring(oval(.040), body, -.001)
    face(reversed(previous), 1)
    for radius, lift, slot in (
        (.040, .0007, 1), (.038, .0021, 1), (.034, .0021, 2),
        (.029, .0021, 2), (.019, .0021, 2), (.017, .004, 1),
    ):
        current = ring(oval(radius), body, lift)
        bridge(previous, current, slot, flecks=radius == .029)
        previous = current

    # Ease out of the inclined base to a rounder end. Keep the light response
    # in the existing grille paint, with no baked highlight or cast shadow.
    centre_y = body(1.516, 2.355)
    for radius, lift, aft, rise, slope in (
        (.016, .014, .003, .002, .68),
        (.015, .026, .010, .004, .31),
        (.012, .034, .016, .005, .12),
        (.007, .038, .018, .005, .00),
    ):
        def surface(x, z):
            return centre_y + slope * (body(x, z) - centre_y)

        current = ring(oval(radius, aft, rise), surface, lift)
        bridge(previous, current, 2)
        previous = current
    face(previous, 2)
    return vertices, faces, slots


def _surface(host, root, graph):
    from mathutils import Vector

    if host.parent != root:
        raise ValueError("Expected fixed H01 surface " + host.name)
    evaluated = host.evaluated_get(graph)
    to_root = root.matrix_world.inverted() @ evaluated.matrix_world
    to_local = to_root.inverted()
    direction = to_local.to_3x3() @ Vector((0, 1, 0))

    def sample(x, z):
        origin = to_local @ Vector((x, -1.2, z))
        hit, point, normal, _ = evaluated.ray_cast(origin, direction)
        if not hit or normal.dot(direction) >= 0:
            raise ValueError(f"Missed starboard face of {host.name} at {x}, {z}")
        return (to_root @ point).y

    return sample


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe:
        raise ValueError("Fit the fixed shoulder at frame 1")
    if NAME in bpy.data.objects or NAME in bpy.data.meshes:
        raise ValueError("Existing shoulder artwork " + NAME)
    root = scene.objects["TJ • Root"]
    graph = bpy.context.evaluated_depsgraph_get()
    sill = _surface(scene.objects["SM_TJ_Sill_R"], root, graph)
    body = _surface(scene.objects["SM_TJ_Body"], root, graph)
    collection = scene.objects["SM_TJ_Oval_R"].users_collection[0]
    materials = [bpy.data.materials[key] for key in PAINTS]
    vertices, faces, slots = _artwork(sill, body)
    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices, [], faces)
    for material in materials:
        mesh.materials.append(material)
    for polygon, slot in zip(mesh.polygons, slots):
        polygon.material_index = slot
    mesh.update()
    if mesh.validate():
        bpy.data.meshes.remove(mesh)
        raise ValueError("Invalid shoulder artwork")
    obj = bpy.data.objects.new(NAME, mesh)
    obj.parent = root
    collection.objects.link(obj)
    return {"object": NAME, "parent": root.name, "faces": len(faces),
            "marks": MARKS, "materials": PAINTS, "projection": [1.516, 2.355],
            "provisional": "Right-side spacing, projection contour and relief from 04:37, 04:40 and V08"}
