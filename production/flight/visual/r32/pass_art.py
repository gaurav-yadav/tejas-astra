"""Visual 32. Make a narrow repeated finish on the fixed windscreen
flange and exposed moving shoulder. Leave both silhouettes and all existing
rigid bodies untouched. Mark spacing is a visual approximation only."""
from pathlib import Path
import hashlib,math
import numpy as np
import bpy
PARENT='13fbb23cf31cd8b9766c2d1c51c1d065e6d0c043baac157a46a40cc86be32b5b'
SCOPE='Separate the moving shoulder and fixed flange in light. Subdue the bright hardware on the inner rim and refine the existing insert gloss. No new parts or changes to travel.'
PAINT='TJ • V32 • Bow finish'
FIXED='SM_TJ_Bow'
HOOP='SM_TJ_CanopyArch'
FAST='SM_TJ_In_ArchFixings'
SILVER=['SM_TJ_In_Visor_'+v for v in 'CLR']
UV='Bow details'
N=46
M=38
VC=.349
EXTERIOR=.941
SHADE=(.108,.135,.144,1.)
def pattern():
    """Packed original mask. Red modulates paint. Green carries shallow relief.
    Keep the cross section rotationally neutral under changing illumination.
    The end caps and rear wall of the fixed rim use the original material."""
    assert PAINT not in bpy.data.images
    w,h=2048,128
    y,x=np.mgrid[:h,:w]
    arc=(x+.5)*N/w
    dx=((arc%1)-.5)*.0299
    # The two arcs of the tube face different observers. The fixed rim
    # uses only the first band. The exposed front of the moving rim has
    # its own narrow finish visible when the canopy is raised.
    v=(y+.5)/h
    dy=np.minimum(abs(v-VC),abs(v-EXTERIOR))*.080
    exposed=v>.73
    r=np.hypot(dx,dy)*np.where(exposed,1.18,1.)
    def disc(radius,feather=.00033):
        t=np.clip((radius+feather-r)/(feather*2),0,1)
        return t*t*(3-2*t)
    field=disc(.00334)
    ring=field-disc(.00288)
    inset=disc(.00228)
    centre=disc(.00161)
    phase=np.floor(arc)*1.863
    cut=np.clip((.00049-abs(dx*np.cos(phase)+dy*np.sin(phase)))/.00034,0,1)*inset
    tone=1.-.40*field-.32*ring-.40*inset-.14*centre-.065*cut
    tone=np.where(exposed,1.-.66*(1.-tone),tone)
    z=.5-.24*ring+.16*inset-.13*cut
    cells=np.ones((h,w,4),np.float32)
    cells[:,:,0]=np.clip(tone,.032,1.)
    cells[:,:,1]=z
    cells[:,:,2]=field
    image=bpy.data.images.new(PAINT,width=w,height=h,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(cells.ravel())
    image.update()
    image.file_format='PNG'
    image.filepath_raw='//study/bow-finish32.png'
    image.pack()
    assert image.packed_file and image.users==0
    return image
def decorated(ob,mask,tag,uv,scale):
    # Keep the existing colour variation. Do not key or disconnect other
    # surfaces, including the glass. Share the unlit data only.
    slot=ob.material_slots[0]
    old=slot.material
    assert old.name=='M_TJ_V03_FramePaint'
    new=old.copy()
    new.name='M_TJ_V32_'+tag
    slot.link='OBJECT'
    slot.material=new
    nt=new.node_tree
    p=nt.nodes['Principled BSDF']
    wire=nt.links.new
    def node(kind,x,y,label):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=(p.location.x+x,p.location.y+y)
        n.label=label
        return n
    tx=node('TexImage',-990,-585,'Unlit pigment and relief')
    tx.image=mask
    tx.interpolation='Linear'
    tx.extension='EXTEND'
    uv_node=node('UVMap',-1260,-575,'Arc coordinates')
    uv_node.uv_map=uv
    wire(uv_node.outputs[0],tx.inputs['Vector'])
    sep=node('SeparateColor',-675,-570,'Paint, height, footprint')
    wire(tx.outputs['Color'],sep.inputs[0])
    before=p.inputs['Base Color'].links[0].from_socket
    darken=node('VectorMath',-478,-415,'Rim finish')
    darken.operation='MULTIPLY'
    multiplier=sep.outputs[0]
    if tag=='Screen':
        # Keep the little marks quieter on the pale outer strip.
        reserve=node('Math',-472,-158,'Pale flange')
        reserve.operation='MULTIPLY_ADD'
        reserve.inputs[1].default_value=.69
        reserve.inputs[2].default_value=.31
        wire(multiplier,reserve.inputs[0]);multiplier=reserve.outputs[0]
    wire(before,darken.inputs[0]);wire(multiplier,darken.inputs[1])
    coloured=node('VectorMath',-229,-310,'Paint value')
    coloured.operation='SCALE'
    coloured.inputs['Scale'].default_value=scale
    wire(darken.outputs[0],coloured.inputs[0]);wire(coloured.outputs[0],p.inputs['Base Color'])
    bump=node('Bump',-245,-615,'Fine inset')
    bump.inputs['Strength'].default_value=.66
    bump.inputs['Distance'].default_value=.00135
    wire(sep.outputs[1],bump.inputs['Height'])
    if p.inputs['Normal'].is_linked:wire(p.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    wire(bump.outputs[0],p.inputs['Normal'])
    nt.nodes.active=tx
    return old,new
def face(obj,mask):
    mesh=obj.data
    assert mesh.users==1 and len(mesh.vertices)==82 and len(mesh.polygons)==40
    assert len(obj.modifiers)==1 and obj.modifiers[0].type=='SOLIDIFY'
    mod=obj.modifiers[0]
    assert mod.material_offset==mod.material_offset_rim==0
    before=mesh.uv_layers.active.name
    l=mesh.uv_layers.new(name=UV,do_init=False)
    margin=.5*(N-M)/N
    pts=[mesh.vertices[i].co.lerp(mesh.vertices[i+41].co,.5)for i in range(41)]
    chord=np.asarray([(a-b).length for a,b in zip(pts,pts[1:])])
    coords=np.r_[0,np.cumsum(chord)]/chord.sum()
    for poly in mesh.polygons:
        for j in poly.loop_indices:
            v=mesh.loops[j].vertex_index
            i=v%41
            length=(mesh.vertices[i].co-mesh.vertices[i+41].co).length
            l.data[j].uv=(margin+coords[i]*M/N, VC+(.5 if v>=41 else -.5)*length/.080)
    mesh.uv_layers.active=mesh.uv_layers[before]
    mesh.update()
    old,new=decorated(obj,mask,'Screen',UV,.97)
    # The existing Solidify creates back faces. Use plain paint for them
    # so the exterior row does not repeat on the inner wall.
    assert len(mesh.materials)==1
    mesh.materials.append(old)
    mod.material_offset=1
    mod.material_offset_rim=1
    return dict(material=new.name,original=old.name,layer=UV,marks=M,
        arc=float(chord.sum()),back_and_edge_slot=1,front_slot=0)
def hardware(obj):
    assert obj.parent.name=='CTRL_TJ_Canopy'
    assert obj.material_slots[1].material.name=='M_TJ_V03_Aluminium'
    m=obj.material_slots[1].material.copy()
    m.name='M_TJ_V32_InnerFixing'
    obj.material_slots[1].link='OBJECT'
    obj.material_slots[1].material=m
    p=m.node_tree.nodes['Principled BSDF']
    assert not p.inputs['Base Color'].is_linked
    p.inputs['Base Color'].default_value=(.065,.076,.085,1)
    p.inputs['Metallic'].default_value=.49
    p.inputs['Roughness'].default_value=.43
    return m.name
def apply():
    s=bpy.context.scene
    assert s['Mac study']=='mac-visual-r31' and s.frame_current==1 and bpy.app.background
    obs=s.objects
    im=pattern()
    front=face(obs[FIXED],im)
    rim=obs[HOOP]
    assert rim.type=='CURVE' and rim.parent.name=='CTRL_TJ_Canopy'
    assert len(rim.data.splines[0].points)==41 and abs(rim.data.bevel_depth-.013)<.00001
    _,c=decorated(rim,im,'MovingBow','UVMap',.72)
    silver=obs[SILVER[0]].material_slots[2].material
    assert silver.name=='M_TJ_V19_BowSilver' and silver.users==3
    silver=silver.copy();silver.name='M_TJ_V32_BowSilver'
    sh=silver.node_tree.nodes['Principled BSDF']
    sh.inputs['Base Color'].default_value=SHADE
    sh.inputs['Roughness'].default_value=.085
    for ob in SILVER:
        sl=obs[ob].material_slots[2]
        sl.link='OBJECT';sl.material=silver
    fixed=hardware(obs[FAST])
    bpy.context.view_layer.update()
    assert im.users==2
    return dict(fixed=front,moving=dict(material=c.name,marks=N,v=VC,exterior=EXTERIOR,inner=fixed),insert=silver.name,
                texture=hashlib.sha256(im.packed_file.data).hexdigest(),
                limits='Estimates for visible finish only. Closed overlap, spacing, colour, exact handedness and material identity remain uncertain. No fixed symbol on the glossy faces.')
def validate(a,b):
    diff={}
    for key,val in a.items():
        if not isinstance(val,dict):
            assert b[key]==val,key
            continue
        assert not val.keys()-b[key].keys()
        added=sorted(b[key].keys()-val.keys())
        assert added=={'packed':[PAINT],'uvs':[FIXED+' / '+UV]}.get(key,[]),(key,added)
        changed=sorted(k for k in val if val[k]!=b[key][k])
        assert changed==sorted({ 'slots':[FIXED,HOOP,FAST,*SILVER] }.get(key,[])),(key,changed)
        diff[key]=dict(changed=changed,new=added,removed=[])
    return diff
