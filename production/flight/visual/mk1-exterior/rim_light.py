"""V39 · reflect light on the upper lip without changing wing poses or shapes."""
import bpy
from cutline import get
from coating import texture


def apply():
    assert bpy.app.background
    wings=[get('Wing_'+side)for side in 'LR']
    mat=bpy.data.materials['M_TJ_V8_PaintedReturn']
    assert set(o for o in bpy.data.objects if o.type=='MESH' and mat.name in o.data.materials)==set(wings)
    # The lower faces sample the neutral texels at the bottom edge.
    counts=[]
    for ob in wings:
        m=ob.data
        assert m.materials[3]==mat
        uv=m.uv_layers['UV_V7_Registration']
        total=[0,0]
        for p in m.polygons:
            if p.material_index!=3:continue
            top=p.normal.z>0
            total[int(top)]+=1
            for i in p.loop_indices:
                u,v=uv.uv[i].vector
                coord=m.vertices[m.loops[i].vertex_index].co
                assert abs((u*8.46-5.252)-coord.x)<.000012
                assert abs((v-.5*top)*8.46-abs(coord.y))<.000012
        assert total==[22,22]
        counts.append(total)
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    assert not any(bs.inputs[k].is_linked for k in ('Base Color','Roughness','Metallic','Normal'))
    def new(kind,tag,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.name=n.label='V39 · '+tag
        n.location=bs.location.x+x,bs.location.y+y
        n.width=181
        return n
    def connect(x,n,i):
        if hasattr(x,'node'):nt.links.new(x,n.inputs[i])
        else:n.inputs[i].default_value=x
    def math(code,tag,x,y,*inputs):
        n=new('Math',tag,x,y)
        n.operation=code
        for j,v in enumerate(inputs):connect(v,n,j)
        return n.outputs[0]

    coords=new('UVMap','Registered wing',-1840,0)
    coords.uv_map=uv.name
    local=new('VectorMath','Fixed return',-1620,0)
    local.operation='MULTIPLY_ADD'
    connect(coords.outputs[0],local,0)
    local.inputs[1].default_value=(8.46/.125,8.46/3.20,1.)
    local.inputs[2].default_value=((4.064-5.252)/.125,(-4.23-.900)/3.20,0.)
    tex=new('TexImage','Lip response',-1390,0)
    tex.image=texture('TJ • V39 • Wing lip','V39-lip.png')
    tex.extension='EXTEND'
    tex.interpolation='Linear'
    connect(local.outputs[0],tex,0)
    channels=new('SeparateColor','Tone, polish and tilt',-1137,-19)
    connect(tex.outputs[0],channels,0)
    red,green,blue=channels.outputs[:3]
    scale=math('MULTIPLY','Return paint',-878,88,red,255./128.)
    color=new('MixRGB','Lip variations',-637,112)
    color.blend_type='MULTIPLY'
    color.inputs[0].default_value=1.
    color.inputs[1].default_value=bs.inputs['Base Color'].default_value
    connect(scale,color,2)
    spots=new('MapRange','Bright points',-622,432)
    spots.clamp=True
    spots.inputs[1].default_value=.68
    spots.inputs[2].default_value=.96
    spots.inputs[4].default_value=.80
    connect(red,spots,0)
    shine=new('MixRGB','Small pale marks',-300,236)
    connect(spots.outputs[0],shine,0)
    connect(color.outputs[0],shine,1)
    shine.inputs[2].default_value=(.719,.768,.736,1.)
    connect(shine.outputs[0],bs,'Base Color')
    gloss=math('SUBTRACT','Polish',-874,-145,128./255.,green)
    connect(math('MULTIPLY_ADD','Surface finish',-605,-209,gloss,-.553,
                 bs.inputs['Roughness'].default_value),bs,'Roughness')
    connect(math('MULTIPLY_ADD','Reflectance',-360,-298,gloss,.186,
                 bs.inputs['Metallic'].default_value),bs,'Metallic')
    # Only the narrow polished top patch gets a separate object-space
    # normal. The broad face and both underside returns keep the mesh normal.
    polished=new('MapRange','Face of the lip',-850,-537)
    polished.clamp=True
    polished.inputs[1].default_value=.139
    polished.inputs[2].default_value=.243
    polished.inputs[4].default_value=.913
    connect(gloss,polished,0)
    normal=new('NormalMap','Return bevel',-619,-607)
    normal.space='OBJECT'
    normal.inputs['Color'].default_value=(.585,.504,.992,1.)
    connect(polished.outputs[0],normal,'Strength')
    bump=new('Bump','Shallow fold',-328,-653)
    bump.inputs['Distance'].default_value=.00278
    bump.inputs['Strength'].default_value=.94
    connect(normal.outputs[0],bump,'Normal')
    connect(blue,bump,'Height')
    connect(bump.outputs[0],bs,'Normal')
    return dict(material=mat.name,parts=[o.name for o in wings],faces=counts,
                image=tex.image.name,uv=uv.name)
