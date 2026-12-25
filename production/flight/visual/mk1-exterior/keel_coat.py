"""V22 • Local replacement for the repeated hatch graphics below the cockpit.

Map from the underside into the same two-coordinate field for either
aircraft side. The mask clears both inherited pattern and shallow relief.
It is strictly local to the central ventral skin of the body object.
"""
import bpy
from cutline import get
from coating import texture,attribute

BOUNDS=(-.50,-.96,2.56,1.92)
UV='UV_V22_Keel'


def coat(material,image):
    g=material.node_tree
    nodes=g.nodes
    link=g.links.new
    base=nodes['Principled BSDF']
    origin=min(n.location.y for n in nodes)-560
    def new(kind,tag,x,y):
        n=nodes.new('ShaderNode'+kind)
        n.name=n.label='V22 · '+tag
        n.location=(base.location.x+x*234,origin+y*270)
        n.width=184
        return n
    def wire(val,to):
        if hasattr(val,'node'):link(val,to)
        else:to.default_value=val
    def math(op,tag,x,y,a,b):
        n=new('Math',tag,x,y);n.operation=op
        wire(a,n.inputs[0])
        wire(b,n.inputs[1])
        return n.outputs[0]
    def mix(dst,mode,tag,x,y,fac,layer):
        assert dst.is_linked
        n=new('MixRGB',tag,x,y)
        n.blend_type=mode
        wire(fac,n.inputs[0])
        link(dst.links[0].from_socket,n.inputs[1])
        wire(layer,n.inputs[2])
        link(n.outputs[0],dst)
    uv=new('UVMap','Lower body',-9,0);uv.uv_map=UV
    read=new('TexImage','Skin, sheen, relief and footprint',-8,0)
    read.image=image;read.extension='EXTEND'
    read.interpolation='Linear';read.width=215
    link(uv.outputs[0],read.inputs[0])
    components=new('SeparateColor','Pressings',-7,0)
    link(read.outputs['Color'],components.inputs[0])
    colour,finish,depth=components.outputs[:3]
    # Replace only the generic panel, outline and old text inside the
    # masked field. Keep grain and subsequent finish layers in place.
    strength=read.outputs['Alpha']
    old=nodes['V06 · Aft streaks'].inputs[1]
    assert old.links[0].from_node==nodes['Mix (Legacy).002']
    mix(old,'MIX','Clear large repeat',-5,1.24,strength,nodes['Mix (Legacy)'].outputs[0])
    mix(nodes['Bump.001'].inputs['Height'],'MIX','Fill older incisions',-3,1.25,
        strength,(.502,.502,.502,1.))
    ratio=math('MULTIPLY','Local tint',-5,.18,colour,255./168.)
    mix(base.inputs['Base Color'],'MULTIPLY','Interrupted rows',-3,.04,.95,ratio)
    bright=math('SUBTRACT','Bare edge',-5,-1.,colour,.802)
    keep=math('MULTIPLY','Small glints',-4,-1.,bright,4.46)
    keep.node.use_clamp=True
    mix(base.inputs['Base Color'],'MIX','Rubbed edges',-1,.13,keep,(.702,.736,.704,1))
    metal=base.inputs['Metallic']
    hi=math('MULTIPLY','Edge reflectance',-3,-1.,keep,.47)
    combined=math('ADD','Metal under paint',-1,-1.,metal.links[0].from_socket,hi)
    combined.node.use_clamp=True
    link(combined,metal)
    zero=math('SUBTRACT','Local shine',-5,-2.05,finish,128./255.)
    shift=math('MULTIPLY','Paint variation',-4,-2.05,zero,.623)
    rough=base.inputs['Roughness']
    total=math('ADD','Satin',-1,-2.05,rough.links[0].from_socket,shift)
    total.node.use_clamp=True
    link(total,rough)
    normal=base.inputs['Normal']
    n=new('Bump','Dished details',-1,-3.14)
    n.inputs['Strength'].default_value=.487
    n.inputs['Distance'].default_value=.0062
    link(normal.links[0].from_socket,n.inputs['Normal'])
    link(depth,n.inputs['Height'])
    link(n.outputs[0],normal)


def apply():
    ob=get('Body')
    mat=ob.data.materials[0]
    assert mat.users==1 and mat.name=='M_TJ_V10Quarter_V6_Airframe'
    assert ob.parent.name=='TJ • Root' and ob.matrix_local.is_identity
    def project(face,vertices):
        if face.material_index or face.center.z>1.804:
            return [(0.,0.) for p in vertices]
        return [((x-BOUNDS[0])/BOUNDS[2],1.-(y-BOUNDS[1])/BOUNDS[3]) for x,y,z in vertices]
    attribute(ob,UV,project)
    image=texture('TJ • V22 • Keel finish','V22-keel.png')
    image.alpha_mode='CHANNEL_PACKED'
    coat(mat,image)
    return dict(material=mat.name,part=ob.name,channel=UV,finish=image.name,
                source=['f20533','f20532','f17478'])
