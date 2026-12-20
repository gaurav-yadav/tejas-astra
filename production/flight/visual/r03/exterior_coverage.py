"""Mac visual checkpoint 03: exterior satin coverage and rear finish trial."""


def apply():
    import bpy

    # Provisional sRGB swatches. H, M, A/D and V03/04 show closely related paint
    # across broad surfaces. V09/10 support muted silver outside and warmer lining.
    # Swatch, roughness range, metallic, pigment drift, bump, specular, coat,
    # coat roughness. The r01 airframe values anchor this palette.
    procedural = {
        "Delta": ("6d7a84", (0.36, 0.51), 0.0, 0.115, 0.065, 0.34, 0.064, 0.29),
        "FinPaint": ("6d7a84", (0.36, 0.51), 0.0, 0.115, 0.065, 0.34, 0.064, 0.29),
        "EdgePanels": ("697781", (0.38, 0.53), 0.0, 0.12, 0.065, 0.34, 0.064, 0.29),
        "Rudder": ("6a7882", (0.37, 0.52), 0.0, 0.12, 0.065, 0.34, 0.064, 0.29),
        "Satin": ("6b7983", (0.37, 0.52), 0.0, 0.115, 0.065, 0.34, 0.064, 0.29),
        "TankGrey": ("75818a", (0.39, 0.54), 0.0, 0.115, 0.065, 0.34, 0.064, 0.30),
        "TitaniumA": ("989994", (0.41, 0.58), 0.66, 0.15, 0.105, 0.418, 0.0, 0.29),
        "TitaniumB": ("898b8d", (0.42, 0.59), 0.58, 0.15, 0.105, 0.418, 0.0, 0.29),
        "TitaniumC": ("969998", (0.39, 0.56), 0.68, 0.15, 0.105, 0.418, 0.0, 0.29),
        "TitaniumD": ("8e8e8b", (0.42, 0.60), 0.60, 0.15, 0.105, 0.418, 0.0, 0.29),
        "InnerPetal": ("b5a99a", (0.58, 0.76), 0.28, 0.13, 0.10, 0.418, 0.0, 0.29),
        "InnerPetalLight": ("c4b7a8", (0.54, 0.72), 0.31, 0.13, 0.10, 0.418, 0.0, 0.29),
    }
    # Direct colour, roughness, metallic, specular, coat, coat roughness.
    plain = {
        "ReturnGrey": ("62727d", 0.49, 0.0, 0.34, 0.035, 0.32),
        "TankCap": ("404d57", 0.44, 0.0, 0.34, 0.035, 0.32),
        "RimIvory": ("c3b7a8", 0.56, 0.29, 0.42, 0.0, 0.03),
        "RimLining": ("a09484", 0.60, 0.28, 0.42, 0.0, 0.03),
        "RimRelief": ("81766c", 0.64, 0.24, 0.42, 0.0, 0.03),
    }

    def pair(stem, slot=0):
        return [(f"{stem}_{side}", slot) for side in ("L", "R")]

    # Expected parent object/slot users, including duplicate fin slots and the
    # two deliberately shared tank meshes. All are within the assigned exterior.
    expected = {
        "Delta": pair("Wing"),
        "FinPaint": [("Fin", 0), ("Fin", 1)],
        "EdgePanels": pair("InnerEdge") + pair("OuterEdge"),
        "Rudder": [("FinRear", 0), ("FinRear", 1)],
        "Satin": [item for stem in ("ShoulderReturn", "ShoulderWeb", "DividerHeel",
                                     "ShoulderRamp", "BackInlet", "TankBlend") for item in pair(stem)],
        "TankGrey": pair("TankShell"),
        "TitaniumA": [("Rim", 0)],
        "TitaniumB": [("Rim", 2)],
        "TitaniumC": [("Rim", 3)],
        "TitaniumD": [("Rim", 4)],
        "InnerPetal": [("RearRecess", 0)],
        "InnerPetalLight": [("RearRecess", 1)],
        "ReturnGrey": pair("ShoulderRamp", 1) + pair("TankBlend", 1),
        "TankCap": pair("TankShell", 1),
        "RimIvory": [("RimFoldedLining", 3)],
        "RimLining": [("RimFoldedLining", 1)],
        "RimRelief": [("RimFoldedLining", 2)],
    }
    actual_users = {"M_TJ_" + name: set() for name in expected}
    for obj in bpy.data.objects:
        for index, slot in enumerate(obj.material_slots):
            if slot.material and slot.material.name in actual_users:
                actual_users[slot.material.name].add((obj.name, index))

    artwork = {
        "Delta": "Wings", "EdgePanels": "Wings", "FinPaint": "Fin", "Rudder": "Fin",
        "TitaniumA": "Metal", "TitaniumB": "Metal", "TitaniumC": "Metal", "TitaniumD": "Metal",
        "InnerPetal": "Metal", "InnerPetalLight": "Metal",
    }

    def linear_rgba(swatch):
        srgb = (channel / 255.0 for channel in bytes.fromhex(swatch))
        return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                     for c in srgb) + (1.0,)

    def linked_from(socket, node, output):
        return len(socket.links) == 1 and socket.links[0].from_node.name == node and socket.links[0].from_socket.name == output

    pending = {}
    # Resolve every named material and verify its paint/alpha path before writes.
    for name in expected:
        full = "M_TJ_" + name
        wanted = {("SM_TJ_" + obj_name, index) for obj_name, index in expected[name]}
        if actual_users[full] != wanted:
            raise ValueError(f"Unexpected material users for {full}: {sorted(actual_users[full])}")
        material = bpy.data.materials[full]
        if not material.use_nodes or material.library or not material.node_tree:
            raise ValueError(f"Unexpected material tree: {full}")
        nodes = material.node_tree.nodes
        shader = nodes["Principled BSDF"]

        if name in procedural:
            swatch, (low, high), metal, pigment, bump, specular, coat, coat_rough = procedural[name]
            rgba = linear_rgba(swatch)
            roughness = (low + high) / 2.0
            sheet = artwork.get(name)
            base_node = "Mix (Legacy).001" if sheet else "Mix (Legacy)"
            if (not linked_from(shader.inputs["Base Color"], base_node, "Color")
                    or not linked_from(shader.inputs["Normal"], "Bump", "Normal")
                    or not linked_from(shader.inputs["Roughness"], "Map Range", "Result")
                    or not linked_from(nodes["Mix (Legacy)"].inputs["Color1"], "Color", "Color")
                    or nodes["Mix (Legacy)"].blend_type != "OVERLAY"):
                raise ValueError(f"Unexpected procedural finish path: {full}")
            if sheet:
                image = nodes["Image Texture"]
                mix = nodes[base_node]
                if (image.image is None or image.image.name != f"TJ • {sheet} • LA-5097"
                        or not image.image.packed_file or nodes["UV Map"].uv_map != "UV_" + sheet
                        or not linked_from(image.inputs["Vector"], "UV Map", "UV")
                        or not linked_from(mix.inputs["Factor"], "Image Texture", "Alpha")
                        or not linked_from(mix.inputs["Color1"], "Mix (Legacy)", "Color")
                        or not linked_from(mix.inputs["Color2"], "Image Texture", "Color")):
                    raise ValueError(f"Unexpected packed artwork path: {full}")
            input_edits = [
                ("roughness_min", nodes["Map Range"].inputs["To Min"], low),
                ("roughness_max", nodes["Map Range"].inputs["To Max"], high),
                ("pigment_factor", nodes["Mix (Legacy)"].inputs["Factor"], pigment),
                ("tonal_detail", nodes["Noise Texture"].inputs["Detail"], 2.2),
                ("bump_strength", nodes["Bump"].inputs["Strength"], bump),
            ]
            output_edits = [("base_linear", nodes["Color"].outputs["Color"], "default_value", rgba)]
        else:
            swatch, roughness, metal, specular, coat, coat_rough = plain[name]
            rgba = linear_rgba(swatch)
            input_edits = [("base_linear", shader.inputs["Base Color"], rgba),
                           ("roughness", shader.inputs["Roughness"], roughness)]
            output_edits = []

        input_edits += [
            ("metallic", shader.inputs["Metallic"], metal),
            ("specular_level", shader.inputs["Specular IOR Level"], specular),
            ("coat_weight", shader.inputs["Coat Weight"], coat),
            ("coat_roughness", shader.inputs["Coat Roughness"], coat_rough),
        ]
        if any(socket.is_linked for _, socket, _ in input_edits):
            raise ValueError(f"Unexpected linked finish control: {full}")
        pending[full] = [(key, socket, "default_value", value) for key, socket, value in input_edits] + output_edits + [
            ("viewport_color", material, "diffuse_color", rgba),
            ("viewport_roughness", material, "roughness", roughness),
            ("viewport_metallic", material, "metallic", metal),
        ]

    def report_value(value):
        if isinstance(value, (int, float)):
            return round(value, 6)
        return [round(float(channel), 6) for channel in value]

    # Existing colour masks, node links, surfaces inside openings and all shared
    # metal/seam materials retain their authored controls. No slot reassignments.
    edits = {}
    for name, controls in pending.items():
        changed = {}
        for key, owner, attribute, value in controls:
            if report_value(getattr(owner, attribute)) != report_value(value):
                setattr(owner, attribute, value)
                changed[key] = report_value(getattr(owner, attribute))
        if changed:
            edits[name] = changed
    return {"checkpoint": "mac-visual-r03", "materials": edits}
