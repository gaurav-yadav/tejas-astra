"""V15 upper wing root lettering. MoD LA5018-first and AFP Dubai 20251120.

Five plus two beside the red line, corroborated by LA-5021 at 12:51.
Spacing and size are art estimates. Keep H01's three swept prints in place.
"""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path


def _printing():
    path = Path(__file__).resolve().parents[1] / "h01-v1" / "printing.py"
    spec = spec_from_file_location("h01_printing", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# H01 channel, root X, absolute Y, local line slope angle. The last outer
# matte fits just below the 1.180 row to avoid a third projection on face 162.
LABELS = (
    (0, -.803, 1.264, .039),
    (1, -1.254, 1.245, .032),
    (0, -1.880, 1.225, .032),
    (1, -2.430, 1.215, .033),
    (0, -3.240, 1.147, .033),
    (0, -1.880, 1.024, .032),
    (1, -2.830, .995, .033),
)
WIDTH, HEIGHT = .167, .058


def _project(points, side, label):
    _, cx, cy, angle = label
    c, s = cos(pi + angle), sin(pi + angle)
    coords = []
    for point in points:
        x, y = point.x - cx, side * point.y - cy
        # Folding Y onto the port side requires reversing U alone on the right.
        coords.append((.5 + side * (c*x + s*y) / WIDTH, .5 + (c*y - s*x) / HEIGHT))
    return coords


def _plan(wing, root, side, printing):
    mesh = wing.data
    assert mesh.users == 1 and wing.parent == root and wing.mode == "OBJECT"
    assert wing.material_slots[0].material.name == printing.MATERIAL
    existing = {layer.name for layer in mesh.uv_layers if layer.name.startswith("UV_V1_WingPrint")}
    assert len(existing) == 2 and existing == set(printing.MAPS), wing.name
    maps = [mesh.uv_layers[name] for name in printing.MAPS]
    island = mesh.uv_layers["UV_Wings"].uv
    transform = root.matrix_world.inverted() @ wing.matrix_world
    vertices = [transform @ vertex.co for vertex in mesh.vertices]
    edits = {}
    hits = [[] for _ in LABELS]
    registration = {}
    for face in mesh.polygons:
        if face.material_index or any(island[i].vector[1] <= .5 for i in face.loop_indices):
            continue
        points = [vertices[j] for j in face.vertices]
        # The inherited root prints end before the 1.64 row. The swept
        # prints start beyond it. Never rewrite their loops, even on map A.
        if max(side * p.y for p in points) > 1.641:
            continue
        used = set()
        for index, label in enumerate(LABELS):
            coords = _project(points, side, label)
            if not printing._intersects(coords):
                continue
            channel = label[0]
            if channel in used:
                raise ValueError(f"{wing.name} face {face.index} repeats print channel {channel}")
            used.add(channel)
            hits[index].append(face.index)
            for i, uv in zip(face.loop_indices, coords):
                edits[channel, i] = uv
                key = index, face.index, mesh.loops[i].vertex_index
                registration[key] = (side * (uv[0] - .5), uv[1])
        for channel, layer in enumerate(maps):
            if channel in used:
                continue
            # Clear the old projection across the entire face, including
            # broad faces whose corners all lie outside the matte.
            if printing._intersects([tuple(layer.uv[i].vector) for i in face.loop_indices]):
                for i in face.loop_indices:
                    edits[channel, i] = (-1., -1.)
    # plate9 upper skin, checked by clipping the full matte to each face.
    if [len(faces) for faces in hits] != [2, 2, 1, 1, 1, 2, 2]:
        raise ValueError(f"{wing.name} unexpected root print coverage: {hits}")
    report = [
        {"xy": [x, side * y], "map": maps[channel].name, "faces": faces, "hits": len(faces)}
        for (channel, x, y, _), faces in zip(LABELS, hits)
    ]
    return maps, edits, registration, report


def apply():
    import bpy

    scene = bpy.context.scene
    assert scene.frame_current == 1
    printing = _printing()
    root = scene.objects["TJ • Root"]
    jobs = {}
    for suffix, side in (("L", 1), ("R", -1)):
        wing = scene.objects["SM_TJ_Wing_" + suffix]
        jobs[wing.name] = _plan(wing, root, side, printing)

    left, right = (job[2] for job in jobs.values())
    assert left.keys() == right.keys()
    for key, (u, v) in left.items():
        a, b = right[key]
        assert abs(u-a) < 1e-4 and abs(v-b) < 1e-4, key

    for name, (maps, edits, _, report) in jobs.items():
        for (channel, i), uv in edits.items():
            maps[channel].uv[i].vector = uv
        scene.objects[name].data.update()
        print(name, report)
    return {"uv": list(printing.MAPS), "size": [WIDTH, HEIGHT], "bilateral": True,
            "wings": {name: job[3] for name, job in jobs.items()}}
