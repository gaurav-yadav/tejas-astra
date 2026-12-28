"""Read-only Blender material inventory. Call audit() on the current loaded copy.

Follow a surface binding's material to its image_nodes. Each row identifies a
sampler by group instance names and node name. active_uv refers to the surface's
render_uv. Transforms and other sources describe upstream shader dependencies.
alpha_used means an Alpha output reaches an active output on an assigned material.
"""
from collections import Counter, defaultdict
from pathlib import Path

SURFACES = {"MESH", "CURVE", "SURFACE", "FONT", "META"}
IMAGE_NODES = {"TEX_IMAGE", "TEX_ENVIRONMENT"}
TRANSFORMS = {"MAPPING", "VECTOR_ROTATE", "VECTOR_TRANSFORM"}
PROCEDURAL = {"TEX_NOISE", "TEX_WAVE", "TEX_BRICK", "TEX_CHECKER", "TEX_VORONOI",
              "TEX_GRADIENT", "TEX_GABOR", "TEX_MAGIC", "TEX_WHITE_NOISE", "BEVEL",
              "AMBIENT_OCCLUSION", "VECTOR_CURVE", "FRESNEL", "LAYER_WEIGHT",
              "NEW_GEOMETRY", "WIREFRAME", "POINT_INFO", "OBJECT_INFO", "ATTRIBUTE",
              "VERTEX_COLOR", "TEX_COORD", "UVMAP", "CAMERA", "LIGHT_PATH",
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
    blank_path = not image.filepath.strip()
    if image.packed_files:
        state = "packed"
    elif image.source in {"TILED", "SEQUENCE"}:
        state = "external_sequence_or_tiles_unchecked"
    elif image.source in {"FILE", "MOVIE"}:
        path = None if blank_path else bpy.path.abspath(image.filepath, library=image.library)
        state = "external_present" if path and Path(path).is_file() else "missing"
    else:
        state = "internal"
    return dict(source=image.source, state=state, packed_files=len(image.packed_files),
                colorspace=image.colorspace_settings.name, blank_path=blank_path,
                size=list(image.size), alpha_mode=image.alpha_mode, alpha_used=False)


def _animated(tree):
    data = getattr(tree, "animation_data", None)
    return any(getattr(data, field, None) for field in ("action", "drivers", "nla_tracks"))


def _vector_source(node):
    return (node.type in {"UVMAP", "ATTRIBUTE", "VERTEX_COLOR", "NEW_GEOMETRY", "TANGENT",
                          "NORMAL_MAP", "SCRIPT", "GROUP", "GROUP_INPUT"}
            or node.type.startswith("TEX_") or not node.inputs)


def _walk(stack, *, vector=False, animated_trees=None):
    """Keep the group instance stack across both shader and image Vector walks.

    Mark dead ends in linked Vector chains as unresolved.
    Stop that walk at other textures so their own UVs stay with their samplers.
    """
    seen = set()
    while stack:
        socket, parents = stack.pop()
        key = (socket.as_pointer(), tuple(n.as_pointer() for n in parents))
        if key in seen:
            continue
        seen.add(key)
        links = [link for link in socket.links if not link.is_muted and link.is_valid
                 and getattr(socket, "enabled", True) and getattr(link.from_socket, "enabled", True)]
        if not links and vector:
            yield None, socket, parents
        for link in links:
            node, output = link.from_node, link.from_socket
            context = parents
            if node.mute:
                inputs = [wire.from_socket for wire in node.internal_links if wire.to_socket == output]
            elif node.type == "GROUP" and node.node_tree:
                if node in parents:
                    raise ValueError("Recursive shader graph")
                if animated_trees is not None and _animated(node.node_tree):
                    animated_trees.add(node.node_tree.name)
                context = parents + (node,)
                inputs = [s for end in node.node_tree.nodes
                          if end.type == "GROUP_OUTPUT" and end.is_active_output
                          for s in end.inputs if s.identifier == output.identifier]
            elif node.type == "GROUP_INPUT" and parents:
                context = parents[:-1]
                inputs = [s for s in parents[-1].inputs if s.identifier == output.identifier]
            else:
                yield node, output, parents
                if node.type in {"GROUP", "GROUP_INPUT"} or (vector and _vector_source(node)):
                    continue
                # A linked scale or rotation cannot resolve a missing Vector input.
                inputs = [s for s in node.inputs if s.is_linked or
                          (vector and node.type in TRANSFORMS and s.identifier == "Vector")]
            if not inputs and vector:
                yield None, output, parents
            stack.extend((s, context) for s in inputs)


def image_mapping(node, parents):
    """One sampler instance, even when several nodes share an image datablock."""
    vector = node.inputs["Vector"]
    uv, transforms, other = set(), set(), set()
    unresolved = False
    if not vector.is_linked:
        if node.type == "TEX_IMAGE":
            uv.add("")
        else:
            other.add("environment_coordinates")
    else:
        for source, output, _ in _walk([(vector, parents)], vector=True):
            if source is None or source.type in {"GROUP", "GROUP_INPUT", "SCRIPT"}:
                unresolved = True
            elif source.type == "UVMAP":
                uv.add(source.uv_map)
            elif source.type == "TEX_COORD" and output.identifier == "UV":
                uv.add("")
            elif _vector_source(source):
                other.add(f"{source.type}.{output.identifier}")
            elif source.type != "REROUTE":
                transforms.add(source.type)
    return dict(node=node.name, groups=[p.name for p in parents],
                image=node.image.name if node.image else None, outputs=[],
                extension=getattr(node, "extension", ""), projection=getattr(node, "projection", ""),
                interpolation=getattr(node, "interpolation", ""),
                vector_linked=vector.is_linked, named_uv=sorted(uv - {""}), active_uv="" in uv,
                transforms=sorted(transforms), other_sources=sorted(other),
                unresolved=unresolved or not (uv or other))


def reachable(tree, image_nodes=None, animated_trees=None):
    """Trace active material outputs, crossing only the used group sockets."""
    roots = [n for n in tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output]
    stack = [(s, ()) for n in roots for s in n.inputs if s.is_linked]
    if animated_trees is not None and _animated(tree):
        animated_trees.add(tree.name)
    for node, output, parents in _walk(stack, animated_trees=animated_trees):
        if image_nodes is not None and node.type in IMAGE_NODES:
            key = tuple(p.name for p in parents) + (node.name,)
            if key not in image_nodes:
                image_nodes[key] = image_mapping(node, parents)
            outputs = image_nodes[key]["outputs"]
            if output.identifier not in outputs:
                outputs.append(output.identifier)
                outputs.sort()
        yield node, output


def shader(mat):
    images, coords, procedural, uv, attrs, risks, anchors = (set() for _ in range(7))
    image_nodes, animated_trees = {}, set()
    tree = mat.node_tree
    found = False
    if tree:
        for node, output in reachable(tree, image_nodes, animated_trees):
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
            elif kind == "UVMAP":
                uv.add(node.uv_map)
                if node.from_instancer:
                    risks.add("instancer_uv")
            elif kind == "TEX_COORD":
                coords.add(output.identifier)
                if output.identifier == "UV":
                    uv.add("")
                else:
                    risks.add("non_uv_coordinates")
                if node.object and output.identifier == "Object":
                    anchors.add(node.object.name)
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
            elif kind in TRANSFORMS:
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
        family = "image_plus_procedural" if procedural - {"UVMAP", "TEX_COORD"} else "image"
    else:
        family = "procedural_only" if procedural else "no_texture_detected"
    return dict(family=family, images=sorted(images), coordinates=sorted(coords),
                coordinate_objects=sorted(anchors),
                named_uv=sorted(uv - {""}), active_uv="" in uv, attributes=sorted(attrs),
                procedures=sorted(procedural), mapping_review=sorted(risks),
                image_nodes=[image_nodes[k] for k in sorted(image_nodes)],
                animated_trees=sorted(animated_trees))


def audit(inspect_surface=None):
    """Return the current inventory. Optional inspection sees each temporary evaluated mesh."""
    import bpy

    scene, layer = bpy.context.scene, bpy.context.view_layer
    graph = bpy.context.evaluated_depsgraph_get()
    images = {i.name: image_info(bpy, i) for i in sorted(bpy.data.images, key=lambda i: i.name)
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
            slot_count = max(len(obj.material_slots), len(mesh.materials))
            unused_slots = sum(i not in counts for i in range(slot_count))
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
            row = dict(name=source.name, collections=collections, type=source.type,
                       hide_render=source.hide_render, uv=layers, render_uv=render_uv,
                       bindings=bindings, unused_slots=unused_slots)
            if inspect_surface:
                inspect_surface(source, mesh, row, materials)
            groups[group].append(row)
        finally:
            obj.to_mesh_clear()

    for name, info in materials.items():
        info["users"] = sorted(set(users[name]))
        for sample in info["image_nodes"]:
            if sample["image"] in images and "Alpha" in sample["outputs"]:
                images[sample["image"]]["alpha_used"] = True
    summaries = {}
    for group, objects in groups.items():
        bindings = [item for row in objects for item in row["bindings"]]
        names = sorted({item["material"] for item in bindings if item["material"]})
        used_images = sorted({image for m in names for image in materials[m]["images"]})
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
