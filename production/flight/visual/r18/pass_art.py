"""Appearance of the glazing, using the selected 17 sheet and existing inserts.
One original two-channel image, evaluated on the pane itself, with no copy
of the glazing or new animated children. All measurements are art choices.
"""
import bpy
import numpy as np

PARENT='4af76e164c37b40f9abccf197584809e1726299d95b7985a40899e5740dcc90d'
SCOPE=('A slender paired trace on the moving crown, with a rounded forward turn. '
       'Let the bow inserts catch real scene reflections. Original pane, fixed '
       'screen, bow, three instrument faces, eye and motion retained.')
s=bpy.context.scene
root=s.objects['TJ • Root']
pane=s.objects['SM_TJ_Canopy']
UV='UV_V18_Crown'
MASK='TJ_V18_Crown_RG'
VISORS=['SM_TJ_In_Visor_'+side for side in 'CLR']
MAP=(2.18,1.35,1.35/8)
ART=dict(aft=2.260,turn=3.329,radius=.026,outer=.0094,core=.0023)
def crown():
    assert MASK not in bpy.data.images
    w,h=4096,512
    buf=np.zeros((h,w,4),np.float32)
    x0,length,depth=MAP
    x=x0+(np.arange(w,dtype=np.float32)+.5)[None,:]*(length/w)
    y=((np.arange(h,dtype=np.float32)+.5)[:,None]/h-.5)*depth
    # Distance to a pair of parallel lines, joined by one semicircle.
    d=np.abs(np.hypot(np.maximum(0,x-ART['turn']),y)-ART['radius'])
    edge=length/w
    fade=lambda v:np.clip(v/edge+.5,0,1)
    for i,k in enumerate(['outer','core']):
        a=ART[k]/2
        buf[:,:,i]=fade(a-d)*fade(x-ART['aft']+np.sqrt(np.maximum(0,a*a-d*d)))
    buf[:,:,3]=1
    assert np.max(buf[[0,-1],:,:2])==np.max(buf[:,[0,-1],:2])==0
    mask=bpy.data.images.new(MASK,w,h,alpha=True,float_buffer=False)
    mask.colorspace_settings.name='Non-Color'
    mask.pixels.foreach_set(buf.ravel())
    mask.update()
    mask.pack()
    assert mask.packed_file
    return mask

def unwrap():
    assert pane.parent.name=='CTRL_TJ_Canopy' and pane.data.users==1
    to_model=root.matrix_world.inverted()@pane.matrix_world
    m=pane.data
    assert [u.name for u in m.uv_layers]==['UV_Base']
    old=m.uv_layers.active_index
    original=m.uv_layers.active.active_render
    new=m.uv_layers.new(name=UV,do_init=False)
    x0,length,depth=MAP
    uv=[((p.x-x0)/length,.5+p.y/depth) for p in (to_model@v.co for v in m.vertices)]
    assert len(uv)==861 and abs(uv[20][1]-.5)<.001
    new.data.foreach_set('uv',np.array([uv[l.vertex_index] for l in m.loops],np.float32).ravel())
    m.uv_layers.active_index=old
    m.uv_layers.active.active_render=original
    m.update()

def paint(mask):
    slot=pane.material_slots[0]
    assert slot.material.name=='M_TJ_Study_Optical'
    paint=slot.material.copy()
    slot.material=paint
    paint.name='M_TJ_V18_MovingGlass'
    tree=paint.node_tree
    link=tree.links.new
    out=tree.nodes['Material Output']
    surf=out.inputs['Surface']
    base=surf.links[0].from_socket
    def node(kind,caption,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.label=caption
        n.location=(x,y)
        return n
    # The moving pane only. Use the inherited near-eye and back-face weight.
    # Keep direct gaze clear, let the sides pick up more real scene at a slant.
    normal=tree.nodes['Geometry']
    dot=node('VectorMath','Viewing angle',-970,1500)
    dot.operation='DOT_PRODUCT'
    link(normal.outputs['Normal'],dot.inputs[0])
    link(normal.outputs['Incoming'],dot.inputs[1])
    angle=node('Math','Unsigned cosine',-740,1500)
    angle.operation='ABSOLUTE'
    link(dot.outputs['Value'],angle.inputs[0])
    glaze=node('MapRange','Inside gloss at a slant',-500,1500)
    glaze.interpolation_type='SMOOTHSTEP'
    glaze.clamp=True
    for key,v in [('From Min',.30),('From Max',1),('To Min',.256),('To Max',.105)]:
        glaze.inputs[key].default_value=v
    link(angle.outputs[0],glaze.inputs[0])
    link(glaze.outputs['Result'],tree.nodes['Mix'].inputs[3])
    out.location=(1390,200)
    uv=node('UVMap','Crown only',-425,-900)
    uv.uv_map=UV
    img=node('TexImage','Outer trace and inset',-210,-900)
    img.image=mask
    img.extension='EXTEND'
    img.interpolation='Linear'
    link(uv.outputs[0],img.inputs['Vector'])
    parts=node('SeparateColor','R coverage · G detail',120,-900)
    link(img.outputs['Color'],parts.inputs[0])
    weight=node('Math','Retain some glazing',490,-535)
    weight.operation='MULTIPLY'
    weight.inputs[1].default_value=.93
    link(parts.outputs[0],weight.inputs[0])
    tone=node('MixRGB','Pale edges around a darker line',416,-900)
    tone.inputs[1].default_value=(.59,.574,.538,1)
    tone.inputs[2].default_value=(.058,.062,.066,1)
    link(parts.outputs[1],tone.inputs[0])
    edge=node('BsdfPrincipled','Soft silver',705,-628)
    link(tone.outputs[0],edge.inputs['Base Color'])
    edge.inputs['Roughness'].default_value=.347
    edge.inputs['Metallic'].default_value=.285
    mix=node('MixShader','Paint on moving sheet',1140,200)
    link(weight.outputs[0],mix.inputs[0])
    link(base,mix.inputs[1])
    link(edge.outputs[0],mix.inputs[2])
    link(mix.outputs[0],surf)
    return paint.name

def inserts():
    p=bpy.data.materials['M_TJ_Study_DarkSilver'].copy()
    p.name='M_TJ_V18_BowSilver'
    shader=p.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(.32,.365,.37,1)
    shader.inputs['Metallic'].default_value=.93
    shader.inputs['Roughness'].default_value=.073
    for k in VISORS:
        o=s.objects[k]
        assert o.data.users==1 and o.material_slots[2].material.name=='M_TJ_Study_DarkSilver'
        o.material_slots[2].material=p
    return p.name

def apply():
    assert s.frame_current==1
    unwrap()
    glass=paint(crown())
    silver=inserts()
    return dict(moving_glass=glass,trace=ART,uv=UV,uv_range=MAP,pack=MASK,insert=silver,inside_reflection=[.105,.256],
        visual_basis=['Banked LA-5018','Raised WAC detail','Bengaluru open','LIMA 00:12.5 and 03:36'],
        choices='Assume one pair centred near the crown. Stroke widths, rear termination, '
            'insert finish and symmetry are art estimates. No cockpit function is implied.')

def validate(old,new):
    delta={}
    for k,prev in old.items():
        now=new[k]
        if k in ('timeline','lighting','eyes'):
            assert prev==now
            continue
        assert prev.keys()<=now.keys()
        diff=sorted(n for n in prev if prev[n]!=now[n])
        add=sorted(now.keys()-prev.keys())
        assert diff==(sorted([pane.name,*VISORS]) if k=='slots' else []),(k,diff)
        assert add==dict(packed=[MASK],uvs=[pane.name+' / '+UV]).get(k,[]),(k,add)
        delta[k]=dict(changed=diff,new=add)
    return delta
