"""V38 · layer a signed finish difference into the V12 web response.

Reuse the packed image and the authored UV set on all three users. The
new map is 128 outside the painted window, including both moving tips.
"""
import bpy
from cutline import get
from coating import texture


def apply():
    assert bpy.app.background
    web=get('V1_CentreSkin')
    mat=web.data.materials[0]
    assert mat.name=='M_TJ_V12Web_DoorPaint'
    parts=[web,get('V05_DoorFairing_L'),get('V05_DoorFairing_R')]
    assert set(o for o in bpy.data.objects if o.type=='MESH' and mat.name in o.data.materials)==set(parts)
    nt=mat.node_tree
    source=nt.nodes['V12Web · Finish · colour, roughness, relief']
    assert source.image.name=='TJ • V12 • Closed belly'
    coord=source.inputs['Vector'].links[0].from_socket
    assert coord.node.uv_map=='UV_V12Web'
    target,=source.outputs[0].links
    recipient=target.to_socket
    assert recipient.node.name=='V12Web · Response'
    image=texture('TJ • V38 • Satin','V38-satin.png')
    assert image.size[:]==source.image.size[:]==(2640,1128)
    def new(kind,tag,x,y):
        node=nt.nodes.new('ShaderNode'+kind)
        node.name=node.label='V38 · '+tag
        node.location=source.location.x+x,source.location.y+y
        node.width=215
        return node
    tile=new('TexImage','Web wear',-271,-425)
    tile.image=image
    tile.interpolation=source.interpolation
    tile.extension=source.extension
    nt.links.new(coord,tile.inputs['Vector'])
    delta=new('VectorMath','Signed offset',-17,-432)
    delta.operation='SUBTRACT'
    delta.inputs[1].default_value=(128./255.,)*3
    nt.links.new(tile.outputs[0],delta.inputs[0])
    result=new('VectorMath','Centre finish',237,-487)
    result.operation='ADD'
    nt.links.new(source.outputs[0],result.inputs[0])
    nt.links.new(delta.outputs[0],result.inputs[1])
    nt.links.new(result.outputs[0],recipient)
    return dict(mat=mat.name,parts=[o.name for o in parts],tile=image.name,uv=coord.node.uv_map)
