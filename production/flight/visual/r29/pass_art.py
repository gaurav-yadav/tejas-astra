"""Upper left return. Use the shared layout seen beside the small left
instrument. Widths, colours and depth are illustrative. No control identity,
interaction, lamp emission or switch action is implied."""
import math,bpy,bmesh
from mathutils import Vector as V,Matrix
PARENT='53ee26f324f05885d99a4775e0cdba670cee3c940210ca59b49110ea6eb5f197'
SCOPE='Place the amber and dark cap inboard of the upper left display and restore its dark outboard return and small pale ring.'
NAME='SM_TJ_In_ShoulderKeys_L'
NEW='SM_TJ_In_StandbyReturns_L'
base=V((3.422,0,2.38))
a=math.radians(11)
U,T,Z=V((0,1,0)),V((math.sin(a),0,math.cos(a))),V((-math.cos(a),0,math.sin(a)))
def project(p):
    return tuple(axis.dot(p-base)*1000 for axis in (U,T,Z))
def point(u,t,z):
    return base+.001*(u*U+t*T+z*Z)
def inspect(m):
    bm=bmesh.new()
    bm.from_mesh(m)
    try:
        assert all(e.is_manifold for e in bm.edges)
        assert min(f.calc_area()for f in bm.faces)>1e-11
        assert not any(v.co.length>10 for v in bm.verts)
        return round(bm.calc_volume(),12)
    finally:bm.free()
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r28'and s.frame_current==1
    root=s.objects['TJ • Root']
    ob=s.objects[NAME]
    rel=root.matrix_world.inverted()@ob.matrix_world
    inv=rel.inverted()
    m=ob.data
    assert m.users==1 and len(m.vertices)==492 and not m.uv_layers
    assert [x.name for x in m.materials][2:6]==['M_TJ_Study_'+k for k in ('Gunmetal','Black','Amber','Oxide')]
    before=[v.co.copy()for v in m.vertices]
    # Keep the cap assembly and the five lower keys in the original mesh.
    # Only the 56 vertices of the old outboard accent move.
    for j in range(96,152):
        u,t,z=project(rel@before[j])
        assert 179.49<u<196.51 and 66.49<t<87.51
        if j<112:
            u,t=92.45+(u-188)*1.045,85.4+(t-77)*2.25
        elif j<136:
            u,t=92.45+(u-188)*1.24,76.6+(t-77)*1.37
        else:
            u,t=92.45+(u-188)*2.84,76.6+(t-77)*1.93
        m.vertices[j].co=inv@point(u,t,z)
    for f in m.polygons:
        if 136<=f.vertices[0]<152:
            assert f.material_index==4
            f.material_index=3
    m.update()
    assert [j for j,v in enumerate(m.vertices)if v.co!=before[j]]==list(range(96,152))
    original=inspect(m)
    verts=[];faces=[];materials=[]
    def prism(coords,start,end,material):
        i=len(verts);n=len(coords)
        verts.extend(point(u,t,z)for z in (start,end)for u,t in coords)
        faces.extend([tuple(range(i,i+n)),tuple(reversed(range(i+n,i+2*n)))])
        faces.extend((i+j,i+n+j,i+n+(j+1)%n,i+(j+1)%n)for j in range(n))
        materials.extend([material]*(n+2))
    def box(u,t,w,h,start,end,k,r=1.4):
        x,y=u-w*.5,t-h*.5
        prism([(x+r,y),(x+w-r,y),(x+w,y+r),(x+w,y+h-r),(x+w-r,y+h),(x+r,y+h),(x,y+h-r),(x,y+r)],start,end,k)
    def disk(u,t,r,start,end,k):
        prism([(u+r*math.cos(i*math.pi/12),t+r*math.sin(i*math.pi/12))for i in range(24)],start,end,k)
    # Dark horizontal return. The smaller outer square and the ring are
    # separate surface cues, not readable lettering or active instruments.
    box(193.55,75.0,27.1,25.4,7,14.15,2)
    box(193.55,75.0,25.8,24.1,14,14.7,0)
    box(187.95,97.7,15.75,16.6,7,15.0,3)
    box(187.95,97.7,12.45,13.3,14.8,15.46,5)
    disk(195.8,72.9,3.22,14.5,16.9,3)
    disk(195.8,72.9,2.46,16.7,17.4,6)
    disk(195.8,72.9,1.70,17.2,17.9,3)
    # Two short slants on the black cap. The surrounding bevel remains dark.
    for off in (-3.0,3.0):
        prism([(92.45+u,76.6+off-.59*u+d)for u,d in [(-4.4,-1.35),(4.4,-1.35),(4.4,1.35),(-4.4,1.35)]],23.35,23.77,4)
    mesh=bpy.data.meshes.new(NEW+' • art')
    mesh.from_pydata(verts,[],faces)
    for v in m.materials[:7]:mesh.materials.append(v)
    for f,k in zip(mesh.polygons,materials):f.material_index=k
    mesh.update()
    assert not mesh.validate(verbose=False)
    shape=inspect(mesh)
    piece=bpy.data.objects.new(NEW,mesh)
    ob.users_collection[0].objects.link(piece)
    piece.parent=ob.parent
    piece.matrix_parent_inverse=ob.matrix_parent_inverse
    piece.matrix_basis=ob.matrix_basis
    for v in mesh.vertices:v.co=inv@v.co
    mesh.update()
    bev=piece.modifiers.new('Edge glints','BEVEL')
    bev.width=.000122
    bev.segments=2
    bev.limit_method='ANGLE'
    bev.angle_limit=.48
    bpy.context.view_layer.update()
    assert (piece.matrix_world.translation-ob.matrix_world.translation).length<1.e-6
    assert len(mesh.vertices)==len(verts) and not piece.animation_data
    for v,p in zip(mesh.vertices,verts):assert (rel@v.co-p).length<1.e-6
    return dict(local_range=[96,151],retained_row=5,volumes=[original,shape],added=piece.name,
        limit='Within the visual panel only. Stand and installed photographs differ. No labels or switch mapping.')
def validate(a,b):
    delta={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k],k
            continue
        new=sorted(b[k].keys()-v.keys())
        changed=sorted(n for n in v if v[n]!=b[k][n])
        assert not v.keys()-b[k].keys()
        assert new==([NEW]if k in ('objects','shapes','slots')else []),(k,new)
        assert changed==([NAME]if k=='shapes'else []),(k,changed)
        delta[k]=dict(changed=changed,new=new,removed=[])
    return delta
