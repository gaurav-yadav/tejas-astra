"""Q1 • Blender 5.1.1 background reopen snapshot. Run from the project root.
Use --disable-autoexec before the isolated blend and --python-exit-code 1
before --python production/flight/visual/mk1-exterior/audit.py -- <label>.
Compare two reports by name, including removed keys. No acceptance thresholds.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import sys

import bmesh
import bpy
import numpy as np


def paths():
    project = Path(__file__).resolve().parents[4]
    if Path.cwd().resolve() != project or not bpy.app.background or bpy.app.version != (5, 1, 1):
        raise ValueError("Run background Blender 5.1.1 from the project root")
    if not bpy.data.filepath or bpy.data.is_dirty:
        raise ValueError("Reopen a saved copy first")
    label, = sys.argv[sys.argv.index("--") + 1:]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", label):
        raise ValueError("Expected one short alphanumeric label with optional - or _")
    base = project / ".research/mk1-exterior"
    tests = base / "tests"
    source = Path(bpy.data.filepath).resolve(strict=True)
    if (base.resolve(strict=True) != base or tests.resolve(strict=True) != tests
            or not tests.is_dir() or not source.is_relative_to(base)
            or source.suffix.lower() != ".blend" or not source.is_file()):
        raise ValueError("Expected local H01-V1 blend and tests directory")
    target = tests / f"{label}-audit.json"
    if os.path.lexists(target):
        raise FileExistsError(target)
    return source, target


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def sig(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def name(item):
    return item.name if item is not None else None


def values(item):
    """Stable scalar RNA settings, arrays and referenced IDs, without UI pointers."""
    result = {}
    for prop in item.bl_rna.properties:
        key = prop.identifier
        if prop.is_readonly or prop.type == "COLLECTION":
            continue
        val = getattr(item, key)
        if prop.type == "POINTER":
            if isinstance(val, bpy.types.ID):
                result[key] = val.name
        elif isinstance(val, set):
            result[key] = sorted(val)
        elif getattr(prop, "is_array", False):
            result[key] = list(val)
        else:
            result[key] = val
    return result


def buffer(seq, key, width, dtype="f"):
    data = np.empty(width * len(seq), dtype=dtype)
    if len(seq):
        seq.foreach_get(key, data)
    if dtype == "f" and not np.isfinite(data).all():
        raise ValueError(f"Non-finite mesh {key}")
    return hashlib.sha256(data.tobytes()).hexdigest()


def geometry(mesh):
    return sig([
        buffer(mesh.vertices, "co", 3),
        buffer(mesh.edges, "vertices", 2, "i"),
        buffer(mesh.edges, "use_edge_sharp", 1, "?"),
        buffer(mesh.loops, "vertex_index", 1, "i"),
        buffer(mesh.polygons, "loop_start", 1, "i"),
        buffer(mesh.polygons, "use_smooth", 1, "?"),
        buffer(mesh.corner_normals, "vector", 3),
    ])


def topology(mesh):
    # Local raw mesh only. Boundary edges are expected on open decal sheets.
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        seen = set()
        islands = 0
        for vertex in bm.verts:
            if vertex in seen:
                continue
            islands += 1
            stack = [vertex]
            while stack:
                v = stack.pop()
                if v in seen:
                    continue
                seen.add(v)
                stack.extend(edge.other_vert(v) for edge in v.link_edges)
        boundary = sum(e.is_boundary for e in bm.edges)
        wire = sum(e.is_wire for e in bm.edges)
        multi = sum(len(e.link_faces) > 2 for e in bm.edges)
        isolated = sum(not v.link_edges for v in bm.verts)
        winding = sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
        closed = bool(bm.faces) and not (boundary or wire or multi or isolated or winding)
        return dict(vertices=len(bm.verts), edges=len(bm.edges), polygons=len(bm.faces),
                    triangles=sum(len(f.verts) - 2 for f in bm.faces), islands=islands,
                    boundary_edges=boundary, wire_edges=wire, multi_face_edges=multi,
                    nonmanifold_edges=boundary + wire + multi, inconsistent_winding=winding,
                    isolated_vertices=isolated, zero_area_faces=sum(f.calc_area() <= 1e-17 for f in bm.faces),
                    zero_length_edges=sum(e.calc_length() <= 1e-12 for e in bm.edges),
                    signed_volume=bm.calc_volume(signed=True) if closed else None)
    finally:
        bm.free()


def curve_data(data):
    return sig([values(data), [
        [values(s), [values(p) for p in s.points], [values(p) for p in s.bezier_points]]
        for s in data.splines
    ]])


def fcurve(curve):
    record = dict(path=curve.data_path, index=curve.array_index,
                  settings=values(curve), group=name(curve.group),
                  keys=[values(p) for p in curve.keyframe_points],
                  samples=[list(p.co) for p in curve.sampled_points],
                  modifiers=[values(m) for m in curve.modifiers])
    if curve.driver:
        driver = curve.driver
        record["driver"] = [values(driver), [
            [values(v), [values(t) for t in v.targets]] for v in driver.variables
        ]]
    return record


def action_data(action):
    channels = []
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                channels.append([layer.name, bag.slot_handle, [fcurve(f) for f in bag.fcurves]])
    return dict(digest=sig([values(action), [values(l) for l in action.layers], channels]),
                slots={str(s.handle): s.identifier for s in action.slots},
                curves=sum(len(c) for _, _, c in channels),
                keys=sum(len(f["keys"]) for _, _, curves in channels for f in curves),
                paths=sorted({f["path"] for _, _, curves in channels for f in curves}))


def animation(block, owner, state):
    anim = getattr(block, "animation_data", None)
    if anim is None:
        return
    def binding(item):
        return [name(item.action), item.action_slot_handle if item.action else None]

    def strip_data(strip):
        return [values(strip), binding(strip), [fcurve(f) for f in strip.fcurves],
                [strip_data(child) for child in strip.strips]]

    state["owners"][owner] = dict(
        active=binding(anim), settings=values(anim),
        drivers=[sig(fcurve(f)) for f in anim.drivers],
        nla=[[values(track), [strip_data(s) for s in track.strips]] for track in anim.nla_tracks])


def socket_data(socket):
    default = getattr(socket, "default_value", None)
    if isinstance(default, bpy.types.ID):
        default = default.name
    elif default is not None and not isinstance(default, (int, float, str)):
        default = list(default)
    return [socket.identifier, socket.name, socket.enabled, default]


def inspect_tree(tree, owner, state):
    if tree is None:
        return
    animation(tree, owner, state)
    nodes = {}
    emissions = {}
    for node in tree.nodes:
        inputs = [socket_data(s) for s in node.inputs]
        outputs = [socket_data(s) for s in node.outputs]
        settings = values(node)
        for key in ("image", "node_tree", "object"):
            if hasattr(node, key):
                settings[key] = name(getattr(node, key))
        for key in ("location", "width", "height", "select", "show_options", "show_preview"):
            settings.pop(key, None)
        if hasattr(node, "color_ramp"):
            ramp = node.color_ramp
            settings["ramp"] = [values(ramp), [[e.position, list(e.color)] for e in ramp.elements]]
        if hasattr(node, "mapping") and hasattr(node.mapping, "curves"):
            settings["mapping_curves"] = [[values(p) for p in c.points] for c in node.mapping.curves]
        if hasattr(node, "image_user"):
            settings["image_user"] = values(node.image_user)
        nodes[node.name] = sig([node.bl_idname, settings, inputs, outputs])
        if node.type in {"EMISSION", "BACKGROUND"}:
            emissions[node.name] = inputs
        elif node.type == "BSDF_PRINCIPLED":
            emissions[node.name] = [s for s in inputs if s[1].startswith("Emission")]
    links = sorted([l.from_node.name, l.from_socket.identifier, l.to_node.name,
                    l.to_socket.identifier, l.is_muted] for l in tree.links)
    state["trees"][owner] = dict(digest=sig([nodes, links]), nodes=nodes, links=links)
    if emissions:
        state["emission"][owner] = dict(digest=sig(emissions), sockets=emissions)


def layer_data(layer):
    return dict(exclude=layer.exclude, hide=layer.hide_viewport, holdout=layer.holdout,
                indirect_only=layer.indirect_only,
                children={c.name: layer_data(c) for c in layer.children})


def inspect_object(obj, state):
    key = obj.name
    state["objects"][key] = dict(type=obj.type, data=name(obj.data), parent=name(obj.parent),
                                 parent_type=obj.parent_type, bone=obj.parent_bone,
                                 collections=sorted(c.name for c in obj.users_collection),
                                 modifiers=[[m.name, m.type] for m in obj.modifiers],
                                 constraints=[values(c) for c in obj.constraints])
    # Disabled objects may have stale world matrices. Preserve their actual channels too.
    transform = {attr: list(getattr(obj, attr)) for attr in (
        "location", "rotation_euler", "rotation_quaternion", "rotation_axis_angle", "scale",
        "delta_location", "delta_rotation_euler", "delta_rotation_quaternion", "delta_scale")}
    transform["mode"] = obj.rotation_mode
    for attr in ("matrix_parent_inverse", "matrix_basis", "matrix_world"):
        transform[attr] = [list(row) for row in getattr(obj, attr)]
    state["transforms"][key] = sig(transform)
    state["visibility"][key] = {k: getattr(obj, k) for k in (
        "hide_viewport", "hide_render", "hide_select", "visible_camera", "visible_shadow",
        "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter")}
    state["materials"][key] = [[slot.link, name(slot.material)] for slot in obj.material_slots]
    data = obj.data
    if obj.type == "MESH":
        state["geometry"][key] = geometry(data)
        state["face_slots"][key] = buffer(data.polygons, "material_index", 1, "i")
        state["uv"][key] = dict(active=name(data.uv_layers.active), layers=[
            [layer.name, layer.active_render, buffer(layer.uv, "vector", 2)]
            for layer in data.uv_layers])
        state["topology"][key] = topology(data)
    elif obj.type in {"CURVE", "SURFACE", "FONT"}:
        state["geometry"][key] = curve_data(data)
        state["face_slots"][key] = sig([s.material_index for s in data.splines])
    elif obj.type in {"LIGHT", "CAMERA"}:
        state["lighting"][key] = values(data)


def survey():
    scene = bpy.context.scene
    if "TJ • Root" not in scene.objects:
        raise ValueError("Missing Tejas scene root")
    if bpy.data.libraries:
        raise ValueError("Linked libraries can collide in name-keyed reports")
    state = {k: {} for k in (
        "objects", "transforms", "visibility", "geometry", "face_slots", "uv", "topology",
        "materials", "lighting", "trees", "emission", "owners", "packed", "images")}
    state["timeline"] = dict(start=scene.frame_start, end=scene.frame_end, current=scene.frame_current,
                             subframe=scene.frame_subframe, fps=scene.render.fps, fps_base=scene.render.fps_base,
                             markers=sorted([m.frame, m.name, name(m.camera)] for m in scene.timeline_markers))
    state["scene"] = dict(name=scene.name, camera=name(scene.camera), world=name(scene.world),
                          hardware=scene.get("Hardware study"), study=scene.get("Mac study"),
                          layer=bpy.context.view_layer.name,
                          render=scene.render.engine, view=values(scene.view_settings),
                          objects=sorted(o.name for o in scene.objects))
    state["layers"] = {v.name: layer_data(v.layer_collection) for v in scene.view_layers}
    state["pair_excluded"] = bpy.context.view_layer.layer_collection.children[
        "01  •  Tejas Mk1"].children["10  |  Tank pair"].exclude
    state["collections"] = {c.name: [c.hide_viewport, c.hide_render] for c in bpy.data.collections}
    state["actions"] = {a.name: action_data(a) for a in bpy.data.actions}
    state["lights"] = {light.name: values(light) for light in bpy.data.lights}
    state["worlds"] = {world.name: values(world) for world in bpy.data.worlds}
    for prop in bpy.data.bl_rna.properties:
        if prop.type != "COLLECTION":
            continue
        for block in getattr(bpy.data, prop.identifier):
            owner = f"{prop.identifier}/{block.name}"
            if isinstance(block, bpy.types.NodeTree):
                inspect_tree(block, owner, state)
            else:
                animation(block, owner, state)
                inspect_tree(getattr(block, "node_tree", None), owner + "/node_tree", state)
    state["material_digests"] = {
        m.name: sig([values(m), state["trees"].get("materials/" + m.name + "/node_tree")])
        for m in bpy.data.materials}
    for obj in bpy.data.objects:
        inspect_object(obj, state)
    # A copied surface material can raise an image's Blender user count
    # without changing the image or how it is stored. Record every binding.
    bindings = {}
    for mat in bpy.data.materials:
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                if getattr(node, "image", None):
                    bindings.setdefault(node.image.name, []).append(mat.name)
    state["image_materials"] = {k: sorted(v) for k,v in bindings.items()}
    for image in bpy.data.images:
        hashes = [hashlib.sha256(p.packed_file.data).hexdigest() for p in image.packed_files]
        if hashes:
            state["packed"][image.name] = hashes[0] if len(hashes) == 1 else hashes
        state["images"][image.name] = [image.source, image.filepath, image.colorspace_settings.name,
                                      image.alpha_mode, image.users]
    state["external_dependencies"] = sorted(bpy.utils.blend_paths(absolute=False, packed=False, local=True))
    state["libraries"] = sorted(lib.filepath for lib in bpy.data.libraries)
    state["unpacked"] = sorted(i.name for i in bpy.data.images if i.users and
                               i.source in {"FILE", "TILED", "MOVIE", "SEQUENCE"} and not i.packed_files)
    return state


def main():
    source, target = paths()
    digest = sha(source)
    state = survey()
    state.update(source=digest, file=str(source.relative_to(Path.cwd())), script=sha(Path(__file__)),
                 blender=bpy.app.version_string)
    payload = json.dumps(state, ensure_ascii=False, sort_keys=True, indent=1, allow_nan=False) + "\n"
    if paths() != (source, target) or sha(source) != digest:
        raise RuntimeError("Source or destination changed during audit")
    with target.open("x", encoding="utf-8") as stream:
        stream.write(payload)
    print(target, len(state["objects"]), "objects", len(state["actions"]), "actions")


if __name__ == "__main__":
    main()
