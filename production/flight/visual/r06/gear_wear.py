"""Checkpoint 06 rubber and recess finish, parent r05 trial a (33a52582f133).

H and AJ retain clean, pale faces. AW04, AW21 and V06 show broad rubber
value differences, while V10 gives a softer, darker inner-wheel view.
The wear and faint dust tint are provisional art choices. All colours
below are scene-linear. No photographic pixels enter the material graphs.
"""


def apply(amount=1.0):
    import math
    import bpy

    amount = float(amount)
    if not math.isfinite(amount) or not 0.0 <= amount <= 1.0:
        raise ValueError("Gear wear amount must be between 0 and 1")

    prefix = "V06 Gear Wear • "
    objects = list(bpy.data.objects)
    tyres = {f"SM_TJ_{group}_{side}Tyre"
             for group in ("Front", "Main") for side in "LR"}
    nose_insets = {f"SM_TJ_FrontInset_{side}" for side in "LR"}
    nose_insets |= {f"SM_TJ_HubInset1_{i}_{side}" for side in "LR" for i in range(8)}
    inner_caps = {f"SM_TJ_MainInnerCap_{side}" for side in "LR"}
    inner_copy = "M_TJ_V06_InnerCapWear"

    # Independent pigment mix and roughness delta at full amount. Rubber
    # remains matte even at the smoother end of the contact-band trial.
    # The two dark recess finishes receive a very quiet, near-neutral tint.
    settings = {
        "M_TJ_Tyre": (tyres, 0, "shoulder", (0.043, 0.042, 0.041, 1), 0.20, 0.025),
        "M_TJ_ContactBand": (tyres, 1, "contact", (0.051, 0.049, 0.046, 1), 0.24, -0.025),
        "M_TJ_HubShade": (inner_caps, 0, "recess", (0.115, 0.111, 0.105, 1), 0.10, 0.030),
        "M_TJ_V03_NoseInset": (nose_insets, 0, "recess", (0.086, 0.084, 0.081, 1), 0.10, 0.030),
    }
    flat_parent = {
        "M_TJ_HubShade": ((0.072, 0.079, 0.082, 1), 0.51),
        "M_TJ_V03_NoseInset": ((0.048, 0.066, 0.082, 1), 0.54),
    }
    changed, held, unchanged = {}, {}, {}

    def linked(socket, source):
        return len(socket.links) == 1 and socket.links[0].from_socket == source

    def near_colour(left, right):
        return all(abs(a - b) < 0.0001 for a, b in zip(left, right))

    def verify_bindings(material, names, slot, area, exclusive=True):
        expected = {(name, slot) for name in names}
        actual = {(obj.name, i) for obj in objects
                  for i, s in enumerate(obj.material_slots) if s.material == material}
        if actual != expected:
            raise ValueError(f"Unexpected material usage: {sorted(actual)}, users={material.users}")
        if exclusive and (material.users != len(expected) + int(material.use_fake_user)
                          or any(obj.name not in names
                                 and any(m == material for m in getattr(obj.data, "materials", ()))
                                 for obj in objects)):
            raise ValueError("Material has other data users")
        for name in names:
            obj = bpy.data.objects[name]
            side = name[-1] if area == "recess" else name[-5]
            if name.startswith(("SM_TJ_Front", "SM_TJ_HubInset1_")):
                collection = "06  |  Nose gear and lights"
                parent = f"CTRL_TJ_FrontWheel_{side}"
            else:
                collection = ("07  |  Main gear • left" if side == "L"
                              else "08  |  Main gear • right")
                parent = f"CTRL_TJ_Main{'Support' if area == 'recess' else 'Wheel'}_{side}"
            if ({c.name for c in obj.users_collection} != {collection}
                    or obj.parent is None or obj.parent.name != parent):
                raise ValueError(f"Unexpected wheel group or parent: {name}")
            if area == "recess":
                if obj.type != "CURVE" or len(obj.material_slots) != 1:
                    raise ValueError(f"Unexpected recess object: {name}")
                continue
            if (obj.type != "MESH" or len(obj.material_slots) != 2
                    or [s.material.name for s in obj.material_slots]
                    != ["M_TJ_Tyre", "M_TJ_ContactBand"]
                    or len(obj.data.vertices) != 1216 or len(obj.data.polygons) != 1216
                    or obj.data.uv_layers.get("UV_Wheels") is None
                    or {p.material_index for p in obj.data.polygons} != {0, 1}):
                raise ValueError(f"Unexpected tyre topology or slots: {name}")
            # The original wheel meshes have their circular profile in
            # local X/Z. This proves the normalised shoulder mask's axes.
            spans = [max(v.co[i] for v in obj.data.vertices)
                     - min(v.co[i] for v in obj.data.vertices) for i in range(3)]
            if not (spans[0] > 0 and abs(spans[2] / spans[0] - 1) < 0.02
                    and 0 < spans[1] < 0.5 * spans[0]):
                raise ValueError(f"Unexpected local tyre axes: {name}")

    def prepare(name, config, material, check_bindings=True, exclusive=True):
        names, slot, area, tint, pigment, roughness = config
        if (material is None or not material.use_nodes or material.node_tree is None
                or material.library is not None):
            raise ValueError("Missing or non-local parent material")
        if check_bindings:
            verify_bindings(material, names, slot, area, exclusive)
        tree = material.node_tree
        nodes = tree.nodes
        shader = nodes["Principled BSDF"]
        output = nodes["Material Output"]
        if (shader.type != "BSDF_PRINCIPLED" or output.type != "OUTPUT_MATERIAL"
                or not linked(output.inputs["Surface"], shader.outputs["BSDF"])
                or shader.inputs["Metallic"].is_linked
                or abs(shader.inputs["Metallic"].default_value) > 0.0001):
            raise ValueError("Parent dielectric shader differs")

        colour_in = shader.inputs["Base Color"]
        rough_in = shader.inputs["Roughness"]
        colour_source = rough_source = art_alpha = None
        if area == "recess":
            base, rough = flat_parent[name]
            if (not near_colour(colour_in.default_value, base)
                    or abs(rough_in.default_value - rough) > 0.0001):
                raise ValueError("Parent recess pigment or roughness differs")
        else:
            colour_source = nodes["Mix (Legacy)"].outputs[0]
            rough_source = nodes["Map Range"].outputs["Result"]
            if not linked(shader.inputs["Normal"], nodes["Bump"].outputs["Normal"]):
                raise ValueError("Inherited tyre normal chain differs")
            if area == "shoulder":
                uv = nodes["UV Map"]
                art = nodes["Image Texture"]
                overlay = nodes["Mix (Legacy).001"]
                if (uv.uv_map != "UV_Wheels" or art.image is None
                        or overlay.type != "MIX_RGB" or overlay.blend_type != "MIX"
                        or art.image.name != "TJ • Wheels • LA-5097" or not art.image.packed_file
                        or not linked(art.inputs["Vector"], uv.outputs["UV"])
                        or not linked(overlay.inputs[0], art.outputs["Alpha"])
                        or not linked(overlay.inputs[2], art.outputs["Color"])
                        or not linked(colour_in, overlay.outputs[0])):
                    raise ValueError("Parent Wheels UV/image/alpha composition differs")
                # Insert before the artwork overlay, and mask the roughness
                # effect with the existing inverse alpha as well.
                colour_in = overlay.inputs[1]
                art_alpha = art.outputs["Alpha"]

        def inherited(socket, source):
            return linked(socket, source) if source is not None else not socket.is_linked

        # Repeated calls can compare strengths in one branch. Guard the
        # local control chain so a partial or edited integration is held.
        existing = any(n.name.startswith(prefix) for n in nodes)
        if existing:
            mix = nodes[prefix + "Pigment mix"]
            add = nodes[prefix + "Roughness sum"]
            colour_control = nodes[prefix + "Pigment amount"]
            rough_control = nodes[prefix + "Roughness delta"]
            if (mix.type != "MIX_RGB" or mix.blend_type != "MIX"
                    or add.type != "MATH" or add.operation != "ADD"
                    or not linked(colour_in, mix.outputs[0])
                    or not linked(rough_in, add.outputs[0])
                    or any(n.type != "MATH" or n.operation != "MULTIPLY"
                           or n.inputs[1].is_linked for n in (colour_control, rough_control))
                    or not linked(mix.inputs[0], colour_control.outputs[0])
                    or not linked(add.inputs[1], rough_control.outputs[0])
                    or not inherited(mix.inputs[1], colour_source)
                    or not inherited(add.inputs[0], rough_source)):
                raise ValueError("Existing wear control chain differs")
            return (material, colour_control, rough_control)
        if not inherited(colour_in, colour_source) or not inherited(rough_in, rough_source):
            raise ValueError("Parent pigment or roughness chain differs")
        return (material, colour_in, rough_in, colour_source, rough_source, art_alpha)

    def install(plan, config):
        names, slot, area, tint, pigment, roughness = config
        material = plan[0]
        if len(plan) == 3:
            return plan[1], plan[2], False
        _, colour_in, rough_in, colour_source, rough_source, art_alpha = plan
        tree = material.node_tree
        nodes, link = tree.nodes, tree.links.new
        frame = nodes.new("NodeFrame")
        frame.name = prefix + "Frame"
        frame.label = "06 · Quiet rubber wear" if area != "recess" else "06 · Trace recess dust"
        frame.location = (-1600, -690)

        def node(kind, name, label, x, y):
            n = nodes.new(kind)
            n.name, n.label = prefix + name, label
            n.parent = frame
            n.location = (x, y)
            n.width = 185
            return n

        def math_node(name, label, op, x, y, source, other):
            n = node("ShaderNodeMath", name, label, x, y)
            n.operation = op
            link(source, n.inputs[0])
            if isinstance(other, (int, float)):
                n.inputs[1].default_value = other
            else:
                link(other, n.inputs[1])
            return n

        def smooth(name, label, x, y, source, lo, hi):
            n = node("ShaderNodeMapRange", name, label, x, y)
            n.interpolation_type = "SMOOTHSTEP"
            n.clamp = True
            n.inputs["From Min"].default_value = lo
            n.inputs["From Max"].default_value = hi
            n.inputs["To Min"].default_value = 0.0
            n.inputs["To Max"].default_value = 1.0
            link(source, n.inputs["Value"])
            return n.outputs["Result"]

        # The same object-local field continues across the existing
        # contact/sidewall material split. It travels with the wheel.
        coord = node("ShaderNodeTexCoord", "Coordinates", "Wheel-local coordinates", 0, 0)
        noise = node("ShaderNodeTexNoise", "Soft variation", "Broad diffuse variation", 230, 0)
        noise.inputs["Scale"].default_value = 4.2 if area != "recess" else 18.0
        noise.inputs["Detail"].default_value = 1.0
        noise.inputs["Roughness"].default_value = 0.5
        noise.inputs["Distortion"].default_value = 0.0
        link(coord.outputs["Object"], noise.inputs["Vector"])
        mask = smooth("Soft field", "Soft field, without speckle", 460, 0,
                      noise.outputs[0], 0.22, 0.78)
        end_x = 700

        if area == "shoulder":
            # Generated normalises each tyre's mesh bounds. Drop the axle
            # coordinate and fade in near the outer quarter of the radius.
            plane = node("ShaderNodeVectorMath", "Profile plane", "Local X/Z profile", 230, -330)
            plane.operation = "MULTIPLY"
            link(coord.outputs["Generated"], plane.inputs[0])
            plane.inputs[1].default_value = (1, 0, 1)
            radius = node("ShaderNodeVectorMath", "Profile radius", "Radius in tyre bounds", 460, -330)
            radius.operation = "DISTANCE"
            link(plane.outputs["Vector"], radius.inputs[0])
            radius.inputs[1].default_value = (0.5, 0, 0.5)
            shoulder = smooth("Shoulder fade", "Outer shoulder fade", 690, -330,
                              radius.outputs["Value"], 0.38, 0.48)
            mask = math_node("Shoulder field", "Restrict to outer rubber", "MULTIPLY", 920, 0,
                             mask, shoulder).outputs[0]
            clear = node("ShaderNodeMath", "Unprinted area", "Protect existing wheel ink", 690, -650)
            clear.operation = "SUBTRACT"
            clear.inputs[0].default_value = 1.0
            link(art_alpha, clear.inputs[1])
            mask = math_node("Unprinted field", "Avoid printed detail", "MULTIPLY", 1150, 0,
                             mask, clear.outputs[0]).outputs[0]
            end_x = 1380
            # Make room for the original overlay after the new colour mix.
            nodes["Mix (Legacy).001"].location = (230, 424)

        colour_control = math_node("Pigment amount", "Pigment mix amount", "MULTIPLY",
                                   end_x, 0, mask, 0.0)
        rough_control = math_node("Roughness delta", "Roughness change", "MULTIPLY",
                                  end_x, -300, mask, 0.0)
        mix = node("ShaderNodeMixRGB", "Pigment mix", "Inherit colour + quiet tint", end_x + 230, 0)
        mix.blend_type = "MIX"
        mix.inputs[2].default_value = tint
        link(colour_control.outputs[0], mix.inputs[0])
        if colour_source is None:
            mix.inputs[1].default_value = colour_in.default_value[:]
        else:
            link(colour_source, mix.inputs[1])
        add = node("ShaderNodeMath", "Roughness sum", "Inherit satin + slight variation", end_x + 230, -300)
        add.operation = "ADD"
        add.use_clamp = True
        link(rough_control.outputs[0], add.inputs[1])
        if rough_source is None:
            add.inputs[0].default_value = rough_in.default_value
        else:
            link(rough_source, add.inputs[0])
        link(mix.outputs[0], colour_in)
        link(add.outputs[0], rough_in)
        return colour_control, rough_control, True

    # Preflight every target, so the sidewall and contact band can be
    # accepted or held together across both nose tyres and both mains.
    prepared = {}
    for name, config in settings.items():
        try:
            material = bpy.data.materials.get(name)
            if name == "M_TJ_HubShade":
                # The earlier outer-recess treatment used object slots.
                # HubShade may still be present in those dormant data slots.
                # Copy before editing the two inner cap users, leaving the
                # source material and the approved outer recess B intact.
                copy = bpy.data.materials.get(inner_copy)
                material = copy if copy is not None else material
                prepared[name] = prepare(name, config, material, exclusive=copy is not None)
                if copy is None and len(prepared[name]) == 3:
                    raise ValueError("Source HubShade already contains a wear edit")
            else:
                prepared[name] = prepare(name, config, material)
        except (ValueError, KeyError, AttributeError) as error:
            prepared.pop(name, None)
            held[name] = str(error)
    rubber = ("M_TJ_Tyre", "M_TJ_ContactBand")
    if any(name in held for name in rubber):
        for name in rubber:
            prepared.pop(name, None)
            held.setdefault(name, "Paired rubber finish held with the other slot")

    for name, plan in prepared.items():
        names, slot, area, tint, pigment, roughness = settings[name]
        isolated = name == "M_TJ_HubShade" and plan[0].name == name
        if isolated:
            copy = plan[0].copy()
            copy.name = inner_copy
            # Build on the unbound copy first, then assign only the original
            # two named object slots. Underlying curve data stays untouched.
            plan = prepare(name, settings[name], copy, check_bindings=False)
        colour_control, rough_control, created = install(plan, settings[name])
        before = [float(n.inputs[1].default_value) for n in (colour_control, rough_control)]
        colour_control.inputs[1].default_value = amount * pigment
        rough_control.inputs[1].default_value = amount * roughness
        after = [float(n.inputs[1].default_value) for n in (colour_control, rough_control)]
        if isolated:
            for obj_name in sorted(names):
                binding = bpy.data.objects[obj_name].material_slots[slot]
                binding.link = 'OBJECT'
                binding.material = copy
        material_name = plan[0].name
        record = {"objects": sorted(names), "slot": slot, "area": area,
                  "pigment_mix": after[0], "roughness_delta": after[1],
                  "tint_linear": list(plan[0].node_tree.nodes[prefix + "Pigment mix"].inputs[2].default_value)}
        if material_name != name:
            record["copied_from"] = name
        if created or before != after:
            record["action"] = "added editable nodes" if created else "adjusted controls"
            changed[material_name] = record
        else:
            unchanged[material_name] = record

    return {"amount": amount, "changed": changed, "held": held, "unchanged": unchanged}
