"""Mac visual checkpoint 02, provisional paired shoulder return profile."""


def apply():
    import bpy

    # V08, SP18 apron and LA-5018 bank support a deeper-looking return below
    # the grille. The surface dimensions remain artistic estimates. Reprofile
    # the existing supported ramp, keeping its footprint and tucked edges.
    # The mesh was authored as 23 stations of seven inboard-to-outboard points
    # in production/exterior/shoulder.py. These are local Z offsets in metres.
    root = bpy.data.objects["TJ • Root"]
    expected_slots = ("M_TJ_Satin", "M_TJ_ReturnGrey", "M_TJ_HalfShade", "M_TJ_Break")
    targets = {
        "SM_TJ_ShoulderRamp_L": (
            "ShoulderRamp_L", 1, ((0.477888, 1.593), (0.711896, 0.965515), (2.177066, 2.280823))
        ),
        "SM_TJ_ShoulderRamp_R": (
            "ShoulderRamp_R", -1, ((0.477863, 1.593), (-0.966497, -0.711464), (2.177139, 2.283323))
        ),
    }
    marker = "mac_visual_r02_shoulder_profile"

    def ease(value):
        t = max(0.0, min(1.0, value))
        return t * t * (3.0 - 2.0 * t)

    # Guard both original meshes, their topology and local transforms before
    # touching either side. The bounds in r01.json include the thin solidify.
    planned = {}
    for name, (mesh_name, side, bounds) in targets.items():
        obj = bpy.data.objects.get(name)
        if obj is None or obj.type != "MESH" or obj.parent != root or obj.mode != "OBJECT":
            raise ValueError(f"Unexpected shoulder object: {name}")
        mesh = obj.data
        if (mesh.name != mesh_name or mesh.users != 1 or mesh.shape_keys is not None
                or obj.animation_data is not None or obj.library or mesh.library or mesh.get(marker)):
            raise ValueError(f"Unexpected or already adjusted shoulder mesh: {name}")
        if len(mesh.vertices) != 161 or len(mesh.polygons) != 132:
            raise ValueError(f"Unexpected shoulder topology: {name}")
        if tuple(slot.material.name for slot in obj.material_slots) != expected_slots:
            raise ValueError(f"Unexpected material slots: {name}")
        if tuple(layer.name for layer in mesh.uv_layers) != ("UV_Base",):
            raise ValueError(f"Unexpected UV layers: {name}")
        if [(mod.name, mod.type) for mod in obj.modifiers] != [("Thin return", "SOLIDIFY")]:
            raise ValueError(f"Unexpected shoulder modifiers: {name}")
        matrix = root.matrix_world.inverted() @ obj.matrix_world
        if any(abs(matrix[i][j] - float(i == j)) > 1e-5 for i in range(4) for j in range(4)):
            raise ValueError(f"Unexpected root-relative transform: {name}")
        for axis, (low, high) in enumerate(bounds):
            coords = [v.co[axis] for v in mesh.vertices]
            if abs(min(coords) - low) > 0.004 or abs(max(coords) - high) > 0.004:
                raise ValueError(f"Unexpected original ramp bounds: {name}")

        expected_faces = {}
        for row in range(22):
            slots = (0, 1, 2, 2, 1, 0) if row < 20 else (0, 1, 3, 3, 1, 0)
            for col, slot in enumerate(slots):
                first = row * 7 + col
                expected_faces[frozenset((first, first + 7, first + 8, first + 1))] = slot
        if {frozenset(p.vertices): p.material_index for p in mesh.polygons} != expected_faces:
            raise ValueError(f"Unexpected shoulder face layout: {name}")

        changes = []
        for row in range(23):
            t = row / 22.0
            station = [mesh.vertices[row * 7 + col] for col in range(7)]
            if any(abs(v.co.x - (0.478 + 1.115 * t)) > 1e-5 for v in station):
                raise ValueError(f"Unexpected station order: {name}")
            if any(side * (b.co.y - a.co.y) <= 0 for a, b in zip(station, station[1:])):
                raise ValueError(f"Unexpected section order: {name}")
            # In the first light test, adding the same offset to each row
            # repeated a wave in the skin below it. The photo has a long,
            # nearly continuous upper line. Interpolate to a fair profile
            # through the central stations. Tuck the two ends and the
            # upper and lower mounting edges back into their old positions.
            weight = ease(t / .255) * ease((1.-t) / .099)
            top = 2.276 - .036*t - .004*t*t
            foot = max(station[4].co.z - .006, 2.245 - .066*t)
            mid = top + (foot-top)*.75
            profile = [top-.0035, top, mid, foot, station[5].co.z-.002]
            for vertex, target in zip(station[1:6], profile):
                new_z = vertex.co.z + weight*(target-vertex.co.z)
                if abs(new_z-vertex.co.z)<1.e-7:
                    continue
                # Keep the adjusted profile below the existing grille band.
                if 0.925 <= vertex.co.x <= 1.153 and new_z >= 2.297:
                    raise ValueError(f"Shoulder profile approaches grille: {name}")
                changes.append((vertex.index, vertex.co.z, new_z))
        planned[name] = mesh, changes

    edits = {}
    for name, (mesh, changes) in planned.items():
        for index, _, new_z in changes:
            mesh.vertices[index].co.z = new_z
        mesh.update()
        mesh[marker] = True  # Prevent accidentally accumulating the trial offsets.
        actual = [mesh.vertices[index].co.z - before for index, before, _ in changes]
        edits[name] = {
            "mesh": mesh.name,
            "vertices_moved": len(actual),
            "delta_z_range_m": [round(min(actual), 6), round(max(actual), 6)],
        }
    return {"checkpoint": "mac-visual-r02", "objects": edits}
