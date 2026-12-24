"""H01-V1 nose lamp pair. Apply once to the parked branch.

Mk1 f01134 shows the pale return and standing dark edge. f06406 and
f01502 show two tall, reflective faces with highlights across each pair
of scoops. The recesses, shared glazing and tabs are visual estimates.
"""

from math import cos, sin, tau


def _block(back, front, y, half_width, half_height, *, inner_lift=0):
    # Taper only the housing underside over the tilted NoseBand1 end cap.
    # The outer silhouette, rear mounting plane and front plate stay fixed.
    points = [(x, y + dy, .994 + dz + (inner_lift if dz < 0 and dy * y < 0 else 0))
              for dz in (-half_height, half_height)
              for x, dy in ((back, -half_width), (front, -half_width),
                            (front, half_width), (back, half_width))]
    return points, _walls(), [0] * 6


def _walls():
    return [(3, 2, 1, 0), (4, 5, 6, 7)] + [
        (i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)
    ]


def _bridge(faces, slots, back, front, slot):
    for i in range(len(back)):
        faces.append((back[i - 1], back[i], front[i], front[i - 1]))
        slots.append(slot)


def _seal(sign):
    # f06406 shows a narrow dark line across the tops. Extend the existing
    # seals inwards with a 2 mm centre joint, each on its own lamp parent.
    outline = [(.039, 1.084), (.039, .894), (.149, .894),
               (.149, 1.094), (.001, 1.094), (.001, 1.084)]
    if sign < 0:
        outline[1:] = reversed(outline[1:])
    points = [(x, sign * y, z) for x in (2.751, 2.762) for y, z in outline]
    faces = [(0, 5, 4, 3, 2, 1), (6, 7, 8, 9, 10, 11)]
    slots = [0, 0]
    _bridge(faces, slots, range(6), range(6, 12), 0)
    return points, faces, slots


def _reflectors(y):
    # Section dimensions in mm from the plate. The superellipse opens into
    # broad, nearly straight flanks and a small recessed centre. Slot 0 is
    # the original animated surface, slot 1 the same silver as the surround.
    # Depth, half width, half height, corner exponent, vertical offset, slot.
    profile = (
        (0, 48, 47, 12, 0, 1),
        (6.9, 48, 47, 12, 0, 1),
        (7.8, 47.6, 46.6, 12, 0, 1),
        (8.2, 46.8, 45.8, 12, 0, 1),
        (8.2, 44, 44, 9, 0, 1),
        (7.2, 36, 41, 5, 0, 1),
        (5.4, 28, 38, 5, 0, 1),
        (4.3, 25, 31, 4, -1, 0),
        (3.5, 22, 24, 3, -2, 0),
        (2.3, 13, 14, 2.5, -3, 0),
        (2.0, 6, 6, 2, -4, 0),
        (2.2, 4.3, 4.3, 2, -4, 0),
        (3.6, 3.6, 3.6, 2, -4, 1),
        (4.1, 2, 2, 2, -4, 0),
    )
    points, faces, slots = [], [], []
    count = 24
    circle = [(cos(tau * i / count), sin(tau * i / count)) for i in range(count)]
    for z in (.9465, 1.0415):
        previous = None
        for depth, width, height, power, shift, slot in profile:
            ring = range(len(points), len(points) + count)
            for c, s in circle:
                scale = (abs(c) ** power + abs(s) ** power) ** (-1 / power)
                points.append((2.770 + .001 * depth, y + .001 * width * c * scale,
                               z + .001 * (shift + height * s * scale)))
            if previous is None:
                # A fan keeps the nearly straight rear edges out of sliver
                # triangles when the mesh is tessellated for shading.
                centre = len(points)
                points.append((2.770, y, z))
                for i in range(count):
                    faces.append((centre, ring[i], ring[i - 1]))
                    slots.append(1)
            else:
                _bridge(faces, slots, previous, ring, slot)
            previous = ring
        faces.append(tuple(previous))
        slots.append(0)
    return points, faces, slots


def _cover(y):
    # One continuous, lightly crowned window per housing. The folded
    # silver perimeter runs back to the plate, clear of both scoops.
    points, faces, slots = [], [], []
    cols, rows = 10, 8
    border = ([(i, 0) for i in range(cols)] + [(cols, j) for j in range(rows)]
              + [(i, rows) for i in range(cols, 0, -1)]
              + [(0, j) for j in range(rows, 0, -1)])

    def vertex(i, j, depth, width, height):
        u, v = 2 * i / cols - 1, 2 * j / rows - 1
        crown = 1.8 * (1 - u * u) + .7 * (1 - v * v) if depth else 0
        cut = .9 if abs(u) == abs(v) == 1 else 0
        points.append((2.770 + .001 * (depth + crown),
                       y + .001 * u * (width - cut), .994 + .001 * v * (height - cut)))
        return len(points) - 1

    def pane(depth, width, height, outward):
        grid = [[vertex(i, j, depth, width, height) for i in range(cols + 1)]
                for j in range(rows + 1)]
        for lower, upper in zip(grid, grid[1:]):
            for i in range(cols):
                quad = (lower[i], lower[i + 1], upper[i + 1], upper[i])
                faces.append(quad if outward else quad[::-1])
                slots.append(0)
        return [grid[j][i] for i, j in border]

    edge = pane(9.4, 49.5, 95.5, False)
    for depth, width, height in ((0, 49.5, 95.5), (0, 52, 98),
                                 (9.8, 52, 98), (10.6, 51.6, 97.6)):
        rim = [vertex(i, j, depth, width, height) for i, j in border]
        _bridge(faces, slots, edge, rim, 1)
        edge = rim
    front = pane(11, 50.6, 96.6, True)
    _bridge(faces, slots, edge, front, 1)
    return points, faces, slots


def _tabs(sign, leg):
    # Interpolate on the outward facet of the existing 16-sided leg.
    # The other end lands on the flat inside the housing's rounded back.
    first, second = (5, 6) if sign > 0 else (15, 14)
    points, faces = [], []
    for centre in (.933, 1.011):
        offset = len(points)
        for z in (centre - .006, centre + .006):
            loop = []
            for i in (first, second):
                a, b = leg[i], leg[i + 16]
                t = (z - a[2]) / (b[2] - a[2])
                loop.append(tuple(u + t * (v - u) for u, v in zip(a, b)))
            loop.extend([(2.683, sign * .076, z), (2.683, sign * .094, z)])
            points.extend(loop)
        for face in _walls():
            winding = face if sign > 0 else reversed(face)
            faces.append(tuple(offset + i for i in winding))
    return points, faces, [0] * len(faces)


def _finishes(materials):
    silver = materials.new("M_TJ_V1_LampSilver")
    silver.use_nodes = True
    alloy = silver.node_tree.nodes["Principled BSDF"]
    silver.diffuse_color = (.62, .65, .68, 1)
    alloy.inputs["Base Color"].default_value = silver.diffuse_color
    alloy.inputs["Metallic"].default_value = .66
    alloy.inputs["Roughness"].default_value = .23

    cover = materials.new("M_TJ_V1_LampClear")
    cover.use_nodes = True
    cover.diffuse_color = (.85, .91, .97, .06)
    cover.surface_render_method = 'DITHERED'
    tree = cover.node_tree
    reflection = tree.nodes["Principled BSDF"]
    reflection.location = (-260, 0)
    reflection.inputs["Base Color"].default_value = (.92, .96, 1, 1)
    reflection.inputs["Metallic"].default_value = 1
    reflection.inputs["Roughness"].default_value = .13
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.location = (-260, 200)

    # Thin sheet with straight-through light and Schlick reflection on both
    # sides. Facing is symmetric so the rear interface also works obliquely.
    angle = tree.nodes.new("ShaderNodeLayerWeight")
    angle.location = (-950, 480)
    angle.inputs["Blend"].default_value = .5
    falloff = tree.nodes.new("ShaderNodeMath")
    falloff.operation = 'POWER'
    falloff.inputs[1].default_value = 5
    falloff.location = (-730, 480)
    fresnel = tree.nodes.new("ShaderNodeMapRange")
    fresnel.location = (-500, 480)
    fresnel.inputs["To Min"].default_value = .03
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.location = (100, 260)
    output = tree.nodes["Material Output"]
    output.location = (340, 260)
    tree.links.new(angle.outputs["Facing"], falloff.inputs[0])
    tree.links.new(falloff.outputs[0], fresnel.inputs["Value"])
    tree.links.new(fresnel.outputs[0], mix.inputs[0])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(reflection.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], output.inputs["Surface"])
    return silver, cover


def _aim_reflectors(bpy):
    """Replace the old one-disc colour rings. Keep the shared keyed strength."""
    lens = bpy.data.materials["M_TJ_Lens"]
    tree = lens.node_tree
    assert lens.users == 2 and tree.animation_data.action.name == "AN_TJ_Lens"
    for key in ("Texture Coordinate", "Vector Math", "Vector Math.001", "Color Ramp"):
        tree.nodes.remove(tree.nodes[key])
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (.51, .531, .513, 1)
    bs.inputs["Metallic"].default_value = .81
    bs.inputs["Roughness"].default_value = .16
    mask = tree.nodes.new("ShaderNodeVertexColor")
    mask.layer_name = "V1_LampFalloff"
    mask.label = "Two reflector fields"
    mask.location = (bs.location.x-270, bs.location.y-180)
    tree.links.new(mask.outputs["Color"], bs.inputs["Emission Color"])
    return mask.layer_name


def apply():
    import bpy
    from mathutils import Vector

    scene = bpy.context.scene
    scene.frame_set(1)
    objects = scene.objects
    root_inverse = objects["TJ • Root"].matrix_world.inverted()
    leg = objects["SM_TJ_FrontLeg"]
    leg_matrix = root_inverse @ leg.matrix_world
    vertices = [tuple(leg_matrix @ v.co) for v in leg.data.vertices]
    cast = leg.active_material
    notes = {}
    pairs = []
    for side, sign in (("L", 1), ("R", -1)):
        y = sign * .094
        frame, mask, face, glass = [
            objects[f"SM_TJ_Light{part}_{side}"]
            for part in ("Frame", "Mask", "Face", "Glass")
        ]
        if glass.active_material_index != 0 or glass.active_material.name != "M_TJ_Lens":
            raise ValueError(f"Unexpected lamp material on {glass.name}")
        centre = (root_inverse @ frame.matrix_world).translation
        if (centre - Vector((2.685, y, .994))).length > .0001:
            raise ValueError(f"Unexpected parked position on {frame.name}")
        for part in ("Tabs", "Cover"):
            name = f"SM_TJ_V1_Lamp{part}_{side}"
            if bpy.data.objects.get(name):
                raise ValueError(f"Already present: {name}")
        pairs.append((side, sign, y, frame, mask, face, glass))

    silver, clear = _finishes(bpy.data.materials)
    field = _aim_reflectors(bpy)
    jobs = []
    for side, sign, y, frame, mask, face, glass in pairs:
        jobs.extend([
            (frame, "Shell_" + side, _block(2.683, 2.751, y, .056, .101, inner_lift=.015), [cast]),
            (mask, "Seal_" + side, _seal(sign), [mask.active_material]),
            (face, "Plate_" + side, _block(2.762, 2.770, y, .056, .101), [silver]),
            (glass, "Cups_" + side, _reflectors(y), [glass.active_material, silver]),
            (glass, "Cover_" + side, _cover(y), [clear, silver]),
            (frame, "Tabs_" + side, _tabs(sign, vertices), [cast]),
        ])

    for obj, suffix, geometry, materials in jobs:
        points, faces, slots = geometry
        local = (root_inverse @ obj.matrix_world).inverted()
        mesh = bpy.data.meshes.new("SM_TJ_V1_Lamp" + suffix)
        mesh.from_pydata([local @ Vector(point) for point in points], [], faces)
        if suffix.startswith("Cups_"):
            # The lit references show a warm core with directional highlights,
            # with a dark separation between the two standing housings.
            from math import exp
            colors = mesh.color_attributes.new(name=field, type="FLOAT_COLOR", domain="POINT")
            for i, (_, yy, zz) in enumerate(points):
                u = (abs(yy) - .094) / .028
                v = (abs(zz - .994) - .0475) / .038
                core = exp(-6.1*(u*u+(v+.24)**2))
                glint = exp(-9.2*(u-.52*v-.15)**2) * (.48+.23*v)
                value = .018 + 1.16*core + glint
                colors.data[i].color = (1.35*value, .99*value, .64*value, 1.)
        for material in materials:
            mesh.materials.append(material)
        for poly, slot in zip(mesh.polygons, slots, strict=True):
            poly.material_index = slot
            if suffix.startswith("Cover_") and slot == 0:
                poly.use_smooth = True
        mesh.update()
        if suffix.startswith(("Tabs_", "Cover_")):
            part = bpy.data.objects.new(mesh.name, mesh)
            part.parent = obj.parent
            part.matrix_parent_inverse = obj.matrix_parent_inverse.copy()
            part.matrix_basis = obj.matrix_basis.copy()
            for collection in obj.users_collection:
                collection.objects.link(part)
            obj = part
        else:
            obj.data = mesh
        notes[obj.name] = {"mesh": mesh.name, "faces": len(faces)}
    return {"frame": 1, "objects": notes, "references": ["f01134", "f01502", "f06406"],
            "finishes": [silver.name, clear.name],
            "provisional": "Housing profile, upper trim, scoops, clear cover and rear tabs"}
