"""Checkpoint 06 rear metal trial, for mac-visual-r05 candidate C.

V09/10 and Exterior-17 A/D support silver-grey outer faces, a dark narrow
transition and a softly warmer lining. The swatches and amounts are art
choices. Each amount starts from the recorded r05 material state.
"""

PARENT = "47ef95be50ddaf5267802f4a1eaeabfdb9bd568a77ad72f982683bd87e3346ff"
METAL_IMAGE = "TJ • Metal • LA-5097"
METAL_SHA = "ce4593a922d5b835692541aa3977d8903e3e0e66c4dbd3ec19c4b1592c9e5123"
PREFIX = "V06 Alloy • "

# Exact slot order and mesh counts from the official r05 inventory.
OBJECTS = {
    "Rim": (200, 160, ("TitaniumA", "LipJoint", "TitaniumB", "TitaniumC",
                       "TitaniumD", "V03_RearBand", "ShoulderBand")),
    "RearRecess": (80, 40, ("InnerPetal", "InnerPetalLight")),
    "RimEdgeReturns": (180, 100, ("RimNotch", "RimCool")),
    "RimFoldedLining": (600, 400, ("RimFoil", "RimLining", "RimRelief", "RimIvory")),
    "RimInnerRoll": (256, 192, ("RimFoil",)),
    "Collar": (80, 42, ("ShoulderBand",)),
    "CollarEdge": (256, 192, ("V03_RearBand",)),
    "Back": (96, 50, ("EndShadow",)),
}

# Existing and trial sRGB swatches, original roughness range and metallic.
# The outer metal keeps its alternating value rhythm and metal level.
OUTER = {
    "TitaniumA": ("989994", "999b99", (.41, .58), .66),
    "TitaniumB": ("898b8d", "898c8e", (.42, .59), .58),
    "TitaniumC": ("969998", "979a9b", (.39, .56), .68),
    "TitaniumD": ("8e8e8b", "8f9191", (.42, .60), .60),
}
OUTER_ROUGHNESS_LIFT = .015

# A small diffuse lift on the matte warm-grey interior, including the existing
# folded lining. The darkest folds and the separate deep back face are held.
# For procedural materials: swatches, roughness range, old and new metallic.
INNER = {
    "InnerPetal": ("b5a99a", "bdb09f", (.58, .76), .28, .24),
    "InnerPetalLight": ("c4b7a8", "cabdac", (.54, .72), .31, .27),
}
# Plain lining materials: swatches, roughness, old and new metallic.
LINING = {
    "RimFoil": ("b5a793", "beb09b", .548, .324, .29),
    "RimLining": ("a09484", "aa9d8b", .60, .28, .24),
    "RimIvory": ("c3b7a8", "c9bdac", .56, .29, .25),
}

# In paint.running_trim the repeated dark tip polygon spans x -6.583 to
# -6.487, or U .047 to .143 in UV_Metal (u = x + 6.63). Quiet the existing
# overlay in that narrow end region and taper smoothly into the main faces.
TIP_ALPHA_REDUCTION = .42
TIP_FADE_U = (.145, .19)

HELD = {
    "LipJoint": "Dark joint and inherited trim",
    "RimNotch": "Dark physical edge returns",
    "RimCool": "Cool edge return contrast",
    "RimRelief": "Dark folds between lining faces",
    "ShoulderBand": "Dark narrow collar",
    "V03_RearBand": "Narrow brighter collar edge",
    "EndShadow": "Deep dark centre",
    "Break": "Shared seam material",
    "Line": "Shared line material",
}


def apply(amount=1.0):
    import hashlib
    import math
    import bpy

    amount = float(amount)
    if not math.isfinite(amount) or not 0.0 <= amount <= 1.0:
        raise ValueError("Alloy amount must be between 0 and 1")

    def material_name(stem):
        return "M_TJ_" + stem

    def rgba(swatch):
        encoded = [v / 255.0 for v in bytes.fromhex(swatch)]
        return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
                     for v in encoded) + (1.0,)

    def close(actual, expected):
        if isinstance(expected, (tuple, list)):
            return len(actual) == len(expected) and all(
                close(a, b) for a, b in zip(actual, expected))
        return math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=2e-6)

    def expect_value(socket, expected, owner, *, output=False):
        if (not output and socket.is_linked) or not close(socket.default_value, expected):
            raise ValueError(f"Unexpected r05 value: {owner} / {socket.node.name} / {socket.name}")

    def expect_link(socket, node_name, output_name, owner):
        if (len(socket.links) != 1 or socket.links[0].from_node.name != node_name
                or socket.links[0].from_socket.name != output_name):
            raise ValueError(f"Unexpected r05 link: {owner} / {socket.node.name} / {socket.name}")

    def lerp(a, b):
        return a + amount * (b - a)

    def report_color(value):
        return [round(float(v), 6) for v in value]

    held = {material_name(k): reason for k, reason in HELD.items()}
    changes = {}
    result = dict(checkpoint="mac-visual-r06", parent=PARENT, amount=amount,
                  changes=changes, held=held)

    expected_users = {}
    for stem, (vertices, polygons, slots) in OBJECTS.items():
        obj = bpy.data.objects["SM_TJ_" + stem]
        expected_slots = tuple(material_name(s) for s in slots)
        if (obj.type != "MESH" or obj.data.name != stem or obj.data.users != 1
                or len(obj.data.vertices) != vertices or len(obj.data.polygons) != polygons
                or obj.parent is None or obj.parent.name != "TJ • Root"
                or {c.name for c in obj.users_collection} != {"05  |  Fin and rear body"}
                or tuple(s.material.name if s.material else None for s in obj.material_slots)
                != expected_slots):
            raise ValueError(f"Unexpected r05 rear object: {obj.name}")
        for i, name in enumerate(expected_slots):
            expected_users.setdefault(name, set()).add((obj.name, i))
        if stem in ("Rim", "RearRecess"):
            uv = obj.data.uv_layers.get("UV_Metal")
            if uv is None or len(uv.data) != len(obj.data.loops):
                raise ValueError(f"Missing r05 metal UV: {obj.name}")
            # The later outer tip row shifted to x -6.477 with u=.11
            # preserved. Verify all authored (x, u) pairs on the reopened
            # parent including that exception. Inner faces have two rows.
            expected_pairs = ({(-6.580, .050), (-6.477, .110), (-5.857, .773), (-5.760, .870)}
                              if stem == "Rim" else {(-6.58, .050), (-5.870, .760)})
            actual_pairs = {(round(obj.data.vertices[loop.vertex_index].co.x, 5), round(point.uv[0], 5))
                            for loop, point in zip(obj.data.loops, uv.data)}
            if actual_pairs != expected_pairs:
                raise ValueError(f"Unexpected r05 UV_Metal U projection: {obj.name}")

    actual_users = {name: set() for name in expected_users}
    for obj in bpy.data.objects:
        for i, slot in enumerate(obj.material_slots):
            if slot.material and slot.material.name in actual_users:
                actual_users[slot.material.name].add((obj.name, i))
    for name, expected in expected_users.items():
        if actual_users[name] != expected:
            raise ValueError(f"Unexpected r05 material users: {name}: {sorted(actual_users[name])}")
        material = bpy.data.materials[name]
        if (material.library or not material.use_nodes or not material.node_tree):
            raise ValueError(f"Unexpected r05 material tree: {name}")
        shader = material.node_tree.nodes["Principled BSDF"]
        if shader.type != "BSDF_PRINCIPLED":
            raise ValueError(f"Unexpected r05 Principled shader: {name}")
        expect_value(shader.inputs["Emission Strength"], 0.0, name)

    image = bpy.data.images[METAL_IMAGE]
    if (not image.packed_file or tuple(image.size) != (1536, 480)
            or image.colorspace_settings.name != "sRGB" or image.alpha_mode != "STRAIGHT"
            or hashlib.sha256(image.packed_file.data).hexdigest() != METAL_SHA):
        raise ValueError("Unexpected inherited packed Metal artwork")

    pending = {}
    # Validate every proposed edit before touching any tree.
    for stem, profile in {**OUTER, **INNER, **LINING}.items():
        name = material_name(stem)
        material = bpy.data.materials[name]
        nodes = material.node_tree.nodes
        shader = nodes["Principled BSDF"]
        old_hex, new_hex, roughness, metal = profile[:4]
        new_metal = profile[4] if stem not in OUTER else metal
        old_color, target_color = rgba(old_hex), rgba(new_hex)
        color = tuple(lerp(a, b) for a, b in zip(old_color, target_color))
        expect_value(shader.inputs["Metallic"], metal, name)
        expect_value(shader.inputs["Alpha"], 1.0, name)
        expect_value(shader.inputs["Coat Weight"], 0.0, name)
        expect_link(nodes["Material Output"].inputs["Surface"], "Principled BSDF", "BSDF", name)
        if not close(material.diffuse_color, old_color):
            raise ValueError(f"Unexpected r05 viewport base swatch: {name}")
        if any(node.name.startswith(PREFIX) for node in nodes):
            raise ValueError(f"An alloy trial already exists: {name}")

        controls = [(shader.inputs["Metallic"], lerp(metal, new_metal))]
        if stem in LINING:
            expect_value(shader.inputs["Base Color"], old_color, name)
            expect_value(shader.inputs["Roughness"], roughness, name)
            controls.append((shader.inputs["Base Color"], color))
        else:
            base = nodes["Color"]
            pigment = nodes["Mix (Legacy)"]
            trim = nodes["Mix (Legacy).001"]
            tex = nodes["Image Texture"]
            uv_node = nodes["UV Map"]
            rough = nodes["Map Range"]
            if (base.type != "RGB" or pigment.type != "MIX_RGB"
                    or pigment.blend_type != "OVERLAY" or trim.type != "MIX_RGB"
                    or trim.blend_type != "MIX" or tex.type != "TEX_IMAGE"
                    or tex.image != image or tex.extension != "CLIP"
                    or uv_node.type != "UVMAP" or uv_node.uv_map != "UV_Metal"
                    or rough.type != "MAP_RANGE"):
                raise ValueError(f"Unexpected r05 procedural finish graph: {name}")
            expect_value(base.outputs["Color"], old_color, name, output=True)
            expect_link(pigment.inputs["Color1"], "Color", "Color", name)
            expect_link(pigment.inputs["Color2"], "Noise Texture", "Factor", name)
            expect_link(trim.inputs["Factor"], "Image Texture", "Alpha", name)
            expect_link(trim.inputs["Color1"], "Mix (Legacy)", "Color", name)
            expect_link(trim.inputs["Color2"], "Image Texture", "Color", name)
            expect_link(tex.inputs["Vector"], "UV Map", "UV", name)
            expect_link(shader.inputs["Base Color"], "Mix (Legacy).001", "Color", name)
            expect_link(shader.inputs["Roughness"], "Map Range", "Result", name)
            expect_link(shader.inputs["Normal"], "Bump", "Normal", name)
            expect_link(rough.inputs["Value"], "Noise Texture", "Factor", name)
            controls.append((base.outputs["Color"], color))
            for key, old in zip(("To Min", "To Max"), roughness):
                expect_value(rough.inputs[key], old, name)
                if stem in OUTER:
                    controls.append((rough.inputs[key], old + amount * OUTER_ROUGHNESS_LIFT))
        pending[stem] = (material, controls, color, roughness, metal, new_metal)

    if amount == 0:
        held.update({material_name(stem): "Amount zero" for stem in pending})
        return result

    for stem, (material, controls, color, roughness, metal, new_metal) in pending.items():
        tree = material.node_tree
        nodes, links = tree.nodes, tree.links
        edited = {}
        for socket, target in controls:
            if close(socket.default_value, target):
                continue
            socket.default_value = target
            key = f"{socket.node.name}/{socket.name}"
            edited[key] = (report_color(socket.default_value) if isinstance(target, tuple)
                           else round(float(socket.default_value), 6))
        material.diffuse_color = color
        edited["viewport_color"] = report_color(material.diffuse_color)
        if stem in OUTER:
            # Keep the original range centre in sync with the solid preview.
            material.roughness = sum(roughness) * .5 + amount * OUTER_ROUGHNESS_LIFT
            edited["viewport_roughness"] = round(material.roughness, 6)

            # The original Metal image supplies colour and alpha. Only its
            # near-tip alpha is reduced, locally in this outer material.
            u = nodes.new("ShaderNodeSeparateXYZ")
            u.name = PREFIX + "Tip U"
            u.label = "Metal plate U"
            u.location = (-1002, 1160)
            fade = nodes.new("ShaderNodeMapRange")
            fade.name = PREFIX + "Tip fade"
            fade.label = "Muted tip marks"
            fade.location = (-770, 1160)
            fade.data_type = "FLOAT"
            fade.interpolation_type = "SMOOTHERSTEP"
            fade.clamp = True
            fade.inputs["From Min"].default_value = TIP_FADE_U[0]
            fade.inputs["From Max"].default_value = TIP_FADE_U[1]
            fade.inputs["To Min"].default_value = 1.0 - amount * TIP_ALPHA_REDUCTION
            fade.inputs["To Max"].default_value = 1.0
            alpha = nodes.new("ShaderNodeMath")
            alpha.name = PREFIX + "Metal alpha"
            alpha.label = "Original artwork × tip fade"
            alpha.location = (-500, 1160)
            alpha.operation = "MULTIPLY"
            links.new(nodes["UV Map"].outputs["UV"], u.inputs["Vector"])
            links.new(u.outputs["X"], fade.inputs["Value"])
            links.new(nodes["Image Texture"].outputs["Alpha"], alpha.inputs[0])
            links.new(fade.outputs["Result"], alpha.inputs[1])
            factor = nodes["Mix (Legacy).001"].inputs["Factor"]
            links.remove(factor.links[0])
            links.new(alpha.outputs["Value"], factor)
            edited["tip_alpha_scale"] = round(fade.inputs["To Min"].default_value, 6)
            edited["fade_u"] = list(TIP_FADE_U)
        elif close(material.metallic, metal):
            # Some old plain materials used separate solid-viewport values.
            material.metallic = lerp(metal, new_metal)
            edited["viewport_metallic"] = round(material.metallic, 6)
        changes[material.name] = edited

    return result
