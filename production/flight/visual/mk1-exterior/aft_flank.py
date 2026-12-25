"""Register left and right lower-quarter artwork across the sloping body skin."""
import bpy
from math import atan2
from cutline import get
from coating import attribute,texture


def apply():
    body=get('Body')
    mat=body.data.materials[0]
    channel='UV_V32_Flanks'
    assert mat.name=='M_TJ_V10Quarter_V6_Airframe' and mat.users==1
    assert len(body.data.uv_layers)==6
    def project(f,points):
        if f.material_index or f.center.x>-2.36 or abs(f.center.y)<.08 or f.center.z>2.24:
            return [(.002,.998)]*len(points)
        offset=0. if f.center.y>0 else .96
        # Keep the crown and belly in the neutral gutters at opposite
        # ends of their own side. Do not sample the opposite island.
        return [((x+5.84)/3.072,1.-(offset+min(.954,max(.006,
                 .65*atan2(abs(y),2.02-z)-.24)))/1.92) for x,y,z in points]
    attribute(body,channel,project)
    sheet=texture('TJ • V32 • Lower flanks','V32-flank.png')
    sheet.alpha_mode='CHANNEL_PACKED'
    g=mat.node_tree
    ns=g.nodes
    link=g.links.new
    previous=ns['V27 · Ventral coverage']
    clear=[l.to_socket for l in previous.outputs[0].links]
    assert {s.node.name for s in clear}=={'V22 · Clear large repeat','V22 · Fill older incisions'}
    output=ns['V22 · Pressings'].inputs[0]
    lower=ns['V27 · Two underside sheets']
    assert output.links[0].from_node==lower
    def node(kind,name,x,y):
        n=ns.new('ShaderNode'+kind)
        n.name=n.label='V32 · '+name
        n.location=(lower.location.x+226*x,lower.location.y+273*y)
        n.width=185
        return n
    uv=node('UVMap','Lower quarter chart',-4,-3.)
    uv.uv_map=channel
    art=node('TexImage','Aft paint',-3,-3.)
    art.image=sheet
    art.extension='EXTEND'
    link(uv.outputs[0],art.inputs[0])
    factor=art.outputs['Alpha']
    # A smooth union retains earlier painted coverage in the overlap.
    # The max of two feathered edges had left a short ridge in grazing light.
    complement=node('Math','Unaffected quarter',-2,-2.1)
    complement.operation='SUBTRACT'
    complement.inputs[0].default_value=1.
    link(factor,complement.inputs[1])
    mask=node('Math','Outer panel footprint',-1,-2.2)
    mask.operation='MULTIPLY_ADD'
    link(previous.outputs[0],mask.inputs[0])
    link(complement.outputs[0],mask.inputs[1])
    link(factor,mask.inputs[2])
    for socket in clear:link(mask.outputs[0],socket)
    # The original map is premixed to the same neutral colour as V27.
    # Blend out the old signal then add only the deviation from neutral.
    blank=(168/255.,128/255.,128/255.)
    mix=node('MixRGB','Feather the lower strip',0,-2.1)
    link(factor,mix.inputs[0])
    link(lower.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=(*blank,1.)
    signal=node('VectorMath','Flank colour, finish and relief',-1,-3.4)
    signal.operation='SUBTRACT'
    link(art.outputs['Color'],signal.inputs[0])
    signal.inputs[1].default_value=blank
    add=node('VectorMath','Return to lower surface',1,-2.7)
    add.operation='ADD'
    link(mix.outputs[0],add.inputs[0])
    link(signal.outputs[0],add.inputs[1])
    link(add.outputs[0],output)
    return dict(channel=channel,part=body.name,image=sheet.name,material=mat.name)
