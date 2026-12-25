"""Measure the V20 correction on a reopened copy without mutating actions.

Use after the V20 main-stance step. Compare every pre-existing curve with
the original audit and inspect evaluated wheels against their own assembly.
Read only the saved scene. Results are sampled checks for this art pose.
"""
import bpy
import sys
import json
from pathlib import Path
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from audit import fcurve, sig, values, sha
from motion_test import schedule

def check_action(obj,source):
    act=obj.animation_data.action
    original=source[act.name]
    assert len(act.layers)==1 and len(act.layers[0].strips)==1
    layer=act.layers[0]
    bag,=layer.strips[0].channelbags
    old=[fcurve(c) for c in bag.fcurves if not c.data_path.startswith("delta_")]
    settings=values(act)
    if "Wheel" in obj.name:
        # Blender extends its reported key range to the first added key.
        assert not act.use_frame_range and settings["frame_range"]==[1.,657.]
        original_times=[key["co"][0]for curve in old for key in curve["keys"]]
        settings["frame_range"]=[min(original_times),max(original_times)]
        assert settings["frame_range"]==[145.,657.]
    digest=sig([settings, [values(layer)], [[layer.name,bag.slot_handle,old]]])
    assert digest==original['digest'],act.name
    extra=[c for c in bag.fcurves if c.data_path.startswith("delta_")]
    paths=([('delta_location',i) for i in range(3)]+[('delta_rotation_quaternion',i) for i in range(4)]
           if 'Support' in obj.name else [('delta_rotation_euler',i) for i in range(3)])
    assert [(c.data_path,c.array_index) for c in extra]==paths
    assert all(len(c.keyframe_points)==34 and not c.mute and not c.modifiers for c in extra)
    return dict(action=act.name,base=digest,channels=len(extra),keys_per_curve=34)


def parts(group,inv,graph):
    for obj in group:
        if obj.type not in ('MESH','CURVE') or obj.hide_render:
            continue
        item=obj.evaluated_get(graph)
        me=item.to_mesh()
        try:
            M=inv @ item.matrix_world
            me.calc_loop_triangles()
            yield (obj.name,[M@v.co for v in me.vertices],[t.vertices[:] for t in me.loop_triangles])
        finally:
            item.to_mesh_clear()


def setup(s,g,side,source):
    arm=s.objects["CTRL_TJ_MainSupport_"+side]
    wheel=s.objects["CTRL_TJ_MainWheel_"+side]
    record=[check_action(ob,source) for ob in (arm,wheel)]
    assert wheel.parent==arm and wheel.rotation_mode=='XYZ'
    group=set(arm.children_recursive)-set(wheel.children_recursive)-{wheel}
    assert all(not ob.animation_data and not ob.constraints for ob in group|set(wheel.children_recursive))
    still={}
    for name,points,faces in parts(group,arm.matrix_world.inverted(),g):
        still[name]=BVHTree.FromPolygons(points,faces,all_triangles=True)
    moving=list(parts(wheel.children_recursive,wheel.matrix_world.inverted(),g))
    expected={('SM_TJ_Main_'+side+part,'SM_TJ_Axle_'+side) for part in ('Centre','Hub')}
    assert len(moving)>5 and len(still)>20
    return arm,wheel,record,still,moving,expected


def main():
    assert bpy.app.background
    tag,=sys.argv[sys.argv.index('--')+1:]
    tests=HERE.parents[3]/'.research/mk1-exterior/tests'
    path=Path(bpy.data.filepath).resolve()
    assert path==(tests.parent/'models'/f'{tag}.blend').resolve()
    read=lambda name:json.loads((tests/name).read_text())
    source=read('v1c-audit.json')['actions']
    report={'sha256':sha(path),'script':sha(Path(__file__)),'sides':{}}
    s=bpy.context.scene
    r=s.objects['TJ • Root']
    s.frame_set(1)
    g=bpy.context.evaluated_depsgraph_get()
    groups={sd:setup(s,g,sd,source) for sd in 'LR'}
    frames=schedule('full')
    for sd,(_,_,actions,still,moving,expected) in groups.items():
        report['sides'][sd]=dict(actions=actions,stationary=len(still),moving=len(moving),frames=len(frames),
                                  seats=sorted(expected),roll_error=0.,seat_error=0.,crossings=[])
    for f in frames:
        s.frame_set(int(f),subframe=f%1)
        for sd,(arm,wheel,_,still,moving,expected) in groups.items():
            row=report['sides'][sd]
            inv=arm.matrix_world.inverted()
            T=inv@wheel.matrix_world
            # New counter-rotation cancels only the change of lean.
            # Measured wheel axes must follow the old support and roll.
            old=arm.rotation_quaternion.normalized().to_matrix()@wheel.rotation_euler.to_matrix()
            actual=(r.matrix_world.inverted()@wheel.matrix_world).to_3x3()
            e=max(abs(a-b) for oa,ob in zip(old,actual) for a,b in zip(oa,ob))
            row['roll_error']=max(row['roll_error'],e)
            centre=(-.45,.733 if sd=='L' else -.733,-1.162406)
            d=max(abs(a-b)for a,b in zip(T.translation,centre))
            row['seat_error']=max(row['seat_error'],d)
            hits=set()
            for n,points,faces in moving:
                tree=BVHTree.FromPolygons([T@v for v in points],faces,all_triangles=True)
                for k,other in still.items():
                    if tree.overlap(other):hits.add((n,k))
            if hits!=expected:
                row['crossings'].append([f,sorted(hits^expected)])
    assert report['sha256']==sha(path)
    out=tests/f'{tag}-stance.json'
    with out.open('x') as dest:json.dump(report,dest,indent=2)
    for side,row in report['sides'].items():
        print(side,row['frames'],row['roll_error'],row['seat_error'],len(row['crossings']),row['crossings'][:4])


if __name__=='__main__':
    main()
