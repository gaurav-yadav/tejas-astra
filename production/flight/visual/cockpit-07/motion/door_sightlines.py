"""Identify the first V80 surface at selected pixels of the archived main-door views."""
import hashlib
from itertools import groupby
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "production/flight/live3d"))
import rig

STUDY = ROOT / "production/evidence/mac-studio-05/06h"
# Same orthographic cameras as studio/door-study.py. Each scan gives top-down y
# and inclusive x limits in the 880 by 560 image. Both fills use this projection.
CAMERAS = {
    "below": ((-1.16, 0, 1.36), (0, .001, -1), 2.56,
              [(146, 450, 492), (413, 450, 492), (36, 470, 530), (523, 470, 530)]),
    "port": ((-1.24, .55, 1.29), (.25, .48, -1), 1.62, [(189, 490, 600), (390, 360, 435)]),
    "starboard": ((-1.24, -.55, 1.29), (-.25, -.48, -1), 1.62, [(188, 365, 470), (312, 374, 447)]),
}


def check_pose(scene, percentage, row):
    # The archived 401-step survey recorded twelve transforms at each step.
    h = hashlib.sha256()
    for side in "LR":
        for part in ("Door", "DoorInset", "DoorEdge", "Leaf", "LeafInset", "LeafEdge"):
            for vector in scene.objects[f"SM_TJ_Main{part}_{side}"].matrix_world:
                h.update(str(tuple(vector)).encode("ascii"))
    if row["travel"] != percentage / 100 or row["matrix"] != h.hexdigest():
        raise ValueError(f"Pose differs from Studio at {percentage}%. Compare Blender builds.")


def scan(scene, graph, focus, rotation, width, row):
    y, left, right = row
    scale = width / 880
    direction = rotation @ Vector((0, 0, -1))
    names = []
    for x in range(left, right + 1):
        offset = Vector(((x + .5 - 440) * scale, (280 - y - .5) * scale, 15))
        hit, _, _, _, obj, _ = scene.ray_cast(graph, focus + rotation @ offset, direction, distance=80)
        if not hit:
            names.append("background")
            continue
        if obj.hide_render or not obj.visible_camera or not obj.visible_get() or obj.is_holdout:
            raise ValueError(f"Check render visibility of {obj.name}")
        names.append(obj.name)
    # Keep all runs, including door edges, backing and any background.
    result = []
    for name, runs in groupby(names):
        end = left + len(list(runs)) - 1
        result.append([left, end, name])
        left = end + 1
    return result


def inspect():
    if not bpy.app.background:
        raise RuntimeError("Run only in a separate background process")
    preview = rig.Rig()  # Requires a separate, byte-identical V80-live.blend.
    scene = preview.scene
    data = json.loads((STUDY / "sweep.json").read_bytes())
    if (data["source"] != rig.V80 or len(data["rows"]) != 401 or
            scene.render.pixel_aspect_x != scene.render.pixel_aspect_y):
        raise ValueError("Expected the V80 survey and square pixels")
    poses = {}
    for percentage in (60, 65, 70, 100):
        preview.apply({**rig.REST, "gearTravel": percentage / 100})
        check_pose(scene, percentage, data["rows"][4 * percentage])
        graph = bpy.context.evaluated_depsgraph_get()
        poses[percentage] = {}
        for view, (focus, axis, width, rows) in CAMERAS.items():
            rotation = Vector(axis).to_track_quat("Z", "Y")
            poses[percentage][view] = {
                row[0]: scan(scene, graph, Vector(focus), rotation, width, row) for row in rows}
    rig.check_copy()
    return dict(source=rig.V80, blender=bpy.app.version_string, image=[880, 560],
                layout="travel percent / view / y / [first x, last x, first surface]. "
                       "Zero-based pixel centres from top left. Both limits inclusive.",
                poses=poses)


if __name__ == "__main__":
    print("DOOR_SIGHTLINES", json.dumps(inspect(), sort_keys=True))
