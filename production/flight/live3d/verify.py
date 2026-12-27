"""Compare live Blender transforms against V80 source frames and Lua commands."""
import json
import sys
import tempfile
from pathlib import Path
from time import monotonic

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import Rig, REST, V80, check_copy
from receiver import Receiver

check_copy()
src, dest = sys.argv[sys.argv.index('--')+1:]
states = {row['name']:row['state'] for row in json.loads(Path(src).read_bytes())['poses']}
s = bpy.context.scene
objs = bpy.data.objects


def matrices(names):
    # Compare in aircraft space. V80's studio sequence also settles the root.
    inverse = objs['TJ • Root'].matrix_world.inverted()
    return {n:inverse @ objs[n].matrix_world for n in names}


def error(expected):
    observed = matrices(expected)
    return max(max(abs(x-y) for a,b in zip(observed[n],matrix)
                   for x,y in zip(a,b)) for n,matrix in expected.items())


def centre(name):
    obj = objs[name]
    return obj.matrix_world @ (sum(map(Vector,obj.bound_box),Vector())/8)


# Direct evaluation on the copied file, before detaching its actions.
checks = []
gear = [o.name for o in s.objects if o.name.startswith(('CTRL_TJ_Main','CTRL_TJ_Front','SM_TJ_FrontBrace'))
        and 'Wheel' not in o.name]
wings = ['SM_TJ_'+edge+'Edge_'+side for edge in ('Inner','Outer') for side in ('L','R')]
brakes = ['SM_TJ_AirBrake_L','SM_TJ_AirBrake_R']
for i in range(5):
    for k, start, delta, names in [('gear',241,24,gear), ('airbrake',577,6,brakes),
                                   ('canopy',25,12,['SM_TJ_Canopy'])]:
        s.frame_set(start+i*delta)
        checks.append((k+str(i*25),matrices(names)))
for name,frame,parts in [('pitchDown',373,wings),('pitchUp',421,wings),
                         ('yawLeft',421,['SM_TJ_FinRear']),('yawRight',373,['SM_TJ_FinRear'])]:
    s.frame_set(frame)
    checks.append((name,matrices(parts)))
rig = Rig()
errors = {}
for name, expected in checks:
    rig.apply(states[name])
    errors[name] = error(expected)
    assert errors[name] < 1e-5, (name,errors[name])
rig.apply(REST)
parts = wings+['SM_TJ_FinRear','SM_TJ_Canopy']+brakes+['SM_TJ_Front_LTyre','SM_TJ_Main_LTyre']
reference = {n:centre(n) for n in parts}
baseline = matrices(rig.objects)
results, gear_matrices = {}, {}
for key, state in states.items():
    rig.apply(state)
    delta = {n:centre(n)-v for n,v in reference.items()}
    results[key] = {
        'edgeZ': [round(delta[n].z,6) for n in wings],
        'finY':round(delta['SM_TJ_FinRear'].y,6),
        'steer':round(objs['CTRL_TJ_FrontCarrier'].rotation_euler.z,6),
        'canopyY':round(delta['SM_TJ_Canopy'].y,6),
        'brakeZ':[round(delta[n].z,6) for n in brakes],
        'noseZ':round(delta['SM_TJ_Front_LTyre'].z,6),
        'mainZ':round(delta['SM_TJ_Main_LTyre'].z,6),
        'lamp':rig.socket.default_value}
    if key.startswith('gearReverse'):
        assert error(gear_matrices[key.replace('Reverse','')]) < 1e-6
    elif key.startswith('gear'):
        gear_matrices[key] = matrices(rig.objects)
assert error(baseline) < 1e-6
for name, signs in [('pitchUp',[1]*4), ('pitchDown',[-1]*4),('rollLeft',[1,-1]*2),
                    ('rollRight',[-1,1]*2), ('trimUp',[1]*4), ('combined',[0,1]*2)]:
    for v, sign in zip(results[name]['edgeZ'],signs):
        assert (sign*v > 0 if sign else v == 0), (name,v)
for kind, metric in [('yaw','finY'),('steer','steer')]:
    assert results[kind+'Left'][metric] > 0 > results[kind+'Right'][metric], (kind,results[kind+'Left'],results[kind+'Right'])
for k in ['gear100','combined']:
    assert (results[k]['mainZ'] > 0 and results[k]['noseZ'] > 0) if k=='gear100' else (
        min(results[k]['brakeZ']) > 0 and results[k]['canopyY'] < 0 and results[k]['finY'] < 0)
assert results['light']['lamp'] > results['neutral']['lamp']
# Exercise the actual timer reader with damaged, stale and stopped publishers.
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)/'pose.json'
    reader = Receiver(rig,directory)
    def publish(seq, state, active=True):
        path.write_text(json.dumps(dict(seq=seq, state=state, active=active)))
        reader.tick()
    publish(1,states['combined'])
    assert reader.active and error(baseline) > .1
    publish(2,dict(REST,pitch=99))
    assert not reader.active and error(baseline) < 1e-6
    publish(3,states['rollLeft'])
    reader.seen = monotonic()-4
    reader.tick()
    assert not reader.active and error(baseline) < 1e-6
    publish(4,REST)
    reader.roller = True
    reader.last -= .1
    reader.tick()
    spin = reader.spin
    assert spin > 0 and error(baseline) > .01
    publish(5,states['wheelBrake'])
    assert reader.spin == spin
    publish(6,states['gear25'])
    assert reader.spin == 0
    publish(7,REST,False)
    assert reader.ended and error(baseline)<1e-6
out = dict(source=V80,passed=True,objects=len(rig.objects),channels=len(rig.channels),
           maxMatrixErrors=errors, poseDeltas=results,
           receiver=['invalid','stale','wheel loop','brake hold','gear stop','shutdown'])
Path(dest).write_text(json.dumps(out,indent=2)+'\n')
print('PASS',len(states),'Lua poses,',len(errors),'native V80 comparisons, maximum error',max(errors.values()))
