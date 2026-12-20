"""A slender, dark insert around the two outer screens. Projection and
colour estimates from Frontlines, the vacant DDR panel and LIMA.
Thousandths of a model unit in a local panel frame. No equipment fit.
"""
import math,bpy,bmesh
from mathutils import Vector as V
PARENT='057732b1332ee449ed876c43fe467bc78dfdb736cdad28e8b19fb437e49bf278'
SCOPE='Round the inside corners of the outer display surrounds on two removable meshes, preserving the display faces, controls and artwork.'
a=math.radians(11)
o=V((3.422,0,2.38))
U,T,Z=V((0,-1,0)),V((math.sin(a),0,math.cos(a))),V((-math.cos(a),0,math.sin(a)))
def panel(u,t,d):
    return o+.001*(u*U+t*T+d*Z)
def local(p):
    return tuple(q.dot(p-o)*1000. for q in (U,T,Z))
parts={'left':'SM_TJ_In_GlassEdge_L','right':'SM_TJ_In_GlassEdge_R'}
N=8
H=57.25
# Half-width, corner radius, projection in front of the existing glass.
# The outer land laps into the raised surround. The back remains clear
# of the entire active quad, even in the four masked corner regions.
profile=[
 (58.56,1.50,.14),(58.56,1.50,1.60),
 (57.40,5.55,1.60),(57.04,5.23,1.52),
 (56.79,5.01,1.31),(56.73,4.96,1.06),
 (56.73,4.96,.14)]
def build(name,side):
    s=bpy.context.scene
    ref=s.objects['SM_TJ_In_Frame_'+side]
    parent=ref.parent
    assert parent.name=='TJ • Root'and name not in s.objects
    screen=s.objects['SM_TJ_In_Display_'+side]
    xf=parent.matrix_world.inverted()@screen.matrix_world
    u,v,z=local(sum((xf@p.co for p in screen.data.vertices),V())/4)
    assert abs(abs(u)-151)<.001 and abs(v+25)<.001 and abs(z-28.5)<.001
    middle=panel(u,v,z)
    verts=[];faces=[];loops=[]
    for h,r,d in profile:
        ring=[]
        for i,(x,y)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(N+1):
                t=.5*math.pi*(i+j/N)
                du=x*(h-r)+r*math.cos(t)
                dv=y*(h-r)+r*math.sin(t)
                ring.append(len(verts))
                verts.append((du*U+dv*T+d*Z)*.001)
        loops.append(ring)
    for idx,start in enumerate(loops):
        end=loops[(idx+1)%len(loops)]
        for i in range(len(start)):
            j=(i+1)%len(start)
            faces.append((start[i],start[j],end[j],end[i]))
    mesh=bpy.data.meshes.new(name+' • curved corners')
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(bpy.data.materials['M_TJ_Study_Black'])
    for p in mesh.polygons:
        p.use_smooth=1<=p.index//len(loops[0])<len(loops)-1
    mesh.update()
    assert not mesh.validate()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    try:
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert min(f.calc_area()for f in bm.faces)>1.e-11
        assert bm.calc_volume(signed=True)>0.
    finally:bm.free()
    ob=bpy.data.objects.new(name,mesh)
    ref.users_collection[0].objects.link(ob)
    ob.parent=parent
    ob.location=middle
    ob['Visual study']='Removable edge. Estimated from image appearance. No screen or hardware assignment.'
    return dict(object=ob.name,vertices=len(verts),faces=len(faces),centre=[u,v,z],display=screen.name)
def apply():
    scene=bpy.context.scene
    assert bpy.app.background and scene['Mac study']=='mac-visual-r37' and scene.frame_current==1
    out={side:build(name,side)for side,name in parts.items()}
    bpy.context.view_layer.update()
    return dict(inserts=out,profile_art=profile,limit='Rounded cutout, depth and size estimated. Centre display left alone.')
def validate(a,b):
    delta={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k]
            continue
        new=sorted(b[k].keys()-v.keys())
        assert not v.keys()-b[k].keys()
        assert all(b[k][name]==value for name,value in v.items()),k
        assert new==(sorted(parts.values())if k in ('objects','shapes','slots')else []),(k,new)
        delta[k]=dict(changed=[],new=new,removed=[])
    return delta
