"""H01 closed-pose authoring. Satin outer rim faces and right-side accents."""

from math import cos, pi, sin


def _outer_faces(polygons):
    # In the r12 sweep, section corners 4 and 5 bound the broad painted face
    # on either side. Exclude the sloping top lip and the lower bevel.
    expected = {(i, i+1, i+11, i+12) for i in range(4, 231, 11)}
    indices = []
    for polygon in polygons:
        corners = tuple(sorted(polygon.vertices))
        if corners in expected and polygon.material_index == 0:
            indices.append(polygon.index)
            expected.remove(corners)
    if expected:
        raise ValueError("Expected the H01 painted outer rim faces")
    return indices


def _satin(source, name):
    # Keep the inherited pigment variation and grain. The moving reflection
    # on the upper lip already supplies the bright line seen in V08.
    paint = source.copy()
    paint.name = name
    nodes = paint.node_tree.nodes
    pigment = nodes["Color"].outputs[0]
    tint = tuple(c * .86 for c in pigment.default_value[:3])
    pigment.default_value = (*tint, pigment.default_value[3])
    paint.diffuse_color = pigment.default_value
    roughness = nodes["Map Range"].inputs
    roughness["To Min"].default_value = .47
    roughness["To Max"].default_value = .55
    paint.roughness = .51
    nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .31
    return paint


def _accents(rows):
    """Rows are the outer top and bottom corners of successive rim sections."""
    vertices, faces, slots = [], [], []

    def face(indices, slot=1):
        faces.append(tuple(indices))
        slots.append(slot)

    def mark(x, outline, inset=None):
        # Each footprint stays inside one flat-sided strip, clear of its bevel.
        (a, low_a), (b, low_b) = next(
            (left, right) for left, right in zip(rows, rows[1:])
            if left[0][0] > x > right[0][0]
        )

        def ring(points, relief):
            start = len(vertices)
            for dx, height in points:
                u = x + dx
                t = (u - a[0]) / (b[0] - a[0])
                z = low_a[2] + t * (low_b[2] - low_a[2]) + height
                depth = a[2] + t * (b[2] - a[2]) - z
                if min(a[0] - u, u - b[0], height, depth) < .003:
                    raise ValueError("Sill mark outside the H01 flat")
                y = a[1] + t * (b[1] - a[1])
                vertices.append((u, y - relief, z))
            return list(range(start, len(vertices)))

        # Counterclockwise in X,Z looks outboard on the right. Sink the back
        # into the paint, with a very shallow sloping perimeter at the front.
        back = ring(outline, -.001)
        front = ring([(dx * .94, h) for dx, h in outline], .00085)
        face(reversed(back))
        for i in range(len(back)):
            face((back[i-1], back[i], front[i], front[i-1]))
        if inset is None:
            face(front, 3)
            return
        centre = ring(inset, .0012)
        for i in range(len(front)):
            face((front[i-1], front[i], centre[i], centre[i-1]), 2 if i == 3 else 1)
        face(centre, 0)

    # V08 and f06701, aft to forward. Provisional artwork relative to the
    # visible ends of the sill. Do not transfer the moving patches of shade.
    for x, height in ((2.357, .043), (2.789, .041), (3.348, .032)):
        mark(x, [(-.007, .0035), (.007, .0035), (.009, height), (-.008, height)],
             [(-.004, .0045), (.004, .0045), (.005, height-.010), (-.005, height-.010)])

    # Small isolated flecks on the upper trim, distinct from the lower skin row.
    for x, height in ((2.414, .060), (2.458, .065), (3.411, .030)):
        mark(x, [(.0038*cos(i*pi/4), height + .003*sin(i*pi/4)) for i in range(8)])
    return vertices, faces, slots


def apply():
    import bpy
    from mathutils import Matrix

    scene = bpy.context.scene
    if scene.frame_current != 1 or scene.frame_subframe != 0:
        raise ValueError("Apply sill trim at frame 1")
    root = scene.objects["TJ • Root"]
    rim = scene.objects["SM_TJ_CapRim_R"]
    name = "SM_TJ_V1_SillBreaks_R"
    if name in bpy.data.objects or name in bpy.data.meshes:
        raise ValueError("Sill trim already present")
    paint_name = "M_TJ_V1_SillSatin"
    if paint_name in bpy.data.materials:
        raise ValueError("Sill satin already present")
    source = bpy.data.materials["M_TJ_V03_FramePaint"]
    targets = {}
    for host in (rim, scene.objects["SM_TJ_CapRim_L"]):
        if (host.parent != scene.objects["CTRL_TJ_Canopy"] or host.data.users != 1
                or len(host.data.vertices) != 242 or host.material_slots[0].material != source):
            raise ValueError("Expected single-user H01 moving rim " + host.name)
        targets[host.name] = _outer_faces(host.data.polygons)
    to_root = root.matrix_world.inverted() @ rim.matrix_world
    rows = [(to_root @ rim.data.vertices[i].co, to_root @ rim.data.vertices[i+1].co)
            for i in range(4, 242, 11)]
    vertices, faces, slots = _accents(rows)
    materials = [slot.material for slot in rim.material_slots]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    for material in materials:
        mesh.materials.append(material)
    for polygon, slot in zip(mesh.polygons, slots):
        polygon.material_index = slot
    mesh.update()
    if mesh.validate():
        bpy.data.meshes.remove(mesh)
        raise ValueError("Invalid sill trim")
    uv = mesh.uv_layers.new(name="Trim")
    for polygon in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(polygon.normal[i]))
        for index in polygon.loop_indices:
            point = vertices[mesh.loops[index].vertex_index]
            uv.data[index].uv = (point[(axis+1) % 3], point[(axis+2) % 3])
    obj = bpy.data.objects.new(name, mesh)
    obj.parent = rim
    obj.matrix_parent_inverse = to_root.inverted()
    obj.matrix_basis = Matrix.Identity(4)
    rim.users_collection[0].objects.link(obj)
    paint = _satin(source, paint_name)
    for host_name, indices in targets.items():
        data = scene.objects[host_name].data
        slot_index = len(data.materials)
        data.materials.append(paint)
        for index in indices:
            data.polygons[index].material_index = slot_index
        data.update()
    return {"object": name, "host": rim.name, "faces": len(faces),
            "materials": [m.name for m in materials],
            "satin": {"material": paint.name, "source": source.name, "outer_faces": targets},
            "provisional": "Satin finish from 00:46 and 04:39.99, right marks from V08 and f06701"}
