"""Read evaluated V80 surfaces that cannot be identified from action names alone."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import assemble
from material_check import SURFACES, group_name
from shared import bpy, protect, sha

MAINS = sorted(f"SM_TJ_{part.format(side)}" for side in "LR"
               for part in ("Main_{}Tyre", "MainDoor_{}", "MainLeaf_{}"))
NOSE = ["SM_TJ_UpperFork_L", "SM_TJ_UpperFork_R", "SM_TJ_V3_NoseStroke"]
BRAKES = ["SM_TJ_AirBrakeDiagonal_L", "SM_TJ_AirBrakeDiagonal_R"]


def dependencies(scene):
    """Inventory the visible aircraft only. Some targets are deliberately hidden."""
    mods, links = Counter(), []
    for obj in scene.objects:
        if (obj.type not in SURFACES or obj.hide_render or not obj.visible_get()
                or group_name([c.name for c in obj.users_collection]) == "presentation"):
            continue
        for mod in obj.modifiers:
            mods[mod.type] += 1
            if mod.type in {"BOOLEAN", "HOOK"}:
                links.append((obj, mod.type, mod.object, mod.show_viewport and mod.show_render))
        for constraint in obj.constraints:
            links.append((obj, constraint.type, constraint.target,
                          not constraint.mute and constraint.influence == 1))
    rows = {}
    for obj, kind, target, enabled in links:
        if obj.name in rows or not enabled or not target:
            raise ValueError("Review the dependency on " + obj.name)
        rows[obj.name] = dict(kind=kind, parent=obj.parent.name, target=target.name,
                              targetParent=target.parent.name, targetHidden=not target.visible_get(),
                              targetRenderOff=target.hide_render)
    expected = {**dict.fromkeys(NOSE, "HOOK"), **dict.fromkeys(BRAKES, "STRETCH_TO"), "SM_TJ_Body": "BOOLEAN"}
    if {k: v["kind"] for k, v in rows.items()} != expected:
        raise ValueError("Review the V80 dependency list")
    return dict(modifiers=dict(mods), links=rows)


def sample(obj, graph):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        if not mesh or not mesh.vertices:
            raise ValueError("Missing " + obj.name)
        points = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get("co", points.ravel())
        matrix = np.asarray(evaluated.matrix_world, dtype=np.float64)
        world = points @ matrix[:3, :3].T + matrix[:3, 3]
        if not np.isfinite(world).all():
            raise ValueError("Invalid surface on " + obj.name)
        # Coordinate hashes are specific to this Blender build and vertex order.
        points[points == 0] = 0
        return (hashlib.sha256(points.astype("<f4", copy=False)).hexdigest(),
                np.array([world.min(axis=0), world.max(axis=0)]))
    finally:
        evaluated.to_mesh_clear()


def measure():
    scene = bpy.context.scene
    scene.frame_set(1)
    record = dependencies(scene)
    bounds = {k: {} for k in MAINS}
    local = {k: set() for k in NOSE}
    digest = hashlib.sha256()
    counts = Counter()
    for frame in range(1, 674):
        scene.frame_set(frame)
        names = NOSE.copy()
        if frame == 1:
            names.append("SM_TJ_Body")
        if 241 <= frame <= 337 or 469 <= frame <= 565:
            names += MAINS
        if 577 <= frame <= 657:
            names += BRAKES
        graph = bpy.context.evaluated_depsgraph_get()
        for name in names:
            obj = scene.objects[name]
            if obj.hide_render or not obj.visible_get():
                raise ValueError(f"Hidden {name} at {frame}")
            shape, box = sample(obj, graph)
            counts[name] += 1
            digest.update(json.dumps([frame, name, shape, box.round(7).tolist()]).encode())
            if name in local:
                local[name].add(shape)
            if name in bounds:
                bounds[name][frame] = box
        if frame % 100 == 0:
            print("Evaluated", frame, flush=True)
    travel = {}
    for name, series in bounds.items():
        # Compare like offsets from the stowed hold. Using bounds avoids
        # assuming a correspondence between indices after modifiers.
        def delta(frame):
            return float(np.abs(series[frame] - series[806-frame]).max())

        if max(delta(241), delta(337)) > .000001:
            raise ValueError("Endpoint mismatch on " + name)
        peak = max(range(241, 338), key=delta)
        travel[name] = dict(peakFrames=[peak, 806-peak], maxBoundShift=round(delta(peak), 6),
                            at293And513=round(delta(293), 6))
    record.update(samples=dict(counts), digest=digest.hexdigest(),
                  localPointSets={k: len(v) for k, v in local.items()}, matchedOffsets=travel)
    return record


if __name__ == "__main__":
    protect()
    assemble.inputs()
    model = assemble.OUTPUT / assemble.AIRCRAFT
    verified = assemble.check_saved(assemble.OUTPUT)
    source = measure()
    bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
    if not model.samefile(bpy.data.filepath) or measure() != source:
        raise ValueError("Different dependency, surface or bounds after reopening")
    protect()
    if sha(model) != verified["aircraft"]:
        raise ValueError("Saved aircraft changed")
    print("SURFACE_CHECK", json.dumps(dict(master=assemble.V80, compared=verified["aircraft"],
          script=sha(Path(__file__)), blender=bpy.app.version_string, **source), sort_keys=True), flush=True)
