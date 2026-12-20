"""Visual 31. Retain the existing cheek plates and the empty-seat layout.
Only replace the rough paint proxies and adjust the appearance of the cloth.
The letter stack is generic art based on repeated port-side footage.
The reverse face and the vacant upholstery are provisional."""
from pathlib import Path
import bpy,bmesh,math,hashlib
import print_art
from mathutils import Vector as V
PARENT='082d19aad674be1caae5887606605acf5652f5b3441b0f7914056bbe2fd02aea'
SCOPE='Replace the raised seat label placeholders with flat warning print. Adjust the existing soft covering on the seat pan and backrest. Preserve the webbing, fittings and all motion.'
CHEEKS=['SM_TJ_In_HeadCheek_'+side for side in 'LR']
CLOTH={'SM_TJ_Cushion':('PanCloth','393c34',.62),'SM_TJ_Backrest':('DeepCloth','313a38',.74)}
def pigment(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def repaint(ob,mat,index):
    mesh=ob.data
    assert mesh.users==1 and len(mesh.vertices)==326 and not mesh.uv_layers
    assert ob.material_slots[3].material.name=='M_TJ_Study_BrickKey'
    assert ob.material_slots[4].material.name=='M_TJ_Study_Linen'
    # The old raised rectangle and three diagonal bars form four loose
    # pieces. Record and remove only their vertices. All fasteners remain.
    faces=[p for p in mesh.polygons if p.material_index in (3,4)]
    gone=set(v for p in faces for v in p.vertices)
    assert len(gone)==64 and len(faces)==40,(len(gone),len(faces))
    assert all((a in gone)==(b in gone) for a,b in (e.vertices for e in mesh.edges))
    def expected():
        return sorted(tuple(v.co)for v in mesh.vertices if v.index not in gone)
    keep=expected()
    original=mesh.polygons[16]
    assert original.material_index==2
    boundary=sorted(tuple(mesh.vertices[j].co)for j in original.vertices)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[j]for j in sorted(gone)],context='VERTS')
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    assert sorted(tuple(v.co) for v in mesh.vertices)==keep
    poly,=[p for p in mesh.polygons if sorted(tuple(mesh.vertices[j].co)for j in p.vertices)==boundary]
    assert len(poly.vertices)==8 and poly.material_index==2
    rel=bpy.context.scene.objects['TJ • Root'].matrix_world.inverted()@ob.matrix_world
    # Map each side directly, without reflecting letter shapes.
    sign=1 if index==0 else -1
    assert poly.normal.y*sign>.999
    points=[rel@mesh.vertices[j].co for j in poly.vertices]
    co,si=math.cos(.18),math.sin(.18)
    x=[-sign*(v.x*co+v.z*si)for v in points]
    y=[-v.x*si+v.z*co for v in points]
    assert abs(max(x)-min(x)-.029)<.0001 and abs(max(y)-min(y)-.082)<.0001
    def unit(pts):return [(v-min(pts))/(max(pts)-min(pts))for v in pts]
    uv=mesh.uv_layers.new(name=print_art.UV,do_init=False)
    for j,s,t in zip(poly.loop_indices,unit(x),unit(y)):
        uv.data[j].uv=((index+s)*.5,t)
    ob.material_slots[3].link='OBJECT'
    ob.material_slots[3].material=mat
    poly.material_index=3
    mesh.update()
    return dict(face=poly.index,old_count=326,remaining=len(mesh.vertices),removed_only_paint_proxies=True,half=index)
def fabric(ob,key,tone,spacing):
    m=ob.material_slots[0].material.copy()
    assert m.name.startswith('M_TJ_V05_'+key)
    ob.material_slots[0].material=m
    m.name='M_TJ_V31_'+key
    m.diffuse_color=(*pigment(tone),1)
    n=m.node_tree.nodes
    ramp=n['Color Ramp'].color_ramp
    for j,a in enumerate(ramp.elements):a.color=(*(k*(.885+.23*j)for k in m.diffuse_color[:3]),1)
    get=lambda label:next(x for x in n if x.label==label)
    value=get('Tone')
    value.inputs['To Min'].default_value=.29
    value.inputs['To Max'].default_value=1.71
    get('Woven grain').inputs['Strength'].default_value=.445
    get('Woven grain').inputs['Distance'].default_value=.00057
    get('Soft creases').inputs['Strength'].default_value=.71
    get('Soft creases').inputs['Distance'].default_value=.0034
    layer=ob.data.uv_layers['UV_V05_Fabric']
    for loop in layer.data:loop.uv*=spacing
    ob.data.update()
    return dict(material=m.name,colour=tone,frequency=spacing,variation=[.29,1.71])
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r30' and s.frame_current==1
    image,material=print_art.draw()
    cheek={name:repaint(s.objects[name],material,j)for j,name in enumerate(CHEEKS)}
    cloth={name:fabric(s.objects[name],*args)for name,args in CLOTH.items()}
    bpy.context.view_layer.update()
    assert image.users==1 and material.users==2
    return dict(cheek=cheek,cloth=cloth,print_sha=hashlib.sha256(image.packed_file.data).hexdigest(),
        limits='The opposite side is inferred. No additional seat controls, moving parts, belt changes or seat identity claims. Colour and weave scale chosen visually.')
def validate(a,b):
    diff={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert b[k]==v,k
            continue
        added=sorted(b[k].keys()-v.keys())
        assert not v.keys()-b[k].keys()
        assert added=={'packed':[print_art.NAME],'uvs':[s+' / '+print_art.UV for s in CHEEKS]}.get(k,[]),(k,added)
        changed=sorted(j for j in v if b[k][j]!=v[j])
        allow={'shapes':CHEEKS,'slots':CHEEKS+list(CLOTH),'uvs':[n+' / UV_V05_Fabric'for n in CLOTH]}.get(k,[])
        assert changed==sorted(allow),(k,changed)
        diff[k]=dict(changed=changed,new=added,removed=[])
    return diff
