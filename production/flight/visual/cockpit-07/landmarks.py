"""Read visual extents and tyre levels on disposable Blender copies. No authoring changes."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble
from material_check import SURFACES, group_name
from shared import bpy, protect, sha

TYRES = [f"SM_TJ_{pair}_{side}Tyre" for pair in ("Front", "Main") for side in "LR"]
DOWN = (*range(1, 242), *range(565, 674))
FRAMES = (1, 73, 241, 289, 337, 565, 601, 673)


def bounds(item, graph):
    """World coordinates from evaluated vertices. Object origins need not be on the mesh."""
    obj = item.evaluated_get(graph)
    mesh = obj.to_mesh()
    try:
        if not mesh or not mesh.vertices:
            raise ValueError("Missing geometry on " + item.name)
        points = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get("co", points.ravel())
        mat = np.asarray(obj.matrix_world, dtype=np.float64)
        world = points @ mat[:3, :3].T + mat[:3, 3]
        if not np.isfinite(world).all():
            raise ValueError("Invalid coordinates on " + item.name)
        return world.min(axis=0), world.max(axis=0)
    finally:
        obj.to_mesh_clear()


def extent(boxes, axis, low=None, high=None):
    low = low or min(boxes, key=lambda key: boxes[key][0][axis])
    high = high or max(boxes, key=lambda key: boxes[key][1][axis])
    a, b = boxes[low][0][axis], boxes[high][1][axis]
    return dict(ends=[low, high], minimum=round(float(a), 6), maximum=round(float(b), 6),
                span=round(float(b - a), 6))


def measure():
    scene, layer = bpy.context.scene, bpy.context.view_layer
    units = scene.unit_settings
    if (units.system, units.scale_length) != ("METRIC", 1) or bpy.data.libraries:
        raise ValueError("Unexpected units or linked data")
    rows, tyre_trace = [], {}
    expected = None
    for frame in sorted(set(DOWN) | set(FRAMES)):
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        if frame in FRAMES:
            items = sorted((o for o in scene.objects if o.type in SURFACES and not o.hide_render
                            and o.visible_get(view_layer=layer)
                            and group_name([c.name for c in o.users_collection]) != "presentation"),
                           key=lambda o: o.name)
            names = [o.name for o in items]
            if len(names) != 695 or (expected and names != expected) or any(o.is_instancer for o in items):
                raise ValueError("Unexpected clean aircraft selection")
            expected = names
            boxes = {o.name: bounds(o, graph) for o in items}
            rows.append(dict(
                frame=frame, rootZ=round(scene.objects["TJ • Root"].matrix_world.translation.z, 6),
                outline={key: extent(boxes, i) for i, key in enumerate("XYZ")},
                tyreMinZ=[round(float(boxes[name][0][2]), 7) for name in TYRES]))
            if frame == 1:
                rows[-1].update(rimToNose=extent(boxes, 0, "SM_TJ_Rim", "SM_TJ_Nose"),
                                wings=extent(boxes, 1, "SM_TJ_Wing_R", "SM_TJ_Wing_L"))
        else:
            boxes = {name: bounds(scene.objects[name], graph) for name in TYRES}
        if frame in DOWN:
            tyre_trace[frame] = [float(boxes[name][0][2]) for name in TYRES]
    extrema = []
    for i in range(len(TYRES)):
        levels = [tyre_trace[f][i] for f in DOWN]
        extrema.append(dict(minimum=round(min(levels), 7), maximum=round(max(levels), 7),
                            peakFrame=DOWN[levels.index(max(levels, key=abs))]))
    return dict(units=units.system, unitScale=units.scale_length, surfaces=len(expected), frames=rows,
                tyres=TYRES, downRanges=[[1, 241], [565, 673]], downFrames=len(tyre_trace), downExtrema=extrema,
                trace=hashlib.sha256(json.dumps(tyre_trace, sort_keys=True).encode()).hexdigest())


if __name__ == "__main__":
    protect()
    assemble.inputs()
    source = measure()
    saved = None
    options = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if options == ["--compare"]:
        report = assemble.check_saved(assemble.OUTPUT)
        model = assemble.OUTPUT / assemble.AIRCRAFT
        bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
        if not model.samefile(bpy.data.filepath) or measure() != source:
            raise ValueError("Reopened measurements differ")
        saved = sha(model)
        if report["aircraft"] != saved:
            raise ValueError("Saved aircraft changed")
    elif options:
        raise ValueError("Expected no options or --compare")
    protect()
    print("VISUAL_EXTENTS", json.dumps(dict(master=assemble.V80, compared=saved,
          script=sha(Path(__file__)), blender=bpy.app.version_string, **source), sort_keys=True), flush=True)
