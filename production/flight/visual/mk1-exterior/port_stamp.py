"""V42 · limited paint on the left shoulder around the applied circle."""
import bpy
from cutline import get
from coating import texture
from hood_marks import X0,Z0,DX,DZ


def apply():
    assert bpy.app.background
    ob=get('Body')
    host=ob.data
    mat=host.materials[0]
    assert mat.users==1 and mat.name=='M_TJ_V10Quarter_V6_Airframe'
    chart='UV_V6_Shoulder'
    uv=host.uv_layers[chart]
    assert Z0==2.18 and DZ==.512
    count=0
    for f in host.polygons:
        if f.material_index:continue
        coords=[uv.uv[j].vector[:]for j in f.loop_indices]
        x=[X0+u*DX for u,v in coords]
        z=[Z0+(v-.5)*2*DZ for u,v in coords]
        if min(x)>1.936 or max(x)<1.455 or min(z)>2.439 or max(z)<2.24:continue
        assert f.center.y>0
        for u,v,i in zip(x,z,f.vertices):
            p=host.vertices[i].co
            assert abs(p.x-u)<.00001 and abs(p.z-v)<.00003,(i,u-p.x,v-p.z)
        count+=1
    assert count
    art=texture('TJ • V42 • Port marks','V42-stamp.png')
    nt=mat.node_tree
    link=nt.links.new
    low=min(n.location.y for n in nt.nodes)
    bs=nt.nodes['Principled BSDF']
    def source(k):return bs.inputs[k].links[0].from_socket
    def node(kind,id,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(-2175+239*x,low-716+248*y)
        n.label=n.name='V42 · '+id
        n.width=182
        return n
    def math(kind,id,x,y,*values):
        n=node('Math',id,x,y)
        n.operation=kind
        for i,v in enumerate(values):
            if hasattr(v,'node'):link(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    chart_node=node('UVMap','Port shoulder',0,0)
    chart_node.uv_map=chart
    align=node('VectorMath','Small panel',1,0)
    align.operation='MULTIPLY_ADD'
    link(chart_node.outputs[0],align.inputs[0])
    align.inputs[1].default_value=(DX/1.024,2.,1.)
    align.inputs[2].default_value=((X0-1.391)/1.024,-1.,0.)
    im=node('TexImage','Local stencil and wear',2,0)
    im.image=art
    im.extension='EXTEND'
    link(align.outputs[0],im.inputs[0])
    sep=node('SeparateColor','Finish data',3,0)
    link(im.outputs[0],sep.inputs[0])
    r,g,b=sep.outputs[:3]
    ink=node('MixRGB','Paint changes',5,1.)
    ink.blend_type='MULTIPLY'
    ink.inputs[0].default_value=1.
    link(source('Base Color'),ink.inputs[1])
    link(math('MULTIPLY','Tone',4,1.,r,255./168.),ink.inputs[2])
    link(ink.outputs[0],bs.inputs['Base Color'])
    gloss=math('SUBTRACT','Rubbed finish',4,0.,g,128./255.)
    link(math('MULTIPLY_ADD','New sheen',5,0.,gloss,.722,source('Roughness')),
         bs.inputs['Roughness'])
    surf=node('Bump','Access outline',5,-1.25)
    surf.inputs['Strength'].default_value=.378
    surf.inputs['Distance'].default_value=.0026
    link(source('Normal'),surf.inputs['Normal'])
    link(b,surf.inputs['Height'])
    link(surf.outputs[0],bs.inputs['Normal'])
    return dict(host=mat.name,faces=count,layer=chart,art=art.name)
