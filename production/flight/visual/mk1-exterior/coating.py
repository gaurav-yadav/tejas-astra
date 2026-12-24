"""Attach original packed surface data in the closed pose.
Preserve the old base colour, markings, normal chain and roughness response.
Each new node layout belongs to a material copy unless the input is already
unique to one of the edited parts. UV coordinates move with the surface.
"""
import bpy,hashlib
from pathlib import Path

def texture(name,file):
    assert name not in bpy.data.images
    path=Path(__file__).resolve().parents[4]/'.research/mk1-exterior/art'/file
    image=bpy.data.images.load(str(path),check_existing=False)
    image.name=name
    image.colorspace_settings.name='Non-Color'
    image.pack()
    image.filepath='//Textures/Exterior/'+file
    assert image.packed_file and image.packed_file.data==path.read_bytes()
    return image

def attribute(ob,name,projection):
    m=ob.data
    assert ob.type=='MESH'and m.users==1 and name not in m.uv_layers
    active=m.uv_layers.active
    uv=m.uv_layers.new(name=name,do_init=False)
    for p in m.polygons:
        coords=projection(p,[m.vertices[i].co for i in p.vertices])
        for i,point in zip(p.loop_indices,coords,strict=True):
            uv.data[i].uv=point
    if active:m.uv_layers.active=active
    m.update()

def layer(src,key,uv,image,contrast=.94,rough=.50,relief=.0035,strength=.39):
    label='M_TJ_'+key+'_'+src.name.removeprefix('M_TJ_')
    assert not bpy.data.materials.get(label)
    mat=src.copy()
    mat.name=label
    nt=mat.node_tree
    links=nt.links
    target=nt.nodes['Principled BSDF']
    ins=target.inputs
    def new(node,tag,x,y):
        obj=nt.nodes.new('ShaderNode'+node)
        obj.name=obj.label=key+' · '+tag
        obj.location=target.location.x+x,target.location.y+y
        obj.width=177
        return obj
    def element(kind,tag,x,y,a,b):
        o=new('Math',tag,x,y);o.operation=kind
        for i,q in enumerate((a,b)):
            if hasattr(q,'node'):links.new(q,o.inputs[i])
            else:o.inputs[i].default_value=q
        return o.outputs[0]
    def feed(socket,to):
        if socket.is_linked:links.new(socket.links[0].from_socket,to)
        else:to.default_value=socket.default_value
    attr=new('UVMap','Coordinates',-1540,-1350);attr.uv_map=uv
    tex=new('TexImage','Finish · colour, roughness, relief',-1300,-1350)
    tex.image=image;tex.extension='EXTEND';tex.interpolation='Linear';tex.width=236
    links.new(attr.outputs['UV'],tex.inputs['Vector'])
    sep=new('SeparateColor','Response',-1020,-1350)
    links.new(tex.outputs['Color'],sep.inputs['Color'])
    reflect=element('MULTIPLY','Pigment variation',-781,-1105,sep.outputs[0],255./168.)
    mx=new('MixRGB','Coating and wear',-520,-1150);mx.blend_type='MULTIPLY'
    mx.inputs[0].default_value=contrast
    feed(ins['Base Color'],mx.inputs[1])
    links.new(reflect,mx.inputs[2]);links.new(mx.outputs[0],ins['Base Color'])
    offset=element('SUBTRACT','Sheen reference',-781,-1364,sep.outputs[1],128./255.)
    scale=element('MULTIPLY','Sheen range',-552,-1364,offset,rough)
    add=new('Math','Finish variation',-320,-1364)
    add.operation='ADD';add.use_clamp=True
    feed(ins['Roughness'],add.inputs[0])
    links.new(scale,add.inputs[1]);links.new(add.outputs[0],ins['Roughness'])
    bump=new('Bump','Pressed detail',-480,-1610)
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=relief
    if ins['Normal'].is_linked:feed(ins['Normal'],bump.inputs['Normal'])
    links.new(sep.outputs[2],bump.inputs['Height'])
    links.new(bump.outputs[0],ins['Normal'])
    return mat

def seat_rows(objects,key,image,project,predicate=lambda ob,i:i==0,**kw):
    uv='UV_'+key;copies={}
    touched=[]
    for ob in objects:
        attribute(ob,uv,project(ob))
        for i,mat in enumerate(ob.data.materials):
            if mat is None or not predicate(ob,i):continue
            if mat.name not in copies:
                copies[mat.name]=layer(mat,key,uv,image,**kw)
            ob.data.materials[i]=copies[mat.name]
        touched.append(ob.name)
    return dict(parts=touched,added=[m.name for m in copies.values()],uv=uv,
                image=image.name,digest=hashlib.sha256(image.packed_file.data).hexdigest())
