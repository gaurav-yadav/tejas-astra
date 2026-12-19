"""Three coupled finish choices around the forward eye. Original six corners,
one sheet, real view angle, no overlay graphics or camera-specific switches.
The dark insert response and trace weight address two 18 review findings.
"""
from pathlib import Path
import hashlib,importlib.util
import bpy
import numpy as np

PARENT='2f8c35587680fbd418aa257ef94457b6873901bf74dcc3d1397590414060de40'
SCOPE=('Make the existing combiner pane legible by transmission, reflection and a fine edge. '
       'Reduce glare on the three inner arch inserts and lighten the weight of the paired trace.')
s=bpy.context.scene
root=s.objects['TJ • Root']
obj=lambda k:s.objects['SM_TJ_'+k]
SURFACE='SM_TJ_CabinGlassEdge'
IMAGE='TJ_V19_Crown_RG'
OUTLINE='TJ_V19_OpticEdge'
UV='UV_V19_Pane'
stroke=dict(outer=.0076,core=.0017)
VISOR=(.131,.162,.171,1)
TRANSMIT=[(.80,.947,.907,1),(.939,.778,.903,1)]
SHAPE=.00155
def update_crown():
    path=Path(__file__).resolve().parent.parent/'r18/pass_art.py'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest=='6431834a1efb8b7e42aae51b90f7c737420ab6025536741c6b5ab4c565d710e1'
    spec=importlib.util.spec_from_file_location('crown18',path)
    base=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    assert base.pane==obj('Canopy')
    # Reuse the drawing function only. Keep the selected location and rounded turn.
    base.ART.update(stroke)
    base.MASK=IMAGE
    old=bpy.data.images['TJ_V18_Crown_RG']
    assert old.users==1
    img=base.crown()
    mat=base.pane.material_slots[0].material
    assert mat.users==1 and mat.name=='M_TJ_V18_MovingGlass'
    mat.name='M_TJ_V19_MovingGlass'
    tree=mat.node_tree
    img_node=next(n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image==old)
    img_node.image=img
    assert old.users==0
    bpy.data.images.remove(old)
    next(n for n in tree.nodes if n.label=='Retain some glazing').inputs[1].default_value=.87
    silver=bpy.data.materials['M_TJ_V18_BowSilver']
    assert silver.users==3
    silver.name='M_TJ_V19_BowSilver'
    bs=silver.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=VISOR
    bs.inputs['Metallic'].default_value=.95
    bs.inputs['Roughness'].default_value=.103
    return dict(uv=base.UV,uv_range=base.MAP,trace=base.ART,pack=IMAGE,
        moving_glass=mat.name,insert=silver.name,insert_colour=VISOR,mask_source=digest)
def rim(o):
    # Signed image distance to all six edges of the existing planar polygon.
    # UVs use the local right/up spans, including the real clipped corners.
    me=o.data
    assert len(me.vertices)==6 and len(me.polygons)==1 and list(me.uv_layers.keys())==['UV_Base']
    xf=root.matrix_world.inverted()@o.matrix_world
    plane=np.array([xf@v.co for v in me.vertices])
    up=(plane[3]+plane[4]-plane[0]-plane[1])*.5
    coord=plane@np.column_stack(([0,1,0],up/np.linalg.norm(up)))
    corner=coord.min(axis=0)-.005
    span=coord.max(axis=0)-corner+.005
    xy=(coord-corner)/span
    data=me.uv_layers.new(name=UV,do_init=False)
    for z in me.loops:data.data[z.index].uv=xy[z.vertex_index]
    me.uv_layers.active_index=0
    me.uv_layers[0].active_render=True
    me.update()
    n=512
    grid=np.arange(n,dtype=np.float32)+.5
    X,Y=(grid[None,:]/n)*span[0]+corner[0],(grid[:,None]/n)*span[1]+corner[1]
    closest=np.full((n,n),np.inf)
    for a,b in zip(coord,np.roll(coord,-1,axis=0)):
        dx,dy=b-a
        d=np.abs(dx*(Y-a[1])-dy*(X-a[0]))/np.hypot(dx,dy)
        closest=np.minimum(closest,d)
    buf=np.zeros((n,n,4),np.float32)
    step=float(max(span))/n
    buf[:,:,0]=np.clip((SHAPE-closest)/step+.5,0,1)
    buf[:,:,1]=np.clip((.00064-closest)/step+.5,0,1)
    buf[:,:,3]=1
    img=bpy.data.images.new(OUTLINE,n,n,alpha=True,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(buf.ravel())
    img.update()
    img.pack()
    assert img.packed_file
    return img
def optic(o):
    slot=o.material_slots[0]
    assert slot.link=='OBJECT' and slot.material.name=='M_TJ_Study_Combiner' and slot.material.users==1
    m=slot.material
    m.name='M_TJ_V19_Combiner'
    edge=rim(o)
    tree=m.node_tree
    ns=tree.nodes
    link=tree.links.new
    def new(kind,caption,x,y):
        n=ns.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=caption
        return n
    # Absolute facing works on either side of the single transparent surface.
    g=new('NewGeometry','Actual sightline',-1190,790)
    a=new('VectorMath','Incidence',-960,770)
    a.operation='DOT_PRODUCT'
    link(g.outputs['Incoming'],a.inputs[0])
    link(g.outputs['Normal'],a.inputs[1])
    b=new('Math','Either side',-727,771)
    b.operation='ABSOLUTE'
    link(a.outputs['Value'],b.inputs[0])
    angle=new('MapRange','Soft tint change',-510,779)
    angle.interpolation_type='SMOOTHSTEP'
    angle.clamp=True
    angle.inputs['From Min'].default_value=.662
    angle.inputs['From Max'].default_value=.96
    link(b.outputs[0],angle.inputs['Value'])
    tint=new('MixRGB','Green-grey to violet',-275,780)
    link(angle.outputs[0],tint.inputs[0])
    for j,c in enumerate(TRANSMIT):tint.inputs[j+1].default_value=c
    clear=ns['Transparent BSDF']
    clear.location=(0,680)
    clear.label='Transmission'
    link(tint.outputs[0],clear.inputs[0])
    surface=ns['Principled BSDF']
    surface.location=(0,415)
    surface.inputs['Roughness'].default_value=.112
    surface.inputs['Metallic'].default_value=.76
    surface.inputs['Base Color'].default_value=(.435,.549,.597,1)
    ns['Fresnel'].location=(-485,340)
    reflect=ns['Map Range']
    reflect.location=(-271,337)
    reflect.inputs['To Min'].default_value=.108
    reflect.inputs['To Max'].default_value=.307
    ns['Mix Shader'].location=(376,670)
    uv=new('UVMap','Single pane',-675,-500)
    uv.uv_map=UV
    texture=new('TexImage','Narrow edge',-470,-500)
    texture.image=edge
    texture.extension='EXTEND'
    link(uv.outputs[0],texture.inputs[0])
    channels=new('SeparateColor','Width and reveal',-137,-510)
    link(texture.outputs[0],channels.inputs[0])
    weight=new('Math','Clear border',185,-300)
    weight.operation='MULTIPLY'
    weight.inputs[1].default_value=.73
    link(channels.outputs[0],weight.inputs[0])
    tone=new('MixRGB','Dark shoulder, fine catchlight',155,-570)
    tone.inputs[1].default_value=(.014,.032,.036,1)
    tone.inputs[2].default_value=(.171,.26,.281,1)
    link(channels.outputs[1],tone.inputs[0])
    edgecoat=new('BsdfPrincipled','Fine edge',422,-385)
    edgecoat.inputs['Metallic'].default_value=.47
    edgecoat.inputs['Roughness'].default_value=.215
    link(tone.outputs[0],edgecoat.inputs['Base Color'])
    final=new('MixShader','Edge on the same pane',816,610)
    link(weight.outputs[0],final.inputs[0])
    link(ns['Mix Shader'].outputs[0],final.inputs[1])
    link(edgecoat.outputs[0],final.inputs[2])
    output=ns['Material Output']
    output.location=(1040,610)
    link(final.outputs[0],output.inputs['Surface'])
    return dict(name=m.name,transmit=TRANSMIT,uv=UV,edge=SHAPE,pack=OUTLINE)
def apply():
    assert s.frame_current==1
    a=update_crown()
    a['optic']=optic(s.objects[SURFACE])
    a.update(visual_basis=['IAF LIMA 03:07.5, 03:36 and 00:12.5','WAC open','Closed MoD LA-5018','18 visual review'],
          choices='Apparent hue, edge width and reflectivity depend on view, exposure and lighting. This is a clear unlit window with no projected graphics or game binding.')
    return a
def validate(old,new):
    result={}
    for k,prev in old.items():
        current=new[k]
        if k in ('lighting','eyes','timeline'):
            assert prev==current
            continue
        delta=sorted(n for n in prev.keys()&current.keys() if prev[n]!=current[n])
        add=sorted(current.keys()-prev.keys())
        remove=sorted(prev.keys()-current.keys())
        assert delta==(sorted([SURFACE,'SM_TJ_Canopy']+['SM_TJ_In_Visor_'+i for i in 'CLR']) if k=='slots'else []),(k,delta)
        assert add==dict(uvs=[SURFACE+' / '+UV],packed=sorted([IMAGE,OUTLINE])).get(k,[]),(k,add)
        assert remove==(['TJ_V18_Crown_RG'] if k=='packed'else []),(k,remove)
        result[k]=dict(changed=delta,new=add,removed=remove)
    return result
