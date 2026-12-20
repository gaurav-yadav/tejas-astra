"""The moving cap stays rigid. Only the review pivot, timing and exposed rims change."""
from math import radians
import bpy
from mathutils import Matrix, Vector
import trim

PARENT='d7b2aebb71516e7a8e8b14f7ef81c16f0129d75d1c59d0bf32a0f4952cd61c82'
SCOPE=('Canopy arc, rail and exposed inner edge. Continuous return referenced to LA-5014. '
       'Open endpoint, timing, concealed joins and camera fits remain estimates.')
PIVOT=(2.87,-.434,2.312)
AXIS=(1.,0.,-.037)
MAX=79
# Opening is a visual study with a slow first separation. On closing, the
# leading corner crosses the windscreen crown early then eases toward the seal.
# Values are chosen for the presentation timeline, in degrees.
KEYS=[(25,0,0),(35,8,1.20),(48,29,2.10),(62,62,2.15),(73,MAX,0),
      (97,MAX,0),(103,63,-3.25),(109,44,-3.0),(115,29,-2.05),
      (121,19,-1.45),(129,9.6,-1.03),(137,3.0,-.7),(145,0,0)]


def apply():
    scene=bpy.context.scene
    ctrl=scene.objects['CTRL_TJ_Canopy']
    assert ctrl.rotation_mode=='AXIS_ANGLE'
    old=list(ctrl.location)
    delta=Matrix.Translation(ctrl.location-Vector(PIVOT))
    kids=list(ctrl.children)
    assert len(kids)==19
    for o in kids:
        o.matrix_parent_inverse=delta@o.matrix_parent_inverse
    ctrl.location=PIVOT
    ctrl.rotation_axis_angle=(0,*Vector(AXIS).normalized())
    action=ctrl.animation_data.action
    curve,=action.layers[0].strips[0].channelbag(ctrl.animation_data.action_slot).fcurves
    assert curve.data_path=='rotation_axis_angle' and curve.array_index==0
    assert [t.co.x for t in curve.keyframe_points]==[25,73,97,145]
    curve.keyframe_points.clear()
    curve.keyframe_points.add(len(KEYS))
    for i,(f,y,tangent) in enumerate(KEYS):
        t=curve.keyframe_points[i]
        t.co=(f,radians(y))
        t.interpolation='BEZIER'
        t.handle_left_type=t.handle_right_type='FREE'
        w=(f-KEYS[i-1][0])/3 if i else 3
        j=(KEYS[i+1][0]-f)/3 if i+1<len(KEYS) else 3
        t.handle_left=(f-w,radians(y-tangent*w))
        t.handle_right=(f+j,radians(y+tangent*j))
    curve.update()
    scene.frame_set(1)
    bpy.context.view_layer.update()
    changes=trim.build(scene,ctrl)
    note=bpy.data.texts['MAC • Seated review']
    note.from_string(note.as_string().replace('The bow and canopy retain the original surfaces.',
        'The clear panes and forward bow retain the previous surfaces. See the motion review for the rim.'))
    note=bpy.data.texts['MAC • Motion review']
    note.write('\nCANOPY   /   revised study\nThe right rim is the attached side. The painted left rim lifts with the mirrors and liner. '
               'Check 25, 35, 48, 62 and 73, then 97, 103, 109, 115, 121, 129, 137 and 145. '
               'The two strokes use different artistic timing. Rim, stops and travel are visual estimates.\n')
    scene.frame_set(1)
    return dict(art=changes,child_poses_preserved=sorted(o.name for o in kids),earlier_centre=old,
                centre=PIVOT,axis=list(Vector(AXIS).normalized()),frame_degrees_slope=KEYS,
                action=action.name,unchanged_glazing=True)


def validate(before,after):
    delta={}
    added=sorted(after['objects'].keys()-before['objects'].keys())
    assert added and all(k.startswith('SM_TJ_Cap') for k in added)
    for k,old in before.items():
        current=after[k]
        if k in ('timeline','lighting','eyes'):
            assert old==current,k
            continue
        assert old.keys()<=current.keys()
        new=sorted(current.keys()-old.keys())
        changed=sorted(n for n in old if old[n]!=current[n])
        if k=='actions':
            assert changed==['AN_TJ_Canopy'] and not new
        elif k=='objects':
            for name in changed:
                a,b=old[name],current[name]
                assert a[:4]==b[:4] and a[5:]==b[5:]
                if name!='CTRL_TJ_Canopy':
                    assert a[1]=='CTRL_TJ_Canopy'
                    assert max(abs(p-q) for p,q in zip(a[4],b[4]))<=.000002
        else:
            assert not changed,(k,changed)
            if k in ('shapes','slots'):assert new==added,(k,new,added)
            elif k=='uvs':assert all(n.split(' / ')[0] in added for n in new)
            else:assert not new,(k,new)
        delta[k]=dict(new=new,changed=changed)
    return delta
