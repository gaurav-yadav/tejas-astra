"""Retain every posed endpoint and the original carrier motion. Re-time the two main
groups as connected pieces, give the wheels two rolling runs and show the paired
lamp appearance again on the return. No kinematics or operational logic."""
import math
import bpy

PARENT='7aa0104164e7b027529986fa230148b737456cbc06e46c4464383dca00810735'
SCOPE=('Roll, turn and settle, return of the paired light appearance, and eased closure '
       'of the separate main flaps and covers. All are illustrative animation curves.')
# Degrees and tangent in degrees per frame for a main wheel. A smaller nose wheel
# spins one and a half turns per main turn. Complete turns keep the start, hidden,
# and end poses consistent. The speed of the drawing is deliberately restrained.
ROLL=[(145,0,0),(157,20,3.3),(169,84,7.7),(193,338,13.2),(205,503,13.7),
      (217,647,9.8),(233,720,0),(577,720,0),(581,744,11),(601,1011,13.1),
      (625,1277,9.3),(641,1396,5.3),(657,1440,0)]
LAMPS=[(1,0),(105,0),(115,6),(161,6),(169,0),(554,0),(564,6),(641,6),(653,0)]
CONTROLS=['MainSupport_L','MainSupport_R','MainLeaf_L','MainLeaf_R']


def channels(owner):
    a=owner.animation_data
    return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves


def spin(curve,rate):
    assert curve.data_path=='rotation_euler' and curve.array_index==1
    assert [p.co.x for p in curve.keyframe_points]==[145,193]
    curve.keyframe_points.clear()
    curve.keyframe_points.add(len(ROLL))
    for i,(f,a,slope) in enumerate(ROLL):
        k=curve.keyframe_points[i]
        k.co=(f,math.radians(a*rate))
        k.interpolation='BEZIER'
        k.handle_left_type=k.handle_right_type='FREE'
        wl=(f-ROLL[i-1][0])/3 if i else 3
        wr=(ROLL[i+1][0]-f)/3 if i+1<len(ROLL) else 3
        k.handle_left=(f-wl,math.radians((a-slope*wl)*rate))
        k.handle_right=(f+wr,math.radians((a+slope*wr)*rate))
    curve.update()


def ease(t):
    t=min(max(t,0),1)
    return t*t*(3-2*t)


def when(f):
    # Shift a few in-between frames where the dark margins on the flap and leg
    # cover separate most strongly. Keep the established first and last poses.
    if 250<f<314:
        return f-2.45*ease((f-275)/18)*(1-ease((f-308)/6))
    if 492<f<556:
        u=806-f
        return f+1.65*ease((u-274)/22)*(1-ease((u-307)/7))
    return f


def retime(controller):
    curves=channels(controller)
    assert len(curves)==7
    before=[pt.co.x for pt in curves[0].keyframe_points]
    after=[when(f) for f in before]
    assert all(a<b for a,b in zip(after,after[1:]))
    for curve in curves:
        assert [pt.co.x for pt in curve.keyframe_points]==before
        for i,pt in enumerate(curve.keyframe_points):
            if before[i]!=after[i]:pt.co_ui.x=after[i]
        curve.update()
        assert all(abs(p.co.x-t)<.0001 for p,t in zip(curve.keyframe_points,after))
    return [[round(a,4),round(b,4)] for a,b in zip(before,after) if abs(a-b)>1e-5]


def apply():
    s=bpy.context.scene
    lamp=bpy.data.materials['M_TJ_Lens']
    assert all(s.objects['SM_TJ_LightGlass_'+t].active_material==lamp for t in 'LR')
    tree=lamp.node_tree
    ch,=channels(tree)
    assert [(p.co.x,p.co.y) for p in ch.keyframe_points]==LAMPS[:5]
    for frame,val in LAMPS[5:]:ch.keyframe_points.insert(frame,val)
    ch.update()
    retimed={}
    for part in CONTROLS:retimed[part]=retime(s.objects['CTRL_TJ_'+part])
    for group,ratio in [('Front',1.5),('Main',1)]:
        for side in 'LR':
            ctrl=s.objects['CTRL_TJ_'+group+'Wheel_'+side]
            curve,=channels(ctrl)
            spin(curve,ratio)
    for marker in s.timeline_markers:
        if marker.frame==469:marker.name='07   Gear return'
        if marker.frame==517:marker.name='Lowering'
    s.frame_set(1)
    note=bpy.data.texts['MAC • Motion review']
    note.write('\nROLL & RETURN   /   visual study 14\n'
       '145–233 roll, turn and coast. 241–337 retract. 469–565 extend.\n'
       '554–564 show paired lamp faces. 577–657 roll to rest with the air brakes.\n'
       'Main flaps stay on the body. Numbered plates travel with the legs.\n'
       'The smaller nose wheels visibly turn faster. This is a pose reel, not a flight cycle.\n')
    return dict(retimed=retimed,wheel_keys=ROLL,nose_factor=1.5,light_keys=LAMPS,
                light_action=tree.animation_data.action.name)


def validate(old,new):
    assert old['timeline'][:3]==new['timeline'][:3]==[1,673,24]
    assert sorted(m for m in old['timeline'][3] if m[0] not in (469,517))==sorted(
        m for m in new['timeline'][3] if m[0] not in (469,517))
    delta={'timeline':new['timeline']}
    for k,v in old.items():
        if k=='timeline':continue
        if k=='actions':
            assert v.keys()==new[k].keys()
            target=['AN_TJ_Roll_'+w+'_'+side for w in ('Front','Main') for side in 'LR']
            target+=['AN_TJ_GearRetract_MainSupport_'+side for side in 'LR']
            target+=['AN_TJ_Doors_MainLeaf_'+side for side in 'LR']
            target+=[bpy.data.materials['M_TJ_Lens'].node_tree.animation_data.action.name]
            changes=sorted(key for key in v if new[k][key]!=v[key])
            assert changes==sorted(target),changes
            delta[k]=dict(new=[],changed=changes)
        else:
            assert new[k]==v,k
            delta[k]=dict(new=[],changed=[])
    return delta
