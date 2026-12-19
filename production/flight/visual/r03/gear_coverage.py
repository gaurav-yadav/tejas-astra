"""Mac checkpoint 03: extend the r02 gear finish (19d67bde6bbd8be94).

H, AJ, NW, PF and guide 06/10/17 support muted painted surfaces, dark
rubber and limited bright returns. These are provisional artist values.
"""


def apply():
    import bpy

    collections = {"06  |  Nose gear and lights",
                   "07  |  Main gear • left", "08  |  Main gear • right"}
    changed, isolated, held = {}, {}, {}
    objects = list(bpy.data.objects)

    def in_scope(obj):
        names = {collection.name for collection in obj.users_collection}
        return bool(names) and names <= collections

    def sided(parts):
        return {f"SM_TJ_{part}_{side}" for part in parts for side in ("L", "R")}

    def srgb(hex_colour):
        channels = [value / 255 for value in bytes.fromhex(hex_colour)]
        return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                     for c in channels) + (1.0,)

    def satin(roughness, metallic, specular, pigment, bump, colour=None):
        # Keep the parent colour, noise coordinates, artwork and links.
        settings = [
            ("Principled BSDF", "Metallic", metallic),
            ("Principled BSDF", "Specular IOR Level", specular),
            ("Mix (Legacy)", "Factor", pigment),
            ("Noise Texture", "Detail", 1.5),
            ("Map Range", "To Min", roughness[0]),
            ("Map Range", "To Max", roughness[1]),
            ("Bump", "Strength", bump),
            ("Bump", "Distance", 0.00025),
        ]
        viewport = {"metallic": metallic, "roughness": sum(roughness) / 2}
        if colour is not None:
            settings.append(("Color", "Color", colour))
            viewport["diffuse_color"] = colour
        return settings, viewport

    def flat(colour, roughness, metallic, specular):
        settings = [
            ("Principled BSDF", "Metallic", metallic),
            ("Principled BSDF", "Roughness", roughness),
            ("Principled BSDF", "Specular IOR Level", specular),
        ]
        viewport = {"metallic": metallic, "roughness": roughness}
        if colour is not None:
            settings.append(("Principled BSDF", "Base Color", colour))
            viewport["diffuse_color"] = colour
        return settings, viewport

    def sockets(material, settings):
        result = []
        for node_name, socket_name, value in settings:
            node = material.node_tree.nodes.get(node_name)
            if node is None:
                raise ValueError(f"Missing node {node_name}")
            socket = (node.outputs if node.type == 'RGB' else node.inputs).get(socket_name)
            if socket is None or (node.type != 'RGB' and socket.is_linked):
                raise ValueError(f"Unavailable editable socket {node_name}/{socket_name}")
            result.append((f"{node_name}/{socket_name}", socket, value))
        return result

    def select(name, object_count, slot_count, targets=None, copy_name=None):
        material = bpy.data.materials.get(name)
        if material is None or material.node_tree is None:
            raise ValueError("Parent material or tree missing")
        bindings = [(obj, i) for obj in objects
                    for i, slot in enumerate(obj.material_slots)
                    if slot.material == material]
        if copy_name:
            if bpy.data.materials.get(copy_name):
                raise ValueError("Isolated material name already exists")
            bindings = [(obj, i) for obj, i in bindings if obj.name in targets]
        names = {obj.name for obj, _ in bindings}
        if (len(names) != object_count or len(bindings) != slot_count
                or (targets is not None and names != targets)
                or any(not in_scope(obj) for obj, _ in bindings)):
            raise ValueError(f"Unexpected gear assignment: {sorted(names)}")
        # Dedicated materials may be tuned in place only if no outside
        # object also references the underlying data slot.
        if copy_name is None and any(
            not in_scope(obj) and any(m == material for m in getattr(obj.data, "materials", ()))
            for obj in objects
        ):
            raise ValueError("Material is shared by data outside groups 06–08")
        if name == "M_TJ_DoorDigits":
            nodes = material.node_tree.nodes
            uv = nodes.get("UV Map")
            image_node = nodes.get("Image Texture")
            overlay = nodes.get("Mix (Legacy).001")
            if (uv is None or uv.uv_map != "UV_Covers"
                    or image_node is None or image_node.image is None
                    or image_node.image.name != "TJ • Covers • LA-5097"
                    or not image_node.image.packed_file or overlay is None
                    or len(overlay.inputs["Factor"].links) != 1
                    or overlay.inputs["Factor"].links[0].from_node != image_node
                    or overlay.inputs["Factor"].links[0].from_socket.name != "Alpha"
                    or any(obj.data.uv_layers.get("UV_Covers") is None for obj, _ in bindings)):
                raise ValueError("Inherited Covers image/UV/alpha differs from parent")
        return material, bindings

    def prepare(name, count, slots_count, finish, targets=None, copy_name=None):
        try:
            material, bindings = select(name, count, slots_count, targets, copy_name)
            settings, viewport = finish
            sockets(material, settings)
        except (ValueError, KeyError, AttributeError) as error:
            held[name] = str(error)
            return None
        return material, bindings, settings, viewport, copy_name

    def commit(plan):
        if plan is None:
            return
        source, bindings, settings, viewport, copy_name = plan
        material = source
        if copy_name is not None:
            material = source.copy()
            material.name = copy_name
        edits = {}
        for key, socket, value in sockets(material, settings):
            before = tuple(socket.default_value) if isinstance(value, tuple) else socket.default_value
            socket.default_value = value
            after = tuple(socket.default_value) if isinstance(value, tuple) else socket.default_value
            if after != before:
                edits[key] = value
        for prop, value in viewport.items():
            setattr(material, prop, value)
        if copy_name is not None:
            for obj, index in bindings:
                slot = obj.material_slots[index]
                slot.link = 'OBJECT'
                slot.material = material
            isolated[material.name] = {
                "source": source.name,
                "slots": len(bindings),
                "objects": sorted({obj.name for obj, _ in bindings}),
            }
        if edits:
            changed[material.name] = {"slots": len(bindings), "inputs": edits}

    # Same restrained satin colour on both kinds of moving side skin.
    # The 97 alpha overlay remains in its original graph on both main covers.
    door_finish = satin((0.40, 0.56), 0.0, 0.34, 0.115, 0.065, srgb("6b7882"))
    doors = prepare("M_TJ_DoorPaint", 8, 8, door_finish,
                    sided(("FrontDoor", "FrontStep", "FrontLeaf", "MainLeaf")))
    digits = prepare("M_TJ_DoorDigits", 2, 2, door_finish, sided(("MainDoor",)))
    if doors is not None and digits is not None:
        commit(doors)
        commit(digits)
    else:
        held["Door skins"] = "Paired finish held together"

    # The existing cuffs already contain their short polished lower bands.
    # Calm the remaining cast supports while retaining their inherited tint.
    commit(prepare("M_TJ_Cast", 16, 16,
                   satin((0.40, 0.56), 0.0, 0.43, 0.115, 0.075)))
    commit(prepare("M_TJ_InsertMetal", 8, 8, flat(None, 0.46, 0.28, 0.46)))

    # Distinguish backs, lip returns and depth in the open bays by material
    # response. The modest lift in the shaded lining lets lighting do the
    # work. Existing wear/relief stays intact; no shadow or scuff baking.
    commit(prepare("M_TJ_Lining", 33, 44, flat((0.145, 0.184, 0.210, 1.0), 0.53, 0.0, 0.39)))
    commit(prepare("M_TJ_LiningLip", 25, 25,
                   flat((0.248, 0.291, 0.315, 1.0), 0.49, 0.03, 0.40)))
    commit(prepare("M_TJ_BayShadow", 6, 6,
                   flat((0.080, 0.111, 0.132, 1.0), 0.58, 0.0, 0.38)))
    commit(prepare("M_TJ_WellRelief", 2, 2,
                   flat((0.165, 0.196, 0.218, 1.0), 0.52, 0.0, 0.44)))

    # Object-level copies keep the exterior/cockpit users of the shared
    # materials isolated. Only existing, explicitly named gear slots move.
    hardware = sided(("FrontDoor", "FrontDoorInset", "FrontStep", "FrontLeaf",
                      "FrontLeafInset", "MainPad", "MainLeaf", "MainLeafInset",
                      "MainDoor", "MainDoorInset", "MainCoverReturn0", "MainCoverReturn2"))
    commit(prepare("M_TJ_Hardware", 24, 24,
                   satin((0.36, 0.54), 0.45, 0.41, 0.11, 0.065),
                   hardware, "M_TJ_V03_GearHardware"))
    polish = sided(("FrontBoss", "FrontCentreCap", "MainLink", "MainLinkUpper", "MainCentreCap"))
    polish |= {"SM_TJ_FrontBrace", *(f"SM_TJ_NoseBand{i}" for i in (0, 2, 3, 4))}
    commit(prepare("M_TJ_Piston", 15, 15,
                   satin((0.19, 0.34), 0.82, 0.46, 0.07, 0.032),
                   polish, "M_TJ_V03_GearMetal"))
    nose_insets = sided(("FrontInset",)) | {
        f"SM_TJ_HubInset1_{i}_{side}" for i in range(8) for side in ("L", "R")
    }
    commit(prepare("M_TJ_Break", 18, 18,
                   flat((0.048, 0.066, 0.082, 1.0), 0.54, 0.0, 0.41),
                   nose_insets, "M_TJ_V03_NoseInset"))

    # Approved main/nose faces, new rim, B recess/inset, matte tyre/contact
    # bands and the short polished-band masks already provide coverage.
    return {"changed": changed, "isolated": isolated, "held": held}
