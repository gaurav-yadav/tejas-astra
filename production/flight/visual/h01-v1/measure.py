"""Project visible landmarks onto saved stills, without saving a scene.
Background Blender on each opened file, -- h01 or -- v1c. Pixel ratios only.
Photo traces are read independently by gallery.py for the interactive overlays.
"""
import bpy
import sys
import json
import hashlib
from pathlib import Path
from mathutils import Matrix, Vector

C = Path(__file__).resolve().parent
E = C.parents[2] / "evidence/h01-v1"
src = Path(bpy.data.filepath).resolve()
assert bpy.app.background and src.is_relative_to(E)
label, = sys.argv[sys.argv.index("--")+1:]
assert label in ("h01", "v1", "v1c")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
saved = sha(src)
scene = bpy.context.scene
layer = bpy.context.view_layer
pair = layer.layer_collection.children["01  •  Tejas Mk1"].children["10  |  Tank pair"]
assert scene.frame_current == 1 and pair.exclude
result = {}


def projected(stem):
    base = E / "proofs" / label / stem
    info = json.loads(base.with_suffix(".json").read_text())
    assert info["source"] == saved and sha(base.with_suffix(".png")) == info["image"]
    scene.frame_set(info["frame"])
    pair.exclude = not info["paired"]
    layer.update()
    inv = Matrix(info["pose"]).inverted() @ scene.objects["TJ • Root"].matrix_world.inverted()
    w, h = info["pixels"]
    f = w * info["lens"] / 36
    def pixels(name):
        obj = scene.objects["SM_TJ_" + name]
        assert not obj.hide_render
        mat = inv @ obj.matrix_world
        def point(v):
            x, y, z = mat @ v.co
            assert z < 0
            return Vector((w / 2 - f * x / z, h / 2 + f * y / z))
        return [point(v) for v in obj.data.vertices]
    return pixels


def extent(points, axis):
    return min(points, key=lambda p:p[axis]), max(points, key=lambda p:p[axis])


def size(points, axis):
    a, b = extent(points, axis)
    return b[axis] - a[axis]


def line(c, p, q):
    return [c, *[round(x, 2) for x in (*p, *q)]]


def extreme_centre(points, axis, upper):
    end = extent(points, axis)[int(upper)][axis]
    near = [p for p in points if abs(p[axis] - end) <= 1.5]
    return sum(near, Vector((0, 0))) / len(near)


def covers():
    points = projected('front')
    tyres = [points('Main_' + side + 'Tyre') for side in 'RL']
    plates = [points('MainDoor_' + side) for side in 'RL']
    assert all(len(p) == 690 for p in plates)
    mid = [Vector(tuple(sum(p[axis] for p in extent(t, axis)) / 2 for axis in (0,1))) for t in tyres]
    # The inner low point was partway along H01's stepped border. Find it
    # by relative height in the inboard half, accounting for camera roll.
    baseline = mid[1] - mid[0]
    down = Vector((-baseline.y, baseline.x)).normalized()
    rows = [max(range(8), key=lambda j:p[23*j].dot(down)) for p in plates]
    inside = [p[23*r] for p,r in zip(plates,rows)]
    outside = [p[14*23] for p in plates]
    assert mid[0].x < outside[0].x < inside[0].x < inside[1].x < outside[1].x < mid[1].x
    spacing = size(mid, 0)
    heights = [size(t, 1) for t in tyres]
    marks = [line('green', *inside), line('blue', *mid)]
    for a, b, c, h in zip(inside, outside, mid, heights):
        marks.extend((line('amber', a, b), line('blue', (c.x, c.y-h/2), (c.x, c.y+h/2))))
    return dict(traces=marks, gap_over_spacing=size(inside, 0)/spacing,
                horizontal_return_over_tyre=[abs(a.x-b.x)/h for a,b,h in zip(inside,outside,heights)],
                tyre_over_spacing=[h/spacing for h in heights],
                inner_rows=rows,
                landmarks="Lowest inner tip relative to the tyre-centre line to outer row 14 on the painted skin before bevel. Tyre bounding boxes.")


def tanks():
    p = projected('belly-pair')
    rear = extreme_centre(p('Rim'), 0, False)
    nose = extreme_centre(p('Nose'), 0, True)
    span = nose.x - rear.x
    marks = [line('blue', rear, nose)]
    lengths, centres = [], []
    for side in 'LR':
        shell = p('TankShell_' + side)
        a, b = [extreme_centre(shell, 0, flag) for flag in (False, True)]
        lengths.append((b.x - a.x) / span)
        marks.append(line('green', a, b))
        centres.append((a+b)*.5)
    marks.append(line('blue', *centres))
    return dict(traces=marks, length_over_body=lengths, spacing_over_body=size(centres,1)/span,
                landmarks="Tank shell extremes and midpoint spacing. Rim to nose excluding the thin projection.")


def spread():
    p = projected('spread-pair')
    pts = lambda name: [v for side in 'RL' for v in p(name + '_' + side)]
    wings, plates = pts('Wing'), pts('AirBrake')
    return dict(traces=[line('blue', *extent(wings,0)), line('green', *extent(plates,0))],
                plates_over_wings=size(plates,0)/size(wings,0),
                landmarks="Outer extremes of raised panels and fixed wing meshes. No inference of hinge angle.")

try:
    result['front'] = covers()
    result['belly-pair'] = tanks()
    result['spread-pair'] = spread()
finally:
    pair.exclude = True
    scene.frame_set(1)
    layer.update()
assert sha(src) == saved
data = dict(source=saved, script=sha(Path(__file__)), views=result,
            basis="Projected mesh vertices in the identical camera. No visibility mask or calibration.")
output='h01-c' if label=='h01' else label
with (E / 'tests' / (output + '-landmarks.json')).open('x', encoding='utf-8') as out:
    json.dump(data, out, indent=1, allow_nan=False)
    out.write('\n')
print('Projected', label, list(result))
