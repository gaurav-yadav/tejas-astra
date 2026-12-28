"""Read-only Blender material inventory. Call audit() on the current loaded copy."""
from collections import Counter, defaultdict
from pathlib import Path

SURFACES = {"MESH", "CURVE", "SURFACE", "FONT", "META"}
IMAGE_NODES = {"TEX_IMAGE", "TEX_ENVIRONMENT"}
PROCEDURAL = {"TEX_NOISE", "TEX_WAVE", "TEX_BRICK", "TEX_CHECKER", "TEX_VORONOI",
              "TEX_GRADIENT", "TEX_GABOR", "TEX_MAGIC", "TEX_WHITE_NOISE", "BEVEL",
              "AMBIENT_OCCLUSION", "VECTOR_CURVE", "FRESNEL", "LAYER_WEIGHT",
              "NEW_GEOMETRY", "WIREFRAME", "POINT_INFO", "OBJECT_INFO", "ATTRIBUTE",
              "VERTEX_COLOR", "TEX_COORD", "UV_MAP", "CAMERA", "LIGHT_PATH",
              "TEX_SKY", "TEX_IES", "SCRIPT"}


def group_name(collections):
    """Keep the mixed cockpit and canopy collection separate from dedicated cabin parts."""
    if len(collections) != 1:
        return "shared_or_unassigned"
    name = collections[0]
    if name.startswith(("Review", "Studio")):
        return "presentation"
    if name.startswith("03  |  Cockpit and canopy"):
        return "cockpit_and_canopy"
    if name.startswith(("11A", "11B", "11C", "11D", "11E", "11F",
                        "H01 • 01", "H01 • 02")):
        return "cockpit"
    if name.startswith(("H01 • 03", "H01 • 04")) or name[:2].isdigit():
        return "exterior"
    return "other"


def image_info(bpy, image):
    if image.packed_files:
        state = "packed"
    elif image.source in {"TILED", "SEQUENCE"}:
        state = "external_sequence_or_tiles_unchecked"
    elif image.source in {"FILE", "MOVIE"}:
        path = bpy.path.abspath(image.filepath, library=image.library)
        state = "external_present" if path and Path(path).is_file() else "missing"
    else:
        state = "internal"
    return dict(source=image.source, state=state, packed_files=len(image.packed_files),
                colorspace=image.colorspace_settings.name)


def reachable(tree):
    """Trace linked inputs of active material outputs, crossing only used group sockets."""
    roots = [n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output]
    stack = [(s, ()) for n in roots for s in n.inputs if s.is_linked]
    seen = set()
    while stack:
        socket, parents = stack.pop()
        key = (socket.as_pointer(), tuple(n.as_pointer() for n in parents))
        if key in seen:
            continue
        seen.add(key)
        for link in socket.links:
            if link.is_muted or not link.is_valid:
                continue
            node, output = link.from_node, link.from_socket
            if node.mute:
                stack.extend((wire.from_socket, parents) for wire in node.internal_links
                             if wire.to_socket == output)
            elif node.type == "GROUP" and node.node_tree:
                if node in parents:
                    raise ValueError("Recursive shader graph")
                for end in node.node_tree.nodes:
                    if end.type == "GROUP_OUTPUT" and end.is_active_output:
                        stack.extend((s, parents + (node,)) for s in end.inputs
                                     if s.identifier == output.identifier)
            elif node.type == "GROUP_INPUT" and parents:
                stack.extend((s, parents[:-1]) for s in parents[-1].inputs
                             if s.identifier == output.identifier)
            else:
                yield node, output
                stack.extend((s, parents) for s in node.inputs if s.is_linked)


def shader(mat):
    images, coords, procedural, uv, attrs, risks = (set() for _ in range(6))
    tree = mat.node_tree
    found = False
    if tree:
        for node, output in reachable(tree):
            found = True
            kind = node.type
            if kind in PROCEDURAL:
                procedural.add(kind)
            if kind in IMAGE_NODES:
                if node.image:
                    images.add(node.image.name)
                else:
                    risks.add("empty_image_node")
                if not node.inputs["Vector"].is_linked:
                    if kind == "TEX_IMAGE":
                        uv.add("")
                    else:
                        risks.add("environment_coordinates")
                if getattr(node, "projection", "FLAT") != "FLAT":
                    risks.add("nonflat_projection")
            elif kind == "UV_MAP":
                uv.add(node.uv_map)
                if node.from_instancer:
                    risks.add("instancer_uv")
            elif kind == "TEX_COORD":
                coords.add(output.identifier)
                if output.identifier == "UV":
                    uv.add("")
                else:
                    risks.add("non_uv_coordinates")
                if node.object:
                    risks.add("coordinate_object")
            elif kind == "ATTRIBUTE":
                if node.attribute_type == "GEOMETRY" and node.attribute_name:
                    attrs.add(node.attribute_name)
                else:
                    risks.add("external_attribute")
            elif kind == "VERTEX_COLOR":
                if node.layer_name:
                    attrs.add(node.layer_name)
                risks.add("vertex_color")
            elif kind in {"MAPPING", "VECTOR_ROTATE", "VECTOR_TRANSFORM"}:
                risks.add("mapping_transform")
            elif kind in {"SCRIPT", "GROUP"}:
                risks.add("unresolved_shader")
            elif kind == "NORMAL_MAP" and node.space == "TANGENT":
                uv.add(node.uv_map)
            elif kind == "TANGENT" and node.direction_type == "UV_MAP":
                uv.add(node.uv_map)
    if not found or risks.intersection({"empty_image_node", "unresolved_shader"}):
        family = "unresolved"
    elif images:
        family = "image_plus_procedural" if procedural - {"UV_MAP", "TEX_COORD"} else "image"
    else:
        family = "procedural_only" if procedural else "no_texture_detected"
    return dict(family=family, images=sorted(images), coordinates=sorted(coords),
                named_uv=sorted(uv - {""}), active_uv="" in uv, attributes=sorted(attrs),
                procedures=sorted(procedural), mapping_review=sorted(risks))


def audit():
    """Return a JSON-ready current-frame inventory, without changing or saving the file."""
    import bpy

    scene, layer = bpy.context.scene, bpy.context.view_layer
    graph = bpy.context.evaluated_depsgraph_get()
    images = {i.name: image_info(bpy, i) for i in bpy.data.images
              if i.type not in {"RENDER_RESULT", "COMPOSITING"}}
    materials, users, groups = {}, defaultdict(list), defaultdict(list)
    for source in sorted(scene.objects, key=lambda o: o.name):
        if source.type not in SURFACES or not source.visible_get(view_layer=layer):
            continue
        obj = source.evaluated_get(graph)
        mesh = obj.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
        try:
            if mesh is None:
                raise ValueError(f"No evaluated mesh for {source.name}")
            collections = sorted(c.name for c in source.users_collection)
            group = group_name(collections)
            layers = sorted(u.name for u in mesh.uv_layers)
            render_uv = next((u.name for u in mesh.uv_layers if u.active_render), None)
            attrs = {a.name for a in mesh.attributes}
            counts = Counter(face.material_index for face in mesh.polygons)
            bindings = []
            for index, faces in sorted(counts.items()):
                # Evaluated data slots can include material additions from modifiers.
                slot = obj.material_slots[index] if index < len(obj.material_slots) else None
                override = slot is not None and slot.link == "OBJECT"
                data_mat = mesh.materials[index] if index < len(mesh.materials) else None
                mat = slot.material if override else data_mat
                use = dict(slot=index, faces=faces, override=override, material=mat.name if mat else None)
                bindings.append(use)
                if not mat:
                    use["issues"] = ["no_material"]
                    continue
                if mat.name not in materials:
                    materials[mat.name] = shader(mat)
                info = materials[mat.name]
                users[mat.name].append(source.name)
                issues = ["missing_uv:" + key for key in info["named_uv"] if key not in layers]
                if info["active_uv"] and not render_uv:
                    issues.append("no_render_uv")
                issues.extend("missing_attribute:" + key for key in info["attributes"] if key not in attrs)
                issues.extend("missing_image:" + key for key in info["images"]
                              if key not in images or images[key]["state"] == "missing")
                if issues:
                    use["issues"] = issues
            groups[group].append(dict(name=source.name, collections=collections, type=source.type,
                                      hide_render=source.hide_render, uv=layers, render_uv=render_uv,
                                      bindings=bindings))
        finally:
            obj.to_mesh_clear()

    for name, info in materials.items():
        info["users"] = sorted(set(users[name]))
    summaries = {}
    for group, objects in groups.items():
        bindings = [item for row in objects for item in row["bindings"]]
        names = {item["material"] for item in bindings if item["material"]}
        used_images = {image for m in names for image in materials[m]["images"]}
        summaries[group] = dict(
            surfaces=len(objects), surfaces_without_uv=sum(not row["uv"] for row in objects),
            surfaces_with_issues=sum(any(b.get("issues") for b in row["bindings"]) for row in objects),
            used_slots=len(bindings), object_linked_slots=sum(b["override"] for b in bindings),
            distinct_materials=len(names), families=dict(Counter(materials[m]["family"] for m in names)),
            image_states=dict(Counter(images.get(i, {}).get("state", "missing") for i in used_images)),
            mapping_review=dict(Counter(k for m in names for k in materials[m]["mapping_review"])))
    return dict(blender=bpy.app.version_string, frame=scene.frame_current, view_layer=layer.name,
                scope="Visible evaluated surfaces in the current view layer, without instance expansion. "
                      "Material users require assigned faces. Image inventory covers the loaded file. "
                      "Flags identify inspection candidates only. Runtime behaviour remains unverified.",
                summary=summaries, groups=dict(groups), materials=materials, images=images)
