"""V37 · small contrast on the closed right cap.

AW 00:39 and 00:41 and f03780 show the patch behind the existing pair
of outlined returns. 0839–0842 show a substantially brighter rectangle.
Treat it as a shallow change in finish. Neither the cause of that change
nor its counterpart to port is established. Art coordinates only.
"""
import bpy,bmesh
from mathutils import Vector
from cutline import get


def paint():
    key='M_TJ_V37_Recess'
    assert key not in bpy.data.materials
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    c=(.092,.112,.132,1.)
    m.diffuse_color=c
    m.roughness=.246
    m.metallic=.215
    nodes=m.node_tree.nodes
    bs=nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=c
    bs.inputs['Metallic'].default_value=m.metallic
    bs.inputs['Roughness'].default_value=m.roughness
    bs.inputs['Coat Weight'].default_value=.32
    bs.inputs['Coat Roughness'].default_value=.138
    from weather import grain
    grain(m,amount=.126,gloss=.039,scale=118,relief=.00006)
    return m


def recess(obj):
    m=obj.data
    assert len(m.vertices)==714 and len(m.materials)==2
    assert m.materials[0].name=='M_TJ_V11End_V1_ChuteSkin'
    m.materials.append(paint())
    m.materials.append(bpy.data.materials['M_TJ_V1_ChuteEdge'])
    b=bmesh.new()
    b.from_mesh(m)
    b.verts.ensure_lookup_table()
    old=[v.co.copy() for v in b.verts]
    # Pull the two existing rows slightly apart on the curved skin. Keep
    # the rim, split, underside and lining vertices at the original positions.
    for row,z in [(7,2.6177),(8,2.6499)]:
        for i in range(5,13):
            k=row*17+i
            x0=old[k]
            x1=old[k+(-17 if row==7 else 17)]
            w=.51 if i in (5,12) else 1.
            b.verts[k].co=x0.lerp(x1,w*(z-x0.z)/(x1.z-x0.z))
    def get_face(j):
        i=17*7+j
        face=b.faces.get([b.verts[t] for t in (i,i+1,i+18,i+17)])
        assert face is not None and face.material_index==0
        return face
    region=[get_face(i)for i in range(6,11)]
    b.normal_update()
    for width,depth,slot in ((.00126,0.,0),(.00062,-.00038,3),(.00068,-.00014,2)):
        border=bmesh.ops.inset_region(b,faces=region,thickness=width,depth=depth,
                        use_boundary=True,use_even_offset=True,use_relative_offset=False,
                        use_interpolate=True)['faces']
        assert len(border)==12 and all(face.is_valid for face in region)
        for f in border:
            f.material_index=slot
            f.smooth=slot==0
        b.normal_update()
    for f in region:
        f.material_index=2
        f.smooth=True
    b.normal_update()
    assert all(e.is_manifold for e in b.edges)
    b.to_mesh(m)
    b.free()
    m.update()
    assert not m.validate()
    assert all((m.vertices[i].co-q).length<1e-7 for i,q in enumerate(old)
               if i//17 not in (7,8) or not 5<=i%17<=12)
    return dict(vertices=len(m.vertices),faces=len(m.polygons),target=obj.name)


def apply():
    assert bpy.app.background
    return recess(get('V1_ChuteClosed_R'))
