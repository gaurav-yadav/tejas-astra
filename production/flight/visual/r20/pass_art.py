"""Visual 20. Rebalance the parked outline without enlarging the envelope.
The offset is a studio art choice from several different photo projections.
"""
import bpy, bmesh, crown
from mathutils import Vector as V
PARENT='00fa1315ec1c34302f80a39174980041b61bc5d24384b662cfd0b229daf58537'
SCOPE=('Lower the parked body and increase exposed fin within the same standing height. '
       'Carry the rear axis and trim, soften the cap and refit its artwork. Keep the wheel radii and folding path.')
RISE=.180
BASE=2.832
CAP=4.2856
SUPPORTS=('FrontSupport','MainSupport_L','MainSupport_R')
DETAILS=['Fin'+k+'_'+side for k in ['Boundary','TopBreak','FootBreak','Strip','Glint']for side in 'LR']
PARTS=['Fin','FinRear','FinInnerEdge','CapStrip_L','CapStrip_R',*DETAILS]
TRIM=['FinFrontReturn','FinSillReturn']
PREFIX='SM_TJ_'

def raised(z):
    return z+RISE*max(0.,min(1.,(z-BASE)/(CAP-BASE)))

def topology(o):
    b=bmesh.new()
    b.from_mesh(o.data)
    result=dict(vertex_count=len(b.verts),face_count=len(b.faces),open_edges=sum(not e.is_manifold for e in b.edges),
                min_area=min(p.calc_area()for p in b.faces),signed_volume=b.calc_volume(signed=True))
    b.free()
    return result

def fin(s,body):
    obj=lambda name:s.objects[PREFIX+name]
    xf=lambda o:body.matrix_world.inverted()@o.matrix_world
    report={}
    for name in PARTS:
        ob=obj(name)
        m=ob.data
        t=xf(ob)
        inverse=t.inverted()
        assert m.users==1 and not ob.modifiers and ob.type=='MESH'
        before=topology(ob)
        n=0
        for v in m.vertices:
            p=t@v.co
            if p.z<=BASE+1e-6:continue
            p.z=raised(p.z)
            if name.startswith('CapStrip'):
                p.x=-5.952+(p.x+5.952)*1.20
                p.y=(1 if p.y>0 else -1)*(.012+max(0,abs(p.y)-.023)*2.49)
            v.co=inverse@p
            n+=1
        m.update()
        after=topology(ob)
        assert n and after['min_area']>1e-10 and before['open_edges']==after['open_edges'],(name,n,before,after)
        assert before['signed_volume']*after['signed_volume']>=0
        report[name]=dict(moved=n,topology=after)
    for name in TRIM:
        ob=obj(name)
        t=xf(ob)
        inverse=t.inverted()
        n=0
        for curve in ob.data.splines:
            assert curve.type=='POLY'
            for pt in curve.points:
                p=t@pt.co.xyz
                if p.z<=BASE+1e-6:continue
                p.z=raised(p.z)
                pt.co.xyz=inverse@p
                n+=1
        ob.data.update_tag()
        report[name]=dict(moved=n)
    bpy.context.view_layer.update()
    ctrl=s.objects['CTRL_TJ_FinRear']
    axis=ctrl.parent
    assert axis.name=='FRAME_TJ_FinRear' and axis.parent==body and abs(ctrl.rotation_euler.x)<1e-7
    at_rest={child:child.matrix_world.copy()for child in ctrl.children}
    u=[xf(axis)@V((k,0,0))for k in (-.60,.60)]
    a,b=[V((p.x,p.y,raised(p.z)))for p in u]
    axis.location=(a+b)*.5
    axis.rotation_euler=(b-a).to_track_quat('X','Z').to_euler()
    bpy.context.view_layer.update()
    for o,prior in at_rest.items():
        o.matrix_parent_inverse=ctrl.matrix_world.inverted()@prior@o.matrix_basis.inverted()
    bpy.context.view_layer.update()
    drift=max(abs(x-y)for o,m in at_rest.items()for left,right in zip(m,o.matrix_world)for x,y in zip(left,right))
    assert drift<.000005
    return dict(edit=report,cap=crown.cap(body,RISE,topology),paint=crown.plate(),rest_drift=drift,axis=[list(a),list(b)],base=BASE,cap_z=CAP)

def stance(s,body):
    changed={}
    for o in [body,*[s.objects['CTRL_TJ_'+k]for k in SUPPORTS]]:
        anim=o.animation_data
        layer=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
        fc,=[fc for fc in layer.fcurves if fc.data_path=='location'and fc.array_index==2]
        target={193,601}if o==body else {1,193,601}
        edits=[]
        for key in fc.keyframe_points:
            f,z=key.co
            if f not in target:continue
            assert key.interpolation=='BEZIER'and key.handle_left_type==key.handle_right_type=='AUTO_CLAMPED'
            key.co.y+=(-RISE if o==body else RISE)
            edits.append([int(f),z,key.co.y])
        assert {e[0]for e in edits}==target
        fc.update()
        changed[anim.action.name]=edits
    s.frame_set(1)
    return changed

def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r19'
    body=s.objects['TJ • Root']
    def extent():
        def vertices(k):
            o=s.objects[PREFIX+k]
            return [(o.matrix_world@v.co).z for v in o.data.vertices]
        top=max(vertices('Fin'))
        floor=min(min(vertices(k+'_'+side+'Tyre'))for k in ['Front','Main']for side in 'LR')
        return dict(crown=top,contact=floor,height=top-floor,body_z=body.location.z)
    old=extent()
    outline=fin(s,body)
    pose=stance(s,body)
    bpy.context.view_layer.update()
    now=extent()
    for k in ['crown','contact','height']:assert abs(now[k]-old[k])<.00001,(k,old,now)
    assert abs(now['body_z']+RISE-old['body_z'])<1e-6
    bpy.data.texts['MAC • Motion review'].write('\nSTANCE   /   20\n'
        'Watch the artist-set ground transition at 193–217 and 577–601. '
        'Wheel size, travel through the bays and fold timing are inherited. No physical load is simulated.\n')
    return dict(shift=RISE,prior=old,parked=now,fin=outline,ground_keys=pose,
        qualification='Model space only. The upright spread and compression are visual estimates.')

def validate(old,new):
    result={}
    for area,before in old.items():
        after=new[area]
        if area in ('timeline','lighting','eyes'):
            assert before==after,area
            continue
        added=sorted(after.keys()-before.keys())
        removed=sorted(before.keys()-after.keys())
        allowed={'objects':crown.CAP,'shapes':crown.CAP,'slots':crown.CAP,
                 'uvs':crown.CAP+' / UV_Base','packed':crown.ART}
        assert added==([allowed[area]] if area in allowed else []),(area,added)
        assert removed==([crown.PREVIOUS] if area=='packed'else []),(area,removed)
        changed=sorted(n for n in after.keys()&before.keys() if before[n]!=after[n])
        if area=='objects':
            for n in changed:
                a,b=before[n],after[n]
                assert a[:4]+a[5:]==b[:4]+b[5:]
                if n in ['FRAME_TJ_FinRear','CTRL_TJ_FinRear']:continue
                dz=b[4][11]-a[4][11]
                assert min(abs(dz+RISE),abs(dz))<.00001,(n,dz)
                assert max(abs(x-y)for j,(x,y) in enumerate(zip(a[4],b[4]))if j!=11)<.00001,n
        elif area=='actions':
            assert set(changed)=={'AN_TJ_Settle',*('AN_TJ_GearRetract_'+k for k in SUPPORTS)},changed
        elif area=='shapes':assert changed==sorted(PREFIX+k for k in PARTS),(area,changed)
        elif area=='curves':assert set(changed)<={PREFIX+k for k in TRIM},changed
        else:assert not changed,(area,changed)
        result[area]=dict(new=added,removed=removed,changed=changed)
    return result
