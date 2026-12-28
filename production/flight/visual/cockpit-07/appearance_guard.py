"""Fingerprint assigned shader values and shared node groups outside the pilot set."""
import hashlib
import json


def fingerprint(scene, pilot_names):
    """Check colour sources, socket defaults, common operations and ramp stops.

    A scoped check on the source materials, not a full serialization of Blender.
    Count every object slot in the scene, including hidden variants.
    """
    import bpy

    def encode(data):
        return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()

    def value(socket):
        raw = getattr(socket, "default_value", None)
        if isinstance(raw, bpy.types.ID):
            return raw.name
        if raw is None or isinstance(raw, (int, float, str)):
            return raw
        return list(raw)

    def settings(node):
        keys = ("operation", "blend_type", "data_type", "uv_map", "attribute_name",
                "attribute_type", "interpolation", "use_clamp", "projection", "extension",
                "noise_dimensions", "space", "vector_type", "distribution", "mute",
                "is_active_output", "target", "direction_type", "use_clamp_result")
        info = {k: getattr(node, k) for k in keys if hasattr(node, k)}
        info["type"] = node.bl_idname
        info["image"] = getattr(getattr(node, "image", None), "name", None)
        info["group"] = getattr(getattr(node, "node_tree", None), "name", None)
        info["inputs"] = [(s.identifier, value(s)) for s in node.inputs if not s.is_linked]
        if node.type in ("VALUE", "RGB"):
            info["constants"] = [value(s) for s in node.outputs]
        if hasattr(node, "color_ramp"):
            ramp = node.color_ramp
            info["ramp"] = [ramp.color_mode, ramp.hue_interpolation, ramp.interpolation,
                            [(stop.position, list(stop.color)) for stop in ramp.elements]]
        return info

    result = {}

    def walk(tree, key):
        if not tree or key in result:
            return
        nodes = {n.name: settings(n) for n in tree.nodes}
        links = sorted((w.from_node.name, w.from_socket.identifier,
                        w.to_node.name, w.to_socket.identifier, w.is_muted) for w in tree.links)
        result[key] = encode([nodes, links])
        for node in tree.nodes:
            if node.type == "GROUP" and node.node_tree:
                walk(node.node_tree, "group/" + node.node_tree.name)

    materials = {s.material for o in scene.objects if o.name not in pilot_names
                 for s in o.material_slots if s.material}
    for mat in materials:
        result["base/" + mat.name] = encode([list(mat.diffuse_color), mat.roughness, mat.metallic])
        walk(mat.node_tree, "material/" + mat.name)
    return result


def verify(original, current):
    different = sorted(k for k in original.keys() | current.keys() if original.get(k) != current.get(k))
    if different:
        raise ValueError("Outside-pilot shader mismatch: " + ", ".join(different[:10]))
    return {"materials": sum(k.startswith("base/") for k in current),
            "trees": sum(k.startswith("material/") for k in current),
            "groups": sum(k.startswith("group/") for k in current),
            "sha256": hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()}
