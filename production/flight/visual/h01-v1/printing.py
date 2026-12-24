"""H01-V1 fixed-wing NO STEP print using the packed r04 matte.

0104 and f02530 resolve the paired rows and the reversed reading direction
on the leading edge. 0771 and f18506 show five outboard, two immediately
inboard and three swept marks per side. The higher shoulder text is omitted.
T01 fields.py supplies provisional scales. Centres follow H01's UV_Wings
plate, with the central pair shifted forward clear of the diagonal break.
"""

from array import array
from math import cos, pi, sin


INK = "TJ • V04 • No-step"
MATERIAL = "M_TJ_V1_SkinWingPrint"
MAPS = ("UV_V1_WingPrintA", "UV_V1_WingPrintB")

# Two copies of the UV projection allow two words on a single broad quad.
# Each entry gives the map, X, absolute Y, angle, matte width and height.
MARKS = (
    (0, -.505, 1.400, pi + .040, .194, .067),
    (0, -1.025, 1.379, pi + .040, .194, .067),
    (1, -1.615, 1.355, pi + .040, .194, .067),
    (0, -2.309, 1.327, pi + .040, .194, .067),
    (1, -3.010, 1.299, pi + .040, .194, .067),
    (0, -1.615, 1.127, pi + .040, .182, .063),
    (1, -3.010, 1.071, pi + .040, .182, .063),
    (0, -.441, 2.140, -.449, .221, .069),
    (0, -1.824, 2.831, -.499, .221, .069),
    (0, -3.107, 3.544, -.517, .221, .069),
)


def _intersects(points):
    """Test the projected polygon against the unit matte, including edge crossings."""
    for axis in zip(*points):
        if max(axis) < 0 or min(axis) > 1:
            return False
    for (x, y), (u, v) in zip(points, points[1:] + points[:1]):
        # Compare the polygon to the square on each edge normal.
        a, b = y - v, u - x
        values = [a * px + b * py for px, py in points]
        if min(values) > max(a, 0) + max(b, 0) or max(values) < min(a, 0) + min(b, 0):
            return False
    return True


def _project(corners, side, mark):
    _, cx, cy, angle, width, height = mark
    c, s = cos(angle), sin(angle)
    result = []
    for u, v in corners:
        # The upper island occupies the upper half of the 8.46 m square.
        x = u * 8.46 - 5.56 - cx
        y = (v - .5) * 8.46 - cy
        # Both original islands use |Y|. Reverse only U on starboard.
        result.append((.5 + side * (c * x + s * y) / width, .5 + (c * y - s * x) / height))
    return result


def _layout(mesh, side):
    source = mesh.uv_layers["UV_Wings"].uv
    layers = [array("f", [-1.0]) * (2 * len(mesh.loops)) for _ in MAPS]
    hits = [0] * len(MARKS)
    for face in mesh.polygons:
        if face.material_index != 0:
            continue
        corners = [tuple(source[i].vector) for i in face.loop_indices]
        if any(v <= .5 for u, v in corners):
            continue
        used = set()
        for index, mark in enumerate(MARKS):
            coords = _project(corners, side, mark)
            if not _intersects(coords):
                continue
            channel = mark[0]
            if channel in used:
                raise ValueError(f"Overlapping wing print projections on face {face.index}")
            used.add(channel)
            hits[index] += 1
            for i, (u, v) in zip(face.loop_indices, coords):
                layers[channel][2 * i] = u
                layers[channel][2 * i + 1] = v
    if not all(hits):
        raise ValueError(f"Incomplete fixed-wing print coverage {hits}")
    return layers, hits


def _add_ink(material, plate):
    tree = material.node_tree
    shader = tree.nodes["Principled BSDF"]
    base = shader.inputs["Base Color"]
    pigment = base.links[0].from_socket

    def node(kind, title, x, y):
        item = tree.nodes.new("ShaderNode" + kind)
        item.label = title
        item.location = (shader.location.x + x, shader.location.y + y)
        return item

    link = tree.links.new
    mask = node("Math", "Wing warnings", -770, -1830)
    mask.operation = "MAXIMUM"
    for index, name in enumerate(MAPS):
        y = -1660 - index * 390
        uv = node("UVMap", name, -1380, y)
        uv.uv_map = name
        sample = node("TexImage", "NO STEP", -1150, y)
        sample.image = plate
        sample.extension = "CLIP"
        sample.interpolation = "Linear"
        link(uv.outputs["UV"], sample.inputs["Vector"])
        link(sample.outputs["Color"], mask.inputs[index])
    density = node("Math", "Stencil density", -550, -1830)
    density.operation = "MULTIPLY"
    density.inputs[1].default_value = .94
    link(mask.outputs[0], density.inputs[0])
    blend = node("MixRGB", "Upper wing print", -290, -1750)
    link(density.outputs[0], blend.inputs[0])
    link(pigment, blend.inputs[1])
    blend.inputs[2].default_value = (.005, .009, .012, 1.)
    link(blend.outputs[0], base)


def apply():
    import bpy

    scene = bpy.context.scene
    if scene.frame_current != 1 or bpy.data.materials.get(MATERIAL):
        raise ValueError("Apply wing printing once at frame 1")
    plate = bpy.data.images[INK]
    if not plate.packed_file or tuple(plate.size) != (1024, 256):
        raise ValueError("Missing H01 r04 lettering matte")
    source = bpy.data.materials["M_TJ_Delta"]
    jobs = []
    for suffix, side in (("L", 1), ("R", -1)):
        obj = scene.objects["SM_TJ_Wing_" + suffix]
        mesh = obj.data
        slot = obj.material_slots[0]
        if mesh.users != 1 or slot.link != "DATA" or slot.material != source:
            raise ValueError(f"Unexpected fixed-wing paint owner on {obj.name}")
        if any(mesh.attributes.get(name) for name in MAPS):
            raise ValueError(f"Wing printing already present on {obj.name}")
        layers, hits = _layout(mesh, side)
        render_uv = next(layer.name for layer in mesh.uv_layers if layer.active_render)
        jobs.append((obj, layers, hits, mesh.uv_layers.active_index, render_uv))

    material = source.copy()
    notes = {}
    try:
        material.name = MATERIAL
        _add_ink(material, plate)
        for obj, layers, hits, active, render_uv in jobs:
            maps = obj.data.uv_layers
            for name, values in zip(MAPS, layers):
                layer = maps.new(name=name, do_init=False)
                layer.uv.foreach_set("vector", values)
            maps.active_index = active
            maps[render_uv].active_render = True
            obj.data.update()
            slot = obj.material_slots[0]
            slot.link = "OBJECT"
            slot.material = material
            notes[obj.name] = {"labels": len(hits), "faces_per_label": hits}
    except Exception:
        # Roll back both sides if the second mesh cannot accept the UVs.
        for obj, _, _, active, render_uv in jobs:
            obj.material_slots[0].link = "DATA"
            maps = obj.data.uv_layers
            for name in MAPS:
                if name in maps:
                    maps.remove(maps[name])
            maps.active_index = active
            maps[render_uv].active_render = True
        bpy.data.materials.remove(material)
        raise
    return {"plate": plate.name, "material": material.name, "uv": list(MAPS),
            "wings": notes, "provisional": "Photo spacing and T01 print scale"}
