"""Visual 28. Keep the parent stance. Rebalance the two small circles
and expose more of the aft diagonal in the front opening. No absolute
wheel dimensions or measured motion are implied by these artwork choices.
"""
from mathutils import Vector as V,Quaternion
import bpy,bmesh,math,edge
PARENT='fe8325460a39cd2f06ddb0d5df525cb5200765e01a73d335e5fb5c7cebf9b1bc'
SCOPE=('Retain the stance and the main gear. Reduce the front pair, carry the forks, '
       'match the illustrated spin to the new appearance and expose more of the aft brace.')
R0,R1=.225,.1875
DROP=R0-R1
HUB=.925
RATE=1.875
MESH='SM_TJ_'
CTRL='CTRL_TJ_'
s=bpy.context.scene
obj=lambda n:s.objects[MESH+n]
ctrl=lambda n:s.objects[CTRL+n]
wheelsets=set()
meshes=set()
lines=set()
def deform(ob,move):
    m=ob.data
    assert m.users==1
    xf=ob.matrix_world.copy()
    inv=xf.inverted()
    if ob.type=='MESH':
        def check():
            mesh=bmesh.new()
            mesh.from_mesh(m)
            result=(sum(not e.is_manifold for e in mesh.edges),mesh.calc_volume(signed=True),min(f.calc_area()for f in mesh.faces))
            mesh.free()
            return result
        before=check()
        for v in m.vertices:v.co=inv@move(xf@v.co,v.index)
        m.update()
        after=check()
        assert before[0]==after[0] and before[1]*after[1]>0 and after[2]>1.e-10,(ob.name,before,after)
        meshes.add(ob.name)
    else:
        assert ob.type=='CURVE'
        for sp in m.splines:
            assert sp.type=='POLY'
            for i,v in enumerate(sp.points):
                v.co=(*(inv@move(xf@v.co.xyz,i)),v.co.w)
        m.update_tag()
        lines.add(ob.name)
def wheel(side):
    ob=ctrl('FrontWheel_'+side)
    wheelsets.update([ob.name,*[c.name for c in ob.children]])
    origin=ob.matrix_world.translation
    assert abs(origin.z-R0)<1.e-5 and not ob.constraints
    for part in ob.children:
        def radial(p,i):
            a=p-origin
            k=HUB
            if part.name.endswith('Tyre'):
                r=math.hypot(a.x,a.z)
                # Keep the inner ring seated. Make the tread smaller than the hub detail change.
                t=min(1,max(0,(r-.1035)/(R0-.1035)))
                k=(.1035*HUB+(R1-.1035*HUB)*t)/r
            return origin+V((k*a.x,a.y,k*a.z))
        deform(part,radial)
        if part.name.startswith('SM_TJ_FrontCentreCap_'):
            # These cylinders lie on the axis. Only their bevel carries diameter.
            assert part.type=='CURVE' and part.data.bevel_depth>0
            part.data.bevel_depth*=HUB
            part.data.update_tag()
    fork=obj('Fork_'+side)
    assert len(fork.data.vertices)==32
    deform(fork,lambda p,i:p-V((0,0,DROP if i<16 else 0.)))
    for n in ('ForkEdge','ForkStay'):
        deform(obj(n+'_'+side),lambda p,i:p-V((0,0,DROP*max(0,min(1,(.518-p.z)/.284)))))
    ob.location.z-=DROP
    a=ob.animation_data
    fc,=a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
    assert fc.data_path=='rotation_euler'and fc.array_index==1
    assert len(fc.keyframe_points)==13
    for key in fc.keyframe_points:
        assert key.interpolation=='BEZIER' and key.handle_left_type==key.handle_right_type=='FREE'
        x,y=key.co
        u,v=key.handle_left
        r,t=key.handle_right
        key.co=(x,y*RATE/1.5)
        key.handle_left=(u,v*RATE/1.5)
        key.handle_right=(r,t*RATE/1.5)
    fc.update()
    return dict(centres=[list(origin),list(origin-V((0,0,DROP)))],spin=a.action.name)
def diagonal():
    ob=obj('FrontBrace')
    pts=[ob.matrix_world@v.co for v in ob.data.vertices]
    assert len(pts)==32
    ends=[sum(pts[j:j+16],V())/16 for j in (0,16)]
    assert (ends[0]-V((2.576,0,.901))).length<1e-4
    desired=[V((2.608,0,.819)),V((2.246,0,1.425))]
    turn=(ends[1]-ends[0]).rotation_difference(desired[1]-desired[0])
    def shift(p,i):
        end=i//16
        return desired[end]+(turn@(p-ends[end]))*1.29
    deform(ob,shift)
    # Keep the barrel rigid. The two visible rests favour a shallower
    # projection than the climbing pose. Blend over the existing settle keys.
    anchor=ob.matrix_world.inverted()@desired[0]
    loc=ob.location.copy()
    assert ob.rotation_quaternion.angle<1e-6
    anim=ob.animation_data
    bag=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    assert len(bag.fcurves)==7
    angles={}
    for f in [1,*range(193,218),241,565,*range(577,602),673]:
        t=max(0,min(1,(217-f)/24 if f<400 else (f-577)/24))
        angle=-21.2*t*t*(3-2*t)
        rot=Quaternion((0,1,0),math.radians(angle))
        pos=loc+anchor-rot@anchor
        for fc in bag.fcurves:
            values=pos if fc.data_path=='location'else rot
            key=fc.keyframe_points.insert(f,values[fc.array_index],options={'FAST'})
            key.interpolation='BEZIER'
            key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
        angles[f]=round(angle,4)
    for fc in bag.fcurves:fc.update()
    s.frame_set(1)
    pts=[ob.matrix_world@v.co for v in ob.data.vertices]
    first=[sum(pts[j:j+16],V())/16 for j in (0,16)]
    assert (first[0]-desired[0]).length<.00001
    return dict(before=[list(p)for p in ends],free=[list(p)for p in desired],rest=[list(p)for p in first],angles=angles)
def apply():
    assert s['Mac study']=='mac-visual-r27'and s.frame_current==1
    diagonal_info=diagonal()
    panels=[edge.treatment(side)for side in 'LR']
    wheels={side:wheel(side)for side in 'LR'}
    deform(obj('FrontAxle'),lambda p,i:p-V((0,0,DROP)))
    s.frame_set(1)
    bpy.context.view_layer.update()
    for side in 'LR':
        t=obj('Front_'+side+'Tyre')
        heights=[(t.matrix_world@v.co).z for v in t.data.vertices]
        assert abs(min(heights))<1.e-5 and abs(max(heights)-2*R1)<1.e-5
    return dict(outer=panels,front=wheels,brace=diagonal_info,outer_radius=[R0,R1],hub_multiplier=HUB,front_per_main=RATE,
        note='Model-space visual adjustment only. Radius, hub, tyre turn and obscured diagonal are provisional.')
def validate(a,b):
    delta={}
    for k,v in a.items():
        r=b[k]
        if not isinstance(v,dict):
            assert v==r,k
            continue
        added=sorted(set(r)-set(v))
        allowed={'objects':edge.NEW,'slots':edge.NEW,'shapes':edge.SHAPES,
                 'uvs':{x+' / UV_Base'for x in edge.SHAPES}}.get(k,set())
        assert set(added)==allowed and not (v.keys()-r.keys()),(k,added,allowed)
        changed=sorted(n for n in v if v[n]!=r[n])
        if k=='objects':
            assert set(changed)==wheelsets|{MESH+"FrontBrace"},set(changed)-wheelsets
            for name in changed:
                old,new=v[name],r[name]
                assert old[:4]+old[5:]==new[:4]+new[5:]
                if name==MESH+'FrontBrace':continue
                assert max(abs(p-q-(DROP if i==11 else 0))for i,(p,q)in enumerate(zip(old[4],new[4])))<5e-6
        elif k=='actions':
            assert changed==['AN_TJ_BraceSilhouette','AN_TJ_Roll_Front_L','AN_TJ_Roll_Front_R'],changed
        elif k=='shapes':assert set(changed)==(meshes|(edge.MOVED-edge.CURVES)),changed
        elif k=='curves':assert set(changed)==(lines|edge.CURVES),changed
        else:assert not changed,(k,changed)
        delta[k]=dict(changed=changed,new=added,removed=[])
    return delta
