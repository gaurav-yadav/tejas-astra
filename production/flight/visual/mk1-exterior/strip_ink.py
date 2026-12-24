"""V16 • painted rub band, pressed accents and lower returns.

The new sculpted front replaces the relief used for the early flat
facsimile. Retain the crown, rear wing and existing lettering maps.
"""
import bpy
from cutline import get
from coating import texture
from strip_paint import FILE
from swept import ID

def apply():
    wing=[get('Wing_'+side) for side in 'LR']
    mat=wing[0].material_slots[0].material
    assert mat.name=='M_TJ_V1_SkinWingPrint' and mat.users==2
    assert all(w.material_slots[0].material==mat and w.data.uv_layers.get(ID) for w in wing)
    image=texture('TJ • V16 • Swept edge',FILE)
    graph=mat.node_tree
    bs=graph.nodes['Principled BSDF']
    link=graph.links.new
    base=min(u.location.y for u in graph.nodes)-310
    def make(kind,label,x,y,mode=None):
        n=graph.nodes.new('ShaderNode'+kind)
        n.name=n.label='V16 · '+label
        n.location=(bs.location.x+226*x,base+250*y)
        n.width=186
        if mode:n.operation=mode
        return n
    def arg(v,to):
        if hasattr(v,'node'):link(v,to)
        else:to.default_value=v
    def op(kind,label,x,y,a,b=None):
        n=make('Math',label,x,y,kind)
        arg(a,n.inputs[0])
        if b is not None:arg(b,n.inputs[1])
        return n.outputs[0]
    def blend(sock,label,x,y,mode,amount,value):
        n=make('MixRGB',label,x,y)
        n.blend_type=mode
        arg(amount,n.inputs[0])
        link(sock.links[0].from_socket,n.inputs[1])
        arg(value,n.inputs[2])
        link(n.outputs[0],sock)
    uv=make('UVMap',ID,-10,0);uv.uv_map=ID
    axis=make('SeparateXYZ','Strip space',-9,0)
    link(uv.outputs['UV'],axis.inputs[0])
    u,v=axis.outputs[:2]
    attached=op('GREATER_THAN','Inside band',-8,0,u,.031)
    sense=op('SUBTRACT','Across the roll',-8,-1,v,.5)
    d=op('ABSOLUTE','Face and return',-7,-1,sense)
    taper=op('SUBTRACT','Falloff',-6,-1,.437,d)
    fade=op('MULTIPLY','Feather',-5,-1,taper,12.5)
    fade.node.use_clamp=True
    clear=op('MULTIPLY','Replace early strip',-4,0,attached,fade)
    keep=op('SUBTRACT','Keep outside panels',-3,0,1.,clear)
    old=next(n for n in graph.nodes if n.label=='Surface joins over existing grain')
    assert old.inputs['Height'].links[0].from_node.label=='V15 · Cover seats'
    within=op('GREATER_THAN','Root return',-8,-4,u,.0493)
    edge=op('LESS_THAN','Tip return',-7,-4,u,.9507)
    inner=op('MULTIPLY','Seat',-6,-4,within,edge)
    closing=op('SUBTRACT','Relief border',-5,-4,.852,
               op('ADD','Local depth',-6,-5,d,.5))
    closing=op('MULTIPLY','Fillet',-5,-5,closing,56.)
    closing.node.use_clamp=True
    band=op('MULTIPLY','Inside new perimeter',-4,-5,inner,closing)
    blend(old.inputs['Height'],'Original relief',-2,-1,'MIX',band,(128./255.,)*3+(1.,))
    paint=next(n for n in graph.nodes if n.label=='Paint • Wings')
    coverage=paint.inputs[0].links[0].from_socket
    link(op('MULTIPLY','Old perimeter',-2,0,keep,coverage),paint.inputs[0])
    spots=next(n for n in graph.nodes if n.label=='V15 · Small amber')
    amount=spots.inputs[0].links[0].from_socket
    link(op('MULTIPLY','Keep amber on main wing',-1,-1,keep,amount),spots.inputs[0])
    shine=next(n for n in graph.nodes if n.label=='Satin + panels')
    scale=shine.inputs[1].links[0].from_socket
    link(op('MULTIPLY','Broad panels',-1,0,keep,scale),shine.inputs[1])
    tex=make('TexImage','Worn edges',-9,-2)
    tex.image=image;tex.extension='EXTEND';tex.interpolation='Linear'
    link(uv.outputs['UV'],tex.inputs[0])
    rgb=make('SeparateColor','Rub, sheen and relief',-8,-2)
    link(tex.outputs[0],rgb.inputs[0])
    red,green,blue=rgb.outputs[:3]
    tone=op('MULTIPLY','Streaks',-6,-2,red,255./168.)
    blend(bs.inputs['Base Color'],'Colour of the lip',-3,-2,'MULTIPLY',.91,tone)
    delta=op('SUBTRACT','Satin base',-6,-3,green,128./255.)
    rough=op('MULTIPLY','Rub streaks',-5,-3,delta,.51)
    finish=bs.inputs['Roughness']
    off=op('ADD','Streaked sheen',-3,-3,rough,finish.links[0].from_socket)
    off.node.use_clamp=True
    link(off,finish)
    emboss=make('Bump','Surface marks',-3,-4)
    emboss.inputs['Strength'].default_value=.47
    emboss.inputs['Distance'].default_value=.0026
    link(blue,emboss.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,emboss.inputs['Normal'])
    link(emboss.outputs[0],bs.inputs['Normal'])
    return dict(image=image.name,uv=ID,material=mat.name)
