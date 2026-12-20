"""A local visual study of the return below the keypad, viewed from
the seat. Relative sizes in the existing artist's panel coordinates.
"""
import bpy,math,bmesh
from mathutils import Vector as V
PARENT='461d0c62de2b5cf0a140bc44ad65971a3e749147c7a3b62c30855b8d1a86ffe3'
a=math.radians(11.)
o=V((3.422,0,2.38))
U,T,Z=V((0,-1,0)),V((math.sin(a),0,math.cos(a))),V((-math.cos(a),0,math.sin(a)))
def panel(u,v,d):
    return o+.001*(u*U+v*T+d*Z)
def local(p):
    return tuple(q.dot(p-o)*1000. for q in (U,T,Z))
FRAME='SM_TJ_In_Frame_centre'
def source():
    s=bpy.context.scene
    assert bpy.app.background and s['Mac study']=='mac-visual-r41'and s.frame_current==1
    ob=s.objects[FRAME]
    assert ob.parent==s.objects['TJ • Root'] and len(ob.data.vertices)==96
    q=ob.parent.matrix_world.inverted()@ob.matrix_world
    v=[local(q@ob.data.vertices[i].co)for i in ob.data.polygons[6].vertices]
    assert len(v)==4 and all(abs(y+34.)<.003 for x,y,d in v)
    assert all(abs(abs(x)-65.)<.51 for x,y,d in v)
    return ob
SCOPE='Test a narrow grey land, dark shoulders and a pale centre fitting below the keypad, above the lower central screen.'
NAME='SM_TJ_In_CentreReturn'
def apply():
    ref=source()
    m=ref.data
    assert m.users==1 and m.polygons[6].material_index==0
    m.materials.append(bpy.data.materials['M_TJ_V03_Edge'])
    m.polygons[6].material_index=len(m.materials)-1
    m.update()
    s=bpy.context.scene
    assert NAME not in s.objects
    # Retain the keyed fascia and its caps. Seat the treatment on the existing land.
    palette=['M_TJ_V03_Edge','M_TJ_V03_Panel','M_TJ_V03_Gunmetal',
             'M_TJ_V03_Spun','M_TJ_V03_Oxide','M_TJ_Study_Black']
    origin=panel(0,-25,18)
    shapes=[]
    vs=[];fs=[]
    def form(label,centre,profile,ring,face):
        start=len(fs)
        x,y=centre
        previous=None
        for depth,params,side in profile:
            points=ring(*params)
            loop=[]
            for u,v in points:
                loop.append(len(vs))
                vs.append(panel(x+u,y+v,depth)-origin)
            if previous is None:
                fs.append((loop[::-1],side,False))
            else:
                assert len(previous)==len(loop)
                for i in range(len(loop)):
                    j=(i+1)%len(loop)
                    fs.append(([previous[i],previous[j],loop[j],loop[i]],side,True))
            previous=loop
        fs.append((loop,face,False))
        shapes.append(dict(name=label,start=start,count=len(fs)-start,front=profile[-1][0]))
    def rect(w,h,r):
        return [(cx*(w-r)+r*math.cos(t),cy*(h-r)+r*math.sin(t))
            for i,(cx,cy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for t in [(i+j/4.)*math.pi*.5 for j in range(5)]]
    def roundel(r):
        return [(r*math.cos(i*math.pi/10),r*math.sin(i*math.pi/10)) for i in range(20)]
    # Artist estimates based on three separate projections. Reach back
    # into the existing fascia. Leave the end caps and legends untouched.
    form('return',(0,-25.5),[(8.9,(55.3,8.8,1.5),0),
        (28.9,(55.3,8.8,1.5),0),(30.0,(55.2,8.7,1.4),1),
        (30.5,(54.85,8.35,1.05),1),(30.7,(54.48,7.98,.68),1)],rect,1)
    form('dark ledge',(0,-24.1),[(30.4,(48.8,7.28,3.8),2),
        (31.82,(48.8,7.28,3.8),2),(32.38,(48.25,6.73,3.25),4)],rect,2)
    form('short centre plate',(0,-25.1),[(31.91,(22.7,6.72,1.71),0),
        (33.7,(22.7,6.72,1.71),0),(34.19,(22.38,6.4,1.39),3),
        (34.31,(22.06,6.08,1.07),3)],rect,1)
    for sign in (-1,1):
        at=(41.82*sign,-24.7)
        form('outer ring',at,[(32.03,(5.9,),2),(33.05,(5.9,),2),(33.7,(5.45,),4),
            (33.92,(4.85,),4),(33.99,(4.23,),0),(33.68,(3.6,),2),
            (33.68,(3.21,),2),(34.54,(3.14,),0),(34.83,(2.91,),3),
            (35.02,(2.36,),3),(35.11,(1.7,),3)],roundel,1)
        form('neighbour',(31.1*sign,-25.),[(32.1,(2.62,),2),(33.6,(2.62,),2),
             (34.2,(2.21,),4),(34.42,(1.64,),3)],roundel,4)
        form('centre dot',(18.1*sign,-26.6),[(34.17,(1.84,),0),(34.52,(1.84,),0),
             (34.73,(1.47,),2),(34.77,(1.05,),0)],roundel,2)
    form('centre round',(0,-25.1),[(34.12,(4.02,),0),(34.91,(4.02,),0),
        (35.43,(3.69,),3),(35.67,(2.91,),3),(35.83,(2.29,),4),
        (35.86,(1.62,),2)],roundel,4)
    mesh=bpy.data.meshes.new(NAME+' • trim')
    mesh.from_pydata(vs,[],[v for v,m,h in fs])
    for n in palette:mesh.materials.append(bpy.data.materials[n])
    for poly,(_,mat,smooth) in zip(mesh.polygons,fs):
        poly.use_smooth=smooth
        poly.material_index=mat
    mesh.update()
    assert not mesh.validate()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    try:
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(f.calc_area()>1.e-11 for f in bm.faces)
        assert bm.calc_volume(signed=True)>0.
    finally:bm.free()
    art=bpy.data.objects.new(NAME,mesh)
    ref.users_collection[0].objects.link(art)
    art.parent=ref.parent
    art.location=origin
    art['Visual study']='Removable static trim. Sizes, relief and finish estimated. No system assignment.'
    bpy.context.view_layer.update()
    return dict(object=NAME,rim_face=6,rim_finish=m.materials[-1].name,vertices=len(vs),faces=len(fs),pieces=shapes,
        limit='Approximate photographic appearance only. Count, position, depth and sheen are provisional.')
def validate(a,b):
    changes={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k],k
            continue
        new=sorted(b[k].keys()-v.keys())
        assert not v.keys()-b[k].keys()
        altered=sorted(n for n,value in v.items()if b[k][n]!=value)
        assert altered==([FRAME] if k in ('shapes','slots')else []),k
        assert new==([NAME]if k in ('objects','shapes','slots')else []),(k,new)
        changes[k]=dict(changed=altered,new=new,removed=[])
    return changes
