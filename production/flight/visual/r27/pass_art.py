"""Consider the striped surround on the right only. Paint four existing
caps with an original swatch. Reference positions are visual estimates.
No new parts, text, controls, lights or animation are added.
"""
import bpy,hashlib
from pathlib import Path
from math import radians,cos,sin
from mathutils import Vector
PARENT='7a46f66c25fcb90085afaef807c5e5b8cf6074ceaa3b0d4e5eb8477befa6a5b4'
SCOPE='Paint the narrow diagonal surround, subdued divided centre and two small pairs of indistinct paint marks on the existing right-hand surfaces.'
NAME='SM_TJ_In_ShoulderKeys_R'
MATERIAL='M_TJ_V27_RightSurround'
IMAGE='TJ • V27 • Right surround'
UV='Right detail'
TILES={1:('M_TJ_V03_Gunmetal',24,20,204,240),11:('M_TJ_Study_BrickKey',272,50,156,180),
       31:('M_TJ_Study_Black',470,50,156,180),41:('M_TJ_Study_Black',57,272,650,100)}
DIGEST='499aacc198fc2cd25bb2cb66c0335b5800fb91e93f22ae46b59710d078f305d6'
sha=lambda x:hashlib.sha256(x).hexdigest()
def positions(me):
    return sha(repr(([tuple(v.co)for v in me.vertices],[tuple(p.vertices)for p in me.polygons],
        [tuple(v.vector)for v in me.corner_normals])).encode())
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r26'
    ob=s.objects[NAME];mesh=ob.data
    assert not ob.animation_data and mesh.users==1 and len(mesh.polygons)==220 and len(mesh.uv_layers)==0
    initial=positions(mesh)
    original=[p.material_index for p in mesh.polygons]
    source=Path(__file__).with_name('surround.png')
    assert sha(source.read_bytes())==DIGEST
    im=bpy.data.images.load(str(source),check_existing=False)
    im.name=IMAGE
    im.pack()
    im.filepath='//study/right-surround27.png'
    for q in im.packed_files:q.filepath=im.filepath
    assert im.colorspace_settings.name=='sRGB'and list(im.size)==[768,384]and sha(im.packed_file.data)==DIGEST
    # The printed surface has no emission.
    mat=bpy.data.materials.new(MATERIAL)
    mat.use_nodes=True
    tree=mat.node_tree;nodes=tree.nodes
    p=nodes['Principled BSDF']
    p.inputs['Metallic'].default_value=.075
    p.inputs['Roughness'].default_value=.475
    p.inputs['Specular IOR Level'].default_value=.23
    tx=nodes.new('ShaderNodeTexImage');tx.location=(-479,286)
    tx.image=im;tx.extension='EXTEND';tx.interpolation='Linear'
    co=nodes.new('ShaderNodeUVMap');co.location=(-720,286)
    co.uv_map=UV
    tree.links.new(co.outputs[0],tx.inputs[0])
    tree.links.new(tx.outputs[0],p.inputs['Base Color'])
    nodes.active=tx
    slot=len(mesh.materials);mesh.materials.append(mat)
    uv=mesh.uv_layers.new(name=UV,do_init=False)
    rel=s.objects['TJ • Root'].matrix_world.inverted()@ob.matrix_world
    # Reuse the existing 11 degree panel basis in refine.py to orient the art.
    up=Vector((sin(radians(11)),0,cos(radians(11))))
    details={}
    for index,(prior,x,y,w,h)in TILES.items():
        face=mesh.polygons[index]
        assert ob.material_slots[face.material_index].material.name==prior and face.normal.x<-.95,(index,prior,face.material_index,ob.material_slots[face.material_index].material.name,list(face.normal))
        assert len(face.vertices)==8
        coords=[rel@mesh.vertices[j].co for j in face.vertices]
        horizontal=[-v.y for v in coords];vertical=[up.dot(v)for v in coords]
        def normalise(values):return [(v-min(values))/(max(values)-min(values))for v in values]
        for i,a,b in zip(face.loop_indices,normalise(horizontal),normalise(vertical)):
            uv.data[i].uv=((x+w*a)/im.size[0],1-(y+h*(1-b))/im.size[1])
        face.material_index=slot
        details[index]=dict(prior=prior,rectangle=[x,y,w,h],slot=slot)
    mesh.update();bpy.context.view_layer.update()
    assert [i for i,v in enumerate(original)if mesh.polygons[i].material_index!=v]==list(TILES)
    assert positions(mesh)==initial and mat.users==1 and im.users==1
    return dict(paint=details,bitmap=DIGEST,draw=sha(source.with_name('marks.js').read_bytes()),
        coordinates_faces_and_normals=initial,limit='Pale shapes and centre colour are provisional. They encode no identity or control assignment.')
def validate(a,b):
    report={}
    for k,v in a.items():
        if not isinstance(v,dict):
            assert v==b[k]
            continue
        changed=sorted(n for n in v.keys()&b[k].keys()if v[n]!=b[k][n])
        added=sorted(b[k].keys()-v.keys())
        assert not v.keys()-b[k].keys()
        assert added=={'packed':[IMAGE],'uvs':[NAME+' / '+UV]}.get(k,[]),(k,added)
        assert changed==([NAME]if k in ('slots','shapes')else []),(k,changed)
        report[k]=dict(changed=changed,new=added,removed=[])
    return report
