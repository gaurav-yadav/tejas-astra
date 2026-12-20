"""Visual movement regression test, run in background on a reopened copy.
All distances are model coordinates. The body is moving during the sweep.
"""
from pathlib import Path
import hashlib
import json
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def item(name):
    return s.objects['SM_TJ_' + name]


def mesh(name):
    ob = item(name).evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = ob.to_mesh()
    xf = root.matrix_world.inverted() @ ob.matrix_world
    verts = [xf @ v.co for v in m.vertices]
    m.calc_loop_triangles()
    tree = BVHTree.FromPolygons(verts, [t.vertices[:] for t in m.loop_triangles], all_triangles=True)
    ob.to_mesh_clear()
    return verts, tree


def pose(frame, independent=None):
    s.frame_set(int(frame), subframe=frame % 1)
    if independent is not None:
        for side, val in zip('LR', independent):
            item('AirBrake_'+side).rotation_euler.x = math.radians(val)
        bpy.context.view_layer.update()
    angles = []
    plates = []
    for side in 'LR':
        panel = item('AirBrake_'+side)
        angles.append(math.degrees(panel.rotation_euler.x))
        face, plate = mesh('AirBrake_'+side)
        plates.append(face)
        for prefix in ('AirBrake', 'AirBrakeReturn', 'AirBrakeDiagonal'):
            n = prefix+'_'+side
            tree = plate if prefix == 'AirBrake' else mesh(n)[1]
            for k in fixed:
                if k[-2:] in ['_L', '_R'] and k[-1] != side:
                    continue
                hits = tree.overlap(fixed[k])
                results['mesh_pair_tests'] += 1
                if hits and prefix == 'AirBrakeDiagonal' and k == 'AirBrakeLining_'+side:
                    results['decorative_base_contacts'][side] += 1
                elif hits:
                    raise AssertionError((frame, n, k, len(hits)))
            if prefix == 'AirBrakeDiagonal':
                assert not tree.overlap(plate)
                ob = item(n)
                tip = ob.matrix_world @ Vector((0, 1, 0))
                spot = ob.constraints[0].target.matrix_world.translation
                err = (spot-tip).length
                assert err < .00001, (frame, side, err)
                results['max_tip_offset'] = max(err, results['max_tip_offset'])
    if independent is None or independent[0] == independent[1]:
        assert abs(angles[0] - angles[1]) < 1e-5
        mirror = max((Vector((a.x, -a.y, a.z))-b).length for a, b in zip(*plates))
        assert mirror < .00001
        results['max_mirror_difference'] = max(mirror, results['max_mirror_difference'])
    if independent is not None:
        assert all(abs(a-b) < .00001 for a, b in zip(angles, independent))
        return
    if frame in (1, 565, 577, 589, 601, 625, 641, 657, 673):
        results['examples'][int(frame)] = dict(angle_deg=angles[0], root_z=root.matrix_world.translation.z,
            crest={side: max(v.z for v in vv) for side, vv in zip('LR', plates)})
    return angles[0]


assert bpy.app.background
src = Path(bpy.data.filepath)
doc = json.loads(src.with_name('study.json').read_text())
assert doc['sha256'] == sha(src) and doc['direct_parent_sha256'] == sha(doc['direct_parent'])
s = bpy.context.scene
assert s.frame_current == 1 and s.frame_end == 673 and s.render.fps == 24
root = s.objects['TJ • Root']
for side in 'LR':
    panel = item('AirBrake_'+side)
    action = panel.animation_data.action
    assert action.name == 'AN_TJ_AirBrake_'+side and not panel.constraints
    curve, = action.layers[0].strips[0].channelbag(panel.animation_data.action_slot).fcurves
    assert curve.array_index == 0 and curve.data_path == 'rotation_euler'
    assert [p.co.x for p in curve.keyframe_points] == [577,589,601,625,641,657]
    assert all(p.interpolation == 'BEZIER' for p in curve.keyframe_points)
    assert all(abs(curve.evaluate(f)) < 1e-7 for f in range(1,578))
results = dict(sha256=sha(src), test=sha(__file__), mesh_pair_tests=0,
               decorative_base_contacts=dict(L=0,R=0), examples={}, max_tip_offset=0.,
               max_mirror_difference=0., axis='Local X on each, degrees')
names = ['Body','Spine','FinBase','Fin','Rim','Collar']
names += [prefix+'_'+side for side in 'LR' for prefix in ('AftStrip','AftStripEdge','Wing','AirBrakeLining')]
fixed = {k:mesh(k)[1] for k in names}
results['fixed_surfaces'] = names
previous = 0
frames = [1] + [x / 2 for x in range(565*2, 673*2+1)]
for f in frames:
    a = pose(f)
    assert -.0001 <= a <= 50.0001
    assert (abs(a) < .0001 if f <= 577 or f >= 657 else
            (a > previous if f <= 601 else abs(a-50) < .0001 if f <= 625 else a < previous))
    if f in (589,641):
        assert abs(a-24) < .0001
    previous = a
results['sample_count'] = len(frames)
results['sampling'] = 'Frame 1 and every half frame from 565 through 673. Both plates inert during 1–577.'
# Discrete challenges, including intentionally different settings. These
# overrides exist only in this disposable reopen, never on the saved timeline.
trials = [(373, [50,50]), (421, [50,50]), (601, [0,50]), (601, [50,0])]
for frame, angles in trials:
    pose(frame, angles)
results['extra_unsaved_poses'] = trials
results['limitations'] = ('Triangle intersections on sampled exterior art. The accent base intentionally reaches '
                          'the shadow insert. No continuous clearance, mechanism or deployment schedule is inferred.')
s.frame_set(1)
assert sha(src) == doc['sha256']
print('Passed', len(frames), 'poses and', len(trials), 'challenges', results['mesh_pair_tests'], 'mesh pairs')
with src.with_name('motion-check.json').open('x') as fp:
    json.dump(results, fp, indent=2)
    fp.write('\n')
