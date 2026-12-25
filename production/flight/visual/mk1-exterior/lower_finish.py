"""Route the new lower strip through the existing V22 finish.
The two painted extents are disjoint. Both sheets are neutral at their
outer edges and have the same channel conventions and units.
"""
import bpy
from coating import texture
from cutline import get


def apply():
    body=get('Body')
    m=body.data
    mat=m.materials[0]
    assert mat.users==1 and mat.name=='M_TJ_V10Quarter_V6_Airframe'
    uv=m.uv_layers['UV_V22_Keel']
    checked=0
    for face in m.polygons:
        if face.center.x>-2.4 or face.center.z>1.749 or face.material_index:continue
        for i in face.loop_indices:
            a,b=uv.data[i].uv
            x,y,_=m.vertices[m.loops[i].vertex_index].co
            assert max(abs(2.56*a-.5-x),abs(.96-1.92*b-y))<.000002
            checked+=1
    assert checked>200
    sheet=texture('TJ • V27 • Ventral strip','V27-lower.png')
    sheet.alpha_mode='CHANNEL_PACKED'
    tree=mat.node_tree
    nodes=tree.nodes
    link=tree.links.new
    old=nodes['V22 · Skin, sheen, relief and footprint']
    press=nodes['V22 · Pressings'].inputs[0]
    assert press.links[0].from_node==old
    mask=[x.to_socket for x in old.outputs['Alpha'].links]
    assert {x.node.name for x in mask}=={'V22 · Clear large repeat','V22 · Fill older incisions'}
    def new(kind,name,x,y):
        q=nodes.new('ShaderNode'+kind)
        q.name=q.label='V27 · '+name
        q.location=(old.location.x+246*x,old.location.y+268*y)
        q.width=192
        return q
    # Transform the existing XY projection. No extra UV slot on the body.
    scale=new('VectorMath','Aft of the slot row',-1,-2)
    scale.operation='MULTIPLY_ADD'
    link(old.inputs[0].links[0].from_socket,scale.inputs[0])
    scale.inputs[1].default_value=(2.56/3.48,1.92/1.68,0.)
    scale.inputs[2].default_value=(5.26/3.48,-.12/1.68,0.)
    read=new('TexImage','Aft underside',0,-2)
    read.image=sheet
    read.extension='EXTEND'
    read.interpolation='Linear'
    link(scale.outputs[0],read.inputs[0])
    cover=new('Math','Ventral coverage',1,-2)
    cover.operation='MAXIMUM'
    link(old.outputs['Alpha'],cover.inputs[0])
    link(read.outputs['Alpha'],cover.inputs[1])
    for dst in mask:link(cover.outputs[0],dst)
    # Colour is already feathered into the neutral level offline. Switch
    # to the new layer within its footprint to preserve that single falloff.
    use=new('Math','Aft paint only',1,-1)
    use.operation='GREATER_THAN'
    link(read.outputs['Alpha'],use.inputs[0])
    use.inputs[1].default_value=0.
    blended=new('MixRGB','Two underside sheets',2,-1)
    link(use.outputs[0],blended.inputs[0])
    link(old.outputs['Color'],blended.inputs[1])
    link(read.outputs['Color'],blended.inputs[2])
    link(blended.outputs[0],press)
    return dict(material=mat.name,part=body.name,channel=uv.name,finish=sheet.name,
                verified_corners=checked,source=['f20532','f20533','f17478'])
