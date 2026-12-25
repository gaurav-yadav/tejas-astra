"""V74. Register the higher shoulder inscriptions to the existing deck UVs."""
import hashlib
import bpy
from coating import texture
from cutline import get


def apply():
    assert bpy.app.background and bpy.context.scene.frame_current==1
    body=get('Body')
    mat=body.material_slots[0].material
    assert mat.name=='M_TJ_V10Quarter_V6_Airframe' and mat.users==1
    # The top portion of this original chart is linear in plan view.
    # Check the actual face loops, including the adjacent shoulder facets.
    atlas=body.data.uv_layers['UV_Deck']
    used=0
    for p in body.data.polygons:
        if p.material_index:continue
        coord=[atlas.data[i].uv for i in p.loop_indices]
        xs=[11.5*u-6.35 for u,v in coord]
        ys=[4.3125*v-3.23325 for u,v in coord]
        if max(xs)<-2.38 or min(xs)>.12:continue
        if max(map(abs,ys))<.615 or min(ys)>.966 or max(ys)<-.966:continue
        for j,x,y in zip(p.vertices,xs,ys):
            q=body.data.vertices[j].co
            assert q.z>2. and abs(q.x-x)<.0001
            if abs(y)<.966:assert abs(q.y-y)<.03
        used+=1
    assert used>51
    image=texture('TJ • V74 • Inboard row','V74-register.png')
    image.alpha_mode='CHANNEL_PACKED'
    nt=mat.node_tree
    link=nt.links.new
    inputs=nt.nodes['Principled BSDF'].inputs
    base,rough,normal=[inputs[s].links[0].from_socket for s in ('Base Color','Roughness','Normal')]
    low=min(n.location.y for n in nt.nodes)-480
    def make(kind,key,i,j):
        n=nt.nodes.new('ShaderNode'+kind)
        n.name=n.label='V74 · '+key
        n.location=(-2200+233*i,low+310*j)
        n.width=188
        return n
    def calc(op,key,i,j,a,b):
        n=make('Math',key,i,j)
        n.operation=op
        for x,s in zip((a,b),n.inputs):
            if hasattr(x,'node'):link(x,s)
            else:s.default_value=x
        return n.outputs[0]
    uv=make('UVMap','Deck',0,0)
    uv.uv_map='UV_Deck'
    at=make('VectorMath','Shoulder crop',1,0)
    at.operation='MULTIPLY_ADD'
    link(uv.outputs[0],at.inputs[0])
    at.inputs[1].default_value=(11.5/3.072,4.3125/2.048,1.)
    at.inputs[2].default_value=((-6.35+2.70)/3.072,(-3.23325+1.024)/2.048,0.)
    sample=make('TexImage','Seam and inscriptions',2,0)
    sample.image=image
    sample.extension='EXTEND'
    link(at.outputs[0],sample.inputs[0])
    split=make('SeparateColor','Coat',3,-.43)
    link(sample.outputs[0],split.inputs[0])
    value,finish,height=split.outputs[:3]
    tone=make('MixRGB','Panel wipe',5,0)
    tone.blend_type='MULTIPLY'
    tone.inputs[0].default_value=.87
    link(base,tone.inputs[1])
    link(calc('MULTIPLY','Pigment',4,0,value,255./128.),tone.inputs[2])
    mark=make('MixRGB','Higher row',6,0)
    link(sample.outputs['Alpha'],mark.inputs[0])
    link(tone.outputs[0],mark.inputs[1])
    mark.inputs[2].default_value=(.006,.010,.014,1.)
    link(mark.outputs[0],inputs['Base Color'])
    offset=calc('SUBTRACT','Neutral finish',4,-.89,finish,128./255.)
    wear=calc('MULTIPLY','Sheen range',5,-.89,offset,.64)
    out=calc('ADD','Old coat with local wear',6,-.89,rough,wear)
    out.node.use_clamp=True
    link(out,inputs['Roughness'])
    bump=make('Bump','Short edge',6,-1.73)
    bump.inputs['Distance'].default_value=.0025
    bump.inputs['Strength'].default_value=.51
    link(height,bump.inputs['Height'])
    link(normal,bump.inputs['Normal'])
    link(bump.outputs[0],inputs['Normal'])
    return dict(image=image.name,material=mat.name,uv=atlas.name,region_faces=used,
                digest=hashlib.sha256(image.packed_file.data).hexdigest())
