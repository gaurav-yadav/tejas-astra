"""Recheck the two rim gaps from the recorded eye in a saved Mac study.

Run in background Blender from the project root. With -- record, create one
report if missing. With no argument, compare with the saved report.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


path = Path(bpy.data.filepath)
assert bpy.app.background and path.parent.parent == Path.cwd() / 'production/evidence'
assert path.parent.name in ('mac-cockpit-r02', 'mac-cockpit-r03', 'mac-cockpit-r04')
study = json.loads((path.parent / 'study.json').read_text())
assert path.name == study['file'] and hashlib.sha256(path.read_bytes()).hexdigest() == study['sha256']
scene = bpy.context.scene
scene.frame_set(1)
camera = scene.camera
eye = camera.matrix_world.translation
corners = camera.data.view_frame(scene=scene)
assert camera.name == 'Review • Eye' and study['resolution'] == [1920, 1080]
graph = bpy.context.evaluated_depsgraph_get()


def first_hit(direction):
    found, _, _, _, obj, _ = scene.ray_cast(graph, eye, direction.normalized(), distance=900)
    return obj.name if found else 'none'


report = dict(revision=path.parent.name, sha256=study['sha256'], frame=1, grid={}, sample_pixels=[])
for x, y in [(100,929), (200,864), (315,790), (1595,787), (1718,867), (1835,943)]:
    u, v = (x + .5) / 1920, (y + .5) / 1080
    top = corners[0].lerp(corners[3], 1 - u)
    bottom = corners[1].lerp(corners[2], 1 - u)
    ray = camera.matrix_world.to_3x3() @ top.lerp(bottom, v)
    report['sample_pixels'].append([x, y, first_hit(ray)])

for side in 'LR':
    flange = scene.objects['SM_TJ_CanopyFlange_' + side]
    curve = [flange.matrix_world @ p.co.xyz for p in flange.data.splines[0].points]
    counts = Counter()
    for j in range(121):
        x = 2.26 + j * .01
        a,b = next((a,b) for a,b in zip(curve,curve[1:]) if a.x >= x >= b.x)
        point = a.lerp(b, (x-a.x)/(b.x-a.x))
        for k in range(11):
            target = point - Vector((0, 0, .011 + .001*k))
            counts[first_hit(target - eye)] += 1
    outside = sum(n for name,n in counts.items() if not name.startswith('SM_TJ_'))
    report['grid'][side] = dict(first_hit=dict(counts), outside_count=outside)
    print(path.parent.name, side, 'background hits', outside)

report['method'] = (
    '1920 x 1080 pixel centres from top left. Additional rays from the closed review eye toward the '
    'existing left and right flanges at x 2.26 to 3.46, every 0.01. Sample 0.011 to 0.021 below the '
    'path in 0.001 steps. All values are art coordinates. The test excludes the ends and different '
    'eye positions. No continuous seal or physical fit claim.')
out = path.parent / 'sill-check.json'
if '--' in sys.argv and sys.argv[-1] == 'record' and not out.exists():
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
else:
    assert json.loads(out.read_text()) == report
    print('Reproduced', out.name)
