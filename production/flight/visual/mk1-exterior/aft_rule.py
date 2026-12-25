"""Link the faint return to the outer wing surface. Keep all eight UV layers."""
from cutline import get
from coating import texture
from under_finish import UV


def apply():
    sheet=texture('TJ • V32 • Root boundary','V32-return.png')
    sheet.alpha_mode='CHANNEL_PACKED'
    checked={}
    for side in 'LR':
        ob=get('Wing_'+side)
        m=ob.data
        uv=m.uv_layers[UV]
        # Re-register only the lower corners moved in V30. The upper print
        # and the parked UVs on the rim are left as authored.
        revised=set()
        for i,loop in enumerate(m.loops):
            if loop.vertex_index not in (52,66,81,98):continue
            if not 0<=uv.uv[i].vector.y<.5:continue
            x,y,_=m.vertices[loop.vertex_index].co
            uv.uv[i].vector=((x+5.252)/8.46,abs(y)/8.46)
            revised.add(loop.vertex_index)
        m.update()
        assert len(revised)==4
        for i,loop in enumerate(m.loops):
            u,v=uv.uv[i].vector
            x,y,_=m.vertices[loop.vertex_index].co
            if 0<=v<.5:
                assert abs(8.46*u-5.252-x)<.00002 and abs(8.46*v-abs(y))<.00002
        checked[side]=sorted(revised)
    mat=ob.material_slots[0].material
    assert mat.name=='M_TJ_V1_SkinWingPrint' and mat.users==2
    g=mat.node_tree
    ns=g.nodes
    link=g.links.new
    source=next(n for n in ns if n.label=='V7 · Unstretched ink')
    assert source.uv_map==UV
    def node(kind,label,x,y):
        n=ns.new('ShaderNode'+kind)
        n.name=n.label='V32 · '+label
        base=ns['V17 · Lower details']
        n.location=(base.location.x+231*x,base.location.y+288*y)
        n.width=193
        return n
    scale=node('VectorMath','Root registration',-1,-2)
    scale.operation='MULTIPLY_ADD'
    scale.inputs[1].default_value=(8.46/2.56,-8.46/.64,0.)
    scale.inputs[2].default_value=((5.86-5.252)/2.56,1.+.54/.64,0.)
    link(source.outputs[0],scale.inputs[0])
    art=node('TexImage','Trim at rear',0,-2)
    art.image=sheet
    art.extension='EXTEND'
    link(scale.outputs[0],art.inputs[0])
    cut=node('Math','Stop the red line',1,-1.7)
    cut.operation='SUBTRACT'
    cut.inputs[0].default_value=1.
    link(art.outputs['Alpha'],cut.inputs[1])
    red=ns['V17 · Root line'].inputs[0]
    ink=node('Math','Remain ahead of the seam',2,-1.7)
    ink.operation='MULTIPLY'
    link(red.links[0].from_socket,ink.inputs[0])
    link(cut.outputs[0],ink.inputs[1])
    link(ink.outputs[0],red)
    mix=node('MixRGB','Wing boundary',1,-2.6)
    fields=ns['V17 · Lower details channels'].inputs[0]
    assert fields.links[0].from_node==ns['V17 · Lower details']
    link(art.outputs['Alpha'],mix.inputs[0])
    link(fields.links[0].from_socket,mix.inputs[1])
    link(art.outputs[0],mix.inputs[2])
    link(mix.outputs[0],fields)
    return dict(material=mat.name,image=sheet.name,corners=checked)
