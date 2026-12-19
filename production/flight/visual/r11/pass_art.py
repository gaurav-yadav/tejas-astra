"""Hand-timed review curves on the actual two r10 plates. No re-meshing."""
import math

import bpy

PARENT = '7501672bf5380e328b9841b29c70cf436235a134391de716b67eba603ddc1852'
SCOPE = ('Both upper air brakes rise with the settling pose, hold, then close. '
         'The timing and angles are illustrative. The silhouette comes from the r10 study.')
# frame, angle, angular tangent in degrees per frame. Hermite control
# points give one continuous motion through the half-open review pose.
KEYS = [(577, 0, 0), (589, 24, 3), (601, 50, 0),
        (625, 50, 0), (641, 24, -2.25), (657, 0, 0)]
LABELS = {577: '08   Rollout + brakes', 589: 'Rising', 601: 'Raised',
          625: '09   Brake return', 641: 'Returning', 657: 'Seated', 673: 'Parked'}


def apply():
    s = bpy.context.scene
    assert s.frame_current == 1 and s.frame_end == 601
    for side in 'LR':
        panel = s.objects['SM_TJ_AirBrake_' + side]
        assert panel.rotation_mode == 'XYZ' and not panel.animation_data
        assert not any(panel.rotation_euler)
        for frame, degrees, _ in KEYS:
            panel.rotation_euler.x = math.radians(degrees)
            assert panel.keyframe_insert(data_path='rotation_euler', index=0, frame=frame)
        action = panel.animation_data.action
        action.name = 'AN_TJ_AirBrake_' + side
        bag = action.layers[0].strips[0].channelbag(panel.animation_data.action_slot)
        fc, = bag.fcurves
        fc.extrapolation = 'CONSTANT'
        assert len(fc.keyframe_points) == len(KEYS)
        for i, p in enumerate(fc.keyframe_points):
            x, y, rate = KEYS[i]
            p.interpolation = 'BEZIER'
            p.handle_left_type = p.handle_right_type = 'FREE'
            left = (x - KEYS[i-1][0]) / 3 if i else 4
            right = (KEYS[i+1][0] - x) / 3 if i+1 < len(KEYS) else 4
            p.handle_left = (x - left, math.radians(y - left * rate))
            p.handle_right = (x + right, math.radians(y + right * rate))
        fc.update()
    s.frame_end = 673
    for f, title in LABELS.items():
        old = next((m for m in s.timeline_markers if m.frame == f), None)
        if old:
            assert f in (577, 601)
            old.name = title
        else:
            s.timeline_markers.new(title, frame=f)
    note = bpy.data.texts['MAC • Seated review']
    note.from_string('\n'.join(line for line in note.as_string().splitlines()
                               if not line.startswith('AIR BRAKE REVIEW')))
    manual = bpy.data.texts.new('MAC • Motion review')
    manual.write("""AIRFRAME MOTION   /   artist review, 24 frames per second
The camera opens at the seat. Orbit outside in Material Preview to see the airframe.
1 parked • 25–73 open the canopy • 97–145 close • 145–193 roll and turn
193–217 unload • 241–337 retract • 349–445 aerodynamic surfaces • 469–565 extend
577–601 settle and raise the two upper air brakes • 601–625 hold
625–657 return flush • 673 parked

The two SM_TJ_AirBrake objects have independent local X curves with matching
positive angles. The raised pose is an artist's estimate. The two small diagonals
follow the plates as visual details. No flight logic or real-time control.
Earlier notes for the static plates describe r10, before the keys were added.
""")
    s.frame_set(1)
    return dict(air_brakes=['SM_TJ_AirBrake_' + side for side in 'LR'],
                frame_angle_tangent_deg=KEYS, markers=LABELS,
                convention='Each local X, positive to lift. Matched curves, no shared driver.')


def validate(old, new):
    assert old['timeline'][:3] == [1, 601, 24] and new['timeline'][:3] == [1, 673, 24]
    assert all((f, label) in new['timeline'][3] for f, label in old['timeline'][3] if f < 577)
    assert all((f, label) in new['timeline'][3] for f, label in LABELS.items())
    delta = {'timeline': new['timeline']}
    for key, value in old.items():
        if key == 'timeline':
            continue
        if key == 'actions':
            assert all(new[key][k] == v for k, v in value.items())
            names = sorted(new[key].keys() - value.keys())
            assert names == ['AN_TJ_AirBrake_L', 'AN_TJ_AirBrake_R']
            delta[key] = dict(new=names, changed=[])
        else:
            assert value == new[key], key
            delta[key] = dict(new=[], changed=[])
    return delta
