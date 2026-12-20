"""Match the visible five light caps under the left upper face.
Use the installed panel mesh and its existing finishes. No switch action is assigned.
"""
import bpy,bmesh
from mathutils import Vector
import math


def fit():
    s=bpy.context.scene
    o=s.objects['SM_TJ_In_ShoulderKeys_L']
    mesh=o.data
    assert mesh.users==1 and not mesh.uv_layers and len(mesh.vertices)==428
    assert o.material_slots[6].material.name=='M_TJ_Study_Pearl'
    assert o.material_slots[1].material.name=='M_TJ_Study_GreyKey'
    m=s.objects['TJ • Root'].matrix_world.inverted()@o.matrix_world
    assert max(abs(v) for v in (m.to_3x3().to_euler()))<.001
    b=bmesh.new()
    b.from_mesh(mesh)
    b.verts.ensure_lookup_table()
    original=list(b.verts)
    for j in range(6):
        group=original[16*j:16*j+16]
        assert {f.material_index for v in group for f in v.link_faces}=={j%2}
        centre=sum((v.co for v in group),Vector())/len(group)
        y=(m@centre).y
        assert abs(y-(.114+.018*(j//2)))<1.e-5
        for v in group:
            v.co.y+=.114+.0165*(j//2)-y
            if j%2:
                v.co.y+=(v.co.y-(centre.y+.114+.0165*(j//2)-y))*.17
                vertical=Vector((math.sin(math.radians(11)),0,math.cos(math.radians(11))))
                v.co+=vertical*(v.co-centre).dot(vertical)*.19
                for f in v.link_faces:f.material_index=6
    copy_from=original[64:96]
    copies=[]
    for ix in (1,2):
        dupe=bmesh.ops.duplicate(b,geom=copy_from+list({q for v in copy_from for q in v.link_edges})+
            list({f for v in copy_from for f in v.link_faces}))
        verts=[v for v in dupe['geom'] if isinstance(v,bmesh.types.BMVert)]
        assert len(verts)==32
        for v in verts:v.co.y+=.0165*ix
        copies.append(verts)
    assert len(b.verts)==492 and all(e.is_manifold for e in b.edges)
    assert all(f.calc_area()>1e-11 for f in b.faces)
    b.to_mesh(mesh);b.free();mesh.update()
    return dict(name=o.name,finish='M_TJ_Study_Pearl',visible=5,
                prior=3,centre_y=[.114+.0165*i for i in range(5)])
