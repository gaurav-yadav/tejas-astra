"""V18 • Local reflections on the fixed and moving cover skins.

Positions guided by the oblique Prokerala view, AP and the roll where
bright patches appear at two different distances ahead of the rear join.
The rubbed slot and end treatment are illustrative. No light is emitted.
"""
import bpy
from coating import texture
from cover_marks import FILE,RECT
from cutline import get

MAP='UV_V8_WingSkin'


def locate(obj,root,inner):
    m=obj.data
    xf=root.matrix_world.inverted()@obj.matrix_world
    uv=m.uv_layers[MAP].uv
    # Put each printed panel back in its own lane of the V8 artwork.
    # These correspond to the two different centres in the finish field.
    centre,x=(1.44,-3.27) if inner else (1.388,-3.656)
    for i,lp in enumerate(m.loops):
        p=xf@m.vertices[lp.vertex_index].co
        u=(centre+.91*(x-p.x))/2.16
        v=uv[i].vector.y
        assert .02<u<.99 and .81<v<.99
        uv[i].vector=(u,v)
    m.update()


def surface(mat,satin):
    g=mat.node_tree
    link=g.links.new
    uv=g.nodes['V8_WingSkin · Coordinates']
    assert uv.uv_map==MAP
    bs=g.nodes['Principled BSDF']
    y0=min(n.location.y for n in g.nodes)-475
    def new(kind,name,x,y,op=None):
        node=g.nodes.new('ShaderNode'+kind)
        node.name=node.label='V18 · '+name
        node.location=(bs.location.x+219*x,y0+261*y)
        node.width=179
        if op:node.operation=op
        return node
    def math(op,name,x,y,a,b):
        n=new('Math',name,x,y,op)
        for i,val in enumerate((a,b)):
            if hasattr(val,'node'):link(val,n.inputs[i])
            else:n.inputs[i].default_value=val
        return n.outputs[0]
    def grade(sock,mode,name,x,y,weight,value):
        n=new('MixRGB',name,x,y)
        n.blend_type=mode
        link(sock.links[0].from_socket,n.inputs[1])
        for i,val in ((0,weight),(2,value)):
            if hasattr(val,'node'):link(val,n.inputs[i])
            else:n.inputs[i].default_value=val
        link(n.outputs[0],sock)
    coords=new('VectorMath','Two rows',-8,-.6,'MULTIPLY_ADD')
    f=4.32/RECT[3]
    link(uv.outputs[0],coords.inputs[0])
    coords.inputs[1].default_value=(1.,f,1.)
    coords.inputs[2].default_value=(0.,1.+RECT[1]/RECT[3]-f,0.)
    plate=new('TexImage','Local treatment',-7,-.6)
    plate.image=satin
    plate.extension='EXTEND'
    plate.interpolation='Linear'
    link(coords.outputs[0],plate.inputs[0])
    early=g.nodes['V8_WingSkin · Response'].inputs[0]
    grade(early,'MIX','Replace earlier mark',-5,1.8,plate.outputs['Alpha'],
          (168./255.,128./255.,128./255.,1.))
    sep=new('SeparateColor','Surface components',-6,-.6)
    link(plate.outputs[0],sep.inputs[0])
    pigment,gloss,lip=sep.outputs[:3]
    patch=math('MULTIPLY','Soft variation',-5,.22,pigment,255./168.)
    grade(bs.inputs['Base Color'],'MULTIPLY','Pressed margin',-3,.27,.731,patch)
    cut=math('SUBTRACT','Bright paint',-5,-1.,pigment,.751)
    amount=math('MULTIPLY','Catch',-4,-1.,cut,3.84)
    amount.node.use_clamp=True
    grade(bs.inputs['Base Color'],'MIX','Rubbed metal',-1,.27,amount,(.674,.668,.573,1.))
    metal=bs.inputs['Metallic']
    assert not metal.is_linked
    weight=math('MULTIPLY','Local reflectance',-3,-1.,amount,.51)
    link(math('ADD','Paint and metal',-2,-1.,weight,metal.default_value),metal)
    rough=bs.inputs['Roughness']
    zero=math('SUBTRACT','Polish',-5,-2.1,gloss,128./255.)
    delta=math('MULTIPLY','Sheen difference',-4,-2.1,zero,.704)
    result=math('ADD','Scattered reflection',-3,-2.1,delta,rough.links[0].from_socket)
    result.node.use_clamp=True
    link(result,rough)
    bump=new('Bump','Crescent',-1,-3)
    bump.inputs['Strength'].default_value=.36
    bump.inputs['Distance'].default_value=.0036
    normal=bs.inputs['Normal']
    link(normal.links[0].from_socket,bump.inputs['Normal'])
    link(lip,bump.inputs['Height'])
    link(bump.outputs[0],normal)


def darken(mat,key,scale):
    # Adjust the existing noise ramp instead of replacing the old grain.
    points=mat.node_tree.nodes['Principled BSDF'].inputs[key].links[0].from_node
    assert points.type=='VALTORGB'
    for e in points.color_ramp.elements:
        e.color=tuple(min(.9,x*scale) for x in e.color[:3])+(1.,)


def apply():
    root=bpy.context.scene.objects['TJ • Root']
    satin=texture('TJ • V18 • Fairing finish',FILE)
    satin.alpha_mode='CHANNEL_PACKED'
    front=get('V8_CoverInner_L').data.materials[0]
    back=get('V8_EndInner_L').data.materials[0]
    band=get('V8_EndInner_L').data.materials[4]
    for side in 'LR':
        for zone in ('Inner','Outer'):
            obj=get('V8_Cover'+zone+'_'+side)
            end=get('V8_End'+zone+'_'+side)
            assert obj.data.materials[0]==front and end.data.materials[0]==back
            assert end.data.materials[4]==band
            locate(obj,root,zone=='Inner')
    surface(front,satin)
    darken(back,'Roughness',1.166)
    darken(back,'Base Color',.971)
    darken(band,'Base Color',.863)
    return dict(image=satin.name,materials=[m.name for m in (front,back,band)],uv=MAP)
