"""Set up new packed paint layers without changing any inherited packed bytes."""
import bpy,hashlib,json
from pathlib import Path
from mathutils import Vector as V
from parts import srgb

scene=bpy.context.scene
root=scene.objects['TJ • Root']
art=Path.cwd()/'.research/mac-visual-r04/art'
proof=json.loads((art/'proof.json').read_text())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def guard():
    paint=Path.cwd()/'production/assembly/paint.py'
    for name,sha in proof['inputs'].items():
        p=paint if name==paint.name else Path(__file__).resolve().parent/name
        assert digest(p)==sha
def obj(stem):
    o=scene.objects['SM_TJ_'+stem]
    assert o.type=='MESH'
    return o
def space(o):
    return root.matrix_world.inverted()@o.matrix_world
def pack(key,*,raw=False):
    path=art/(key+'.png')
    name='TJ • V04 • '+key
    assert name not in bpy.data.images
    assert digest(path)==proof['plates'][path.name]
    image=bpy.data.images.load(str(path),check_existing=False)
    image.name=name
    if raw:image.colorspace_settings.name='Non-Color'
    else:assert image.colorspace_settings.name=='sRGB'
    image.pack()
    assert image.packed_file and hashlib.sha256(image.packed_file.data).hexdigest()==digest(path)
    image.filepath='//paint/V04-'+key+'.png'
    for packed in image.packed_files:packed.filepath=image.filepath
    return image

def artwork():
    # Only the small plates with recorded edits are replaced. Keep the earlier data and UVs.
    r={}
    for key in ('Fin','Fuselage','Cheeks','Wings'):
        new=pack(key)
        old=bpy.data.images['TJ • '+key+' • LA-5097']
        assert new.size[:]==old.size[:] and new.alpha_mode==old.alpha_mode
        users=[]
        for m in list(bpy.data.materials):
            if not m.node_tree:continue
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image==old:
                    users.append(m.name)
                    n.image=new
        assert users,key
        old.use_fake_user=True
        r[key]=dict(plate=new.name,users=sorted(users),sha256=proof['plates'][key+'.png'])
    return r

def add_uv(o,name,mapper):
    """Project onto selected triangles in the existing mesh, with parked blank edges."""
    import numpy as np
    m=o.data
    assert m.users==1 and not m.uv_layers.get(name)
    w=space(o)
    pts=[w@v.co for v in m.vertices]
    a=np.full((len(m.loops),2),-1.,dtype='f')
    selected=0
    for p in m.polygons:
        coords=[pts[j] for j in p.vertices]
        mapped=mapper(p,coords)
        if mapped is None:continue
        assert len(mapped)==len(p.vertices)
        a[list(p.loop_indices)]=mapped
        selected+=1
    assert selected and np.isfinite(a).all(),o.name
    index=m.uv_layers.active_index
    uv=m.uv_layers.new(name=name,do_init=False)
    uv.data.foreach_set('uv',a.ravel())
    m.uv_layers.active_index=max(0,index)
    return selected

def isolated(o,idx,label):
    slot=o.material_slots[idx];source=slot.material
    name='M_TJ_V04_'+label
    assert name not in bpy.data.materials
    m=source.copy();m.name=name
    slot.link='OBJECT';slot.material=m
    return m
def ink(m,uv,image,swatch,amount=1.,channel=None,glow=0.,rough=None):
    """Data mask over base pigment. Existing relief, alpha and roughness stay independent."""
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    p=nodes['Principled BSDF'];base=p.inputs['Base Color']
    def node(kind,label,x,y):
        n=nodes.new('ShaderNode'+kind);n.label=label
        n.location=(p.location[0]+x,p.location[1]+y)
        return n
    uvnode=node('UVMap','Artwork on the face',-1550,-1140);uvnode.uv_map=uv
    tex=node('TexImage',image.name,-1290,-1140)
    tex.image=image;tex.extension='CLIP';tex.interpolation='Linear'
    link(uvnode.outputs[0],tex.inputs[0])
    signal=tex.outputs[0]
    if channel is not None:
        channel_node=node('SeparateColor','Printed groups',-978,-1111)
        link(signal,channel_node.inputs[0]);signal=channel_node.outputs[channel]
    alpha=node('Math','Ink density',-712,-1084);alpha.operation='MULTIPLY'
    alpha.inputs[1].default_value=amount;link(signal,alpha.inputs[0])
    blend=node('MixRGB','Paint and type',-299,-984)
    link(alpha.outputs[0],blend.inputs[0])
    if base.is_linked:link(base.links[0].from_socket,blend.inputs[1])
    else:blend.inputs[1].default_value=base.default_value
    blend.inputs[2].default_value=srgb(swatch)
    link(blend.outputs[0],base)
    if glow:
        assert not p.inputs['Emission Strength'].is_linked
        boost=node('Math','Quiet contrast in shade',-306,-1372)
        boost.operation='MULTIPLY';boost.inputs[1].default_value=glow
        link(signal,boost.inputs[0])
        p.inputs['Emission Color'].default_value=srgb(swatch)
        link(boost.outputs[0],p.inputs['Emission Strength'])
    if rough is not None:
        assert not p.inputs['Roughness'].is_linked
        p.inputs['Roughness'].default_value=m.roughness=rough
    return m.name
