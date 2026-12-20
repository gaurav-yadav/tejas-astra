"""Checkpoint 02: shallow outer-main-wheel lip trial for visual-r01 (e78f8b85e).

H and AJ favour a broader pale fraction; NW favours the existing fraction.
The compromise below is a visual estimate. The existing seven marks, wheel
centres, inner faces and moving door groups are inherited.
"""


def apply():
    import bpy
    from math import cos, hypot, sin, tau
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree

    segments = 64
    pale_fraction = 0.60
    inner_overlap = 0.004  # overlap the existing outer hub edge only
    material_name = "M_TJ_V02_MainOuterLip"
    plans = []

    def hold(reason):
        return {"created": [], "hold": reason}

    def slots(obj):
        return tuple(slot.material.name if slot.material else None
                     for slot in obj.material_slots)

    if bpy.data.materials.get(material_name) is not None:
        return hold("Trial material already exists")
    paint = bpy.data.materials.get("M_TJ_Hub")
    if (paint is None or paint.node_tree is None
            or any(node.type == 'TEX_IMAGE' for node in paint.node_tree.nodes)):
        return hold("Expected untextured parent rim paint")

    # Plan both sides before allocating any new Blender data. The wheel
    # controls have their origins on the wheel centres and local Y is axial.
    for side, outward, collection_name in (
        ("L", 1, "07  |  Main gear • left"),
        ("R", -1, "08  |  Main gear • right"),
    ):
        name = f"SM_TJ_V02_MainOuterLip_{side}"
        mesh_name = f"TJ • V02 Main outer lip_{side}"
        if bpy.data.objects.get(name) or bpy.data.meshes.get(mesh_name):
            return hold(f"Trial name already exists: {name}")
        wheel = bpy.data.objects.get(f"CTRL_TJ_MainWheel_{side}")
        hub = bpy.data.objects.get(f"SM_TJ_Main_{side}Hub")
        tyre = bpy.data.objects.get(f"SM_TJ_Main_{side}Tyre")
        rim = bpy.data.objects.get(f"SM_TJ_MainRim_{side}")
        collection = bpy.data.collections.get(collection_name)
        if any(item is None for item in (wheel, hub, tyre, rim, collection)):
            return hold(f"{side}: missing named parent objects or collection")
        if (wheel.type != 'EMPTY' or wheel.parent is None
                or wheel.parent.name != f"CTRL_TJ_MainSupport_{side}"
                or hub.type != 'MESH' or tyre.type != 'MESH' or rim.type != 'CURVE'
                or any(part.parent != wheel for part in (hub, tyre, rim))
                or collection not in hub.users_collection
                or collection not in tyre.users_collection
                or hub.data.name != f"Main_{side}Hub"
                or tyre.data.name != f"TJ • Main tread_{side}"
                or len(hub.data.vertices) != 256 or len(hub.data.polygons) != 194
                or len(tyre.data.vertices) != 1216 or len(tyre.data.polygons) != 1216
                or slots(hub) != ("M_TJ_V01_MainDisc",)
                or slots(tyre) != ("M_TJ_Tyre", "M_TJ_ContactBand")
                or slots(rim) != ("M_TJ_Hub",)
                or hub.modifiers or tyre.modifiers):
            return hold(f"{side}: parent wheel structure differs from inventory")

        # Seat the pale surface against these two existing meshes, using
        # read-only triangle queries in wheel-local space at integration.
        wheel_inverse = wheel.matrix_world.inverted()
        meshes = []
        for part in (hub, tyre):
            transform = wheel_inverse @ part.matrix_world
            points = [transform @ vertex.co for vertex in part.data.vertices]
            faces = [tuple(poly.vertices) for poly in part.data.polygons]
            meshes.append((points, BVHTree.FromPolygons(points, faces)))
        hub_points, tyre_points = (item[0] for item in meshes)
        hub_radius = max(hypot(p.x, p.z) for p in hub_points)
        tyre_radius = max(hypot(p.x, p.z) for p in tyre_points)
        hub_outer = max(outward * p.y for p in hub_points)
        tyre_outer = max(outward * p.y for p in tyre_points)
        # These are inventory-based art-model radii and extents, not real
        # component dimensions. Reject a displaced or rescaled parent wheel.
        if (abs(hub_radius - 0.188815) > 0.002
                or abs(tyre_radius - 0.347594) > 0.002
                or abs(hub_outer - 0.12533) > 0.002
                or abs(tyre_outer - 0.116046) > 0.002):
            return hold(f"{side}: wheel-local extents differ from parent")

        inner = hub_radius - inner_overlap
        outer = pale_fraction * tyre_radius
        # R01's painted marks occupy radii up to roughly 0.202 tyre
        # diameters. Leave the existing mark ring and narrow line intact.
        if inner <= 0.25 * (2 * tyre_radius) or outer <= inner:
            return hold(f"{side}: insufficient annular margin")
        direction = Vector((0, -outward, 0))
        angles = [tau * i / segments for i in range(segments)]
        bands = [(0.00, 0.0008), (0.18, 0.00192),
                 (0.49, 0.0020), (0.85, 0.0017),
                 (1.00, 0.0008)]
        front = []
        support_depths = []
        for fraction, clearance in bands:
            radius = inner + (outer - inner) * fraction
            surface = []
            for angle in angles:
                origin = Vector((radius * cos(angle), outward * 0.4, radius * sin(angle)))
                hits = [tree.ray_cast(origin, direction, 0.8)[0] for _, tree in meshes]
                depths = [outward * hit.y for hit in hits if hit is not None]
                if not depths:
                    return hold(f"{side}: unsupported lip sample at radius {radius:.4f}")
                surface.append(max(depths))
            support_depths.extend(surface)
            front.append((radius, max(surface) + clearance))
        if max(depth for _, depth in front) > hub_outer + 0.003:
            return hold(f"{side}: lip would project beyond the intended shallow band")

        # Closed, low-relief annulus with a buried back face. Existing tyre
        # and hub stay independent; the shallow overlap seats the trial.
        backing = min(support_depths) - 0.0015
        profile = [(inner, backing), *front, (outer, backing)]
        vertices = [(radius * cos(angle), outward * depth, radius * sin(angle))
                    for radius, depth in profile for angle in angles]
        faces = []
        for ring in range(len(profile)):
            for index in range(segments):
                next_index = (index + 1) % segments
                inner_ring = ring * segments
                outer_ring = ((ring + 1) % len(profile)) * segments
                quad = (inner_ring + index, inner_ring + next_index,
                        outer_ring + next_index, outer_ring + index)
                faces.append(quad if outward > 0 else quad[::-1])
        plans.append((name, mesh_name, wheel, collection, vertices, faces,
                      inner, outer, tyre_radius))

    # Copy the existing quiet rim paint for the trial's new mesh only.
    material = paint.copy()
    material.name = material_name
    created = []
    for name, mesh_name, wheel, collection, vertices, faces, inner, outer, radius in plans:
        mesh = bpy.data.meshes.new(mesh_name)
        mesh.from_pydata(vertices, [], faces)
        mesh.materials.append(material)
        for polygon in mesh.polygons:
            polygon.use_smooth = polygon.index < len(faces) - segments
        mesh.update()
        lip = bpy.data.objects.new(name, mesh)
        collection.objects.link(lip)
        lip.parent = wheel
        lip.matrix_parent_inverse = Matrix.Identity(4)
        lip.matrix_basis = Matrix.Identity(4)
        created.append({
            "object": lip.name,
            "parent": wheel.name,
            "mesh": mesh.name,
            "inner_radius": round(inner, 6),
            "outer_radius": round(outer, 6),
            "pale_diameter_fraction": round(outer / radius, 3),
            "faces": len(mesh.polygons),
        })

    return {"created": created, "material": material.name}
