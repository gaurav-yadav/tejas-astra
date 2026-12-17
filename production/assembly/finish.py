"""Offline visual finish from the reviewed consolidation. No simulator data.
Use base_uv.py and paint.py before this file. Every texture is packed on save.
"""
from pathlib import Path
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
import numpy as np
import bpy,sys,json,math,re,hashlib,collections
project=Path.cwd()
tmp=project/'.research/consolidate-17'
src=Path(bpy.data.filepath)
base=project/'production'
mode,rev=sys.argv[sys.argv.index('--')+1:]
assert mode.isalnum() and re.fullmatch('P5-r[0-9]{2}',rev)
parentname='P4-r10'
assert bpy.app.background and src==base/('Tejas-'+parentname+'.blend')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
psha=digest(src)
assert json.loads((base/'evidence'/parentname/'study.json').read_text())['sha256']==psha
dest=base if mode=='candidate' else tmp/'looks'/mode
save=dest/('Tejas-'+rev+'.blend')
out=dest/'evidence'/rev
assert not save.exists() and not out.exists(),save
sc=bpy.context.scene
sc.frame_set(1)
R=sc.objects['TJ • Root']
inv=R.matrix_world.inverted()
def obj(n):return sc.objects['SM_TJ_'+n]
def log(*a):print(*a,flush=True)
def model():return [o for o in sc.objects if o.name.startswith('SM_TJ_') and o.type in ('MESH','CURVE') and not o.hide_render]
def coords(o):return inv@o.matrix_world
oldobjects=set(o.name for o in model())
assert all(o.data.users==1 for o in model())
def signature():
    H=hashlib.sha256()
    for o in sorted(model(),key=lambda o:o.name):
        if o.name.startswith('SM_TJ_FinStrip_'):continue
        H.update(o.name.encode())
        H.update(np.asarray(o.matrix_world,dtype=np.float32).tobytes())
        if o.type=='MESH':
            pts=np.empty(len(o.data.vertices)*3,dtype=np.float32)
            o.data.vertices.foreach_get('co',pts)
            H.update(pts.tobytes())
        else:
            for spline in o.data.splines:
                for p in list(spline.points)+list(spline.bezier_points):H.update(np.array(p.co[:],dtype=np.float32).tobytes())
    return H.hexdigest()
before=signature()
authoring=json.loads((tmp/'art/layout.json').read_text())
serial=authoring['serial'].replace(' ','')
plates=authoring['plates']
data=json.loads((tmp/'uv/sheets.json').read_text())
assert data['parent']==psha
atlas=np.load(tmp/'uv/sets.npz',allow_pickle=False)
log('Locked parent',psha[:12],len(oldobjects))
# Fit the two existing tiny pale strips along the leading sweep and clear the
# serial. Project each existing vertex onto the actual fin, retaining topology.
f=obj('Fin')
vf=coords(f)
tree=BVHTree.FromPolygons([vf@v.co for v in f.data.vertices],[list(p.vertices)for p in f.data.polygons])
for sign,side in ((-1,'R'),(1,'L')):
    ob=obj('FinStrip_'+side)
    xf=coords(ob)
    for v in ob.data.vertices:
        q=xf@v.co
        a=(q.x+5.01)*1.81
        b=(q.z-3.579)*1.21
        x=-4.565+.794*a+.608*b
        z=3.592-.608*a+.794*b
        p,normal,*_=tree.ray_cast(V((x,sign*.52,z)),V((0,-sign,0)),1.01)
        assert p is not None and p.y*sign>.008,(x,z)
        p.y+=sign*.0022
        v.co=xf.inverted()@p
    ob.data.update()
bpy.context.view_layer.update()
log('Fitted pale fin accents')
# All visible artist meshes receive unique base sheets. Existing curves have
# generated strip UVs on evaluation. Paint layers are a second editable UV set.
for sheet,row in data['sheets'].items():
    for name in row['names']:
        a=sc.objects[name];m=a.data
        a['Base sheet']=sheet
        uv=m.uv_layers.new(name='UV_Base',do_init=False)
        xy=atlas[name].astype(np.float32)
        assert xy.shape==(len(m.loops),2)
        uv.data.foreach_set('uv',xy.ravel())
        uv.active_render=True
images={}
for name in plates:
    path=tmp/'art'/(name+'.png')
    image=bpy.data.images.load(str(path),check_existing=False)
    image.name='TJ • '+name+' • '+serial
    image.colorspace_settings.name='sRGB'
    image.alpha_mode='STRAIGHT'
    image.pack()
    image.filepath='//paint/'+name+'.png'
    for pf in image.packed_files:pf.filepath=image.filepath
    assert image.packed_file
    images[name]=image
def paint_map(o,name):
    plate=plates[name]
    uv=o.data.uv_layers.new(name='UV_'+name,do_init=False)
    a=coords(o)
    N=a.to_3x3().inverted().transposed()
    vs=[a@v.co for v in o.data.vertices]
    # Deliberately clip vertical edges and return faces outside each island.
    ar=np.full((len(o.data.loops),2),-1.0,dtype='f')
    for p in o.data.polygons:
        pt=a@p.center;nn=(N@p.normal).normalized()
        if name in ('Deck','Wings'):
            side=-1 if nn.z>0 else 1
            if abs(nn.z)<.28:continue
        elif name=='Covers':side=-1
        else:
            side=1 if pt.y>0 else -1
            if name=='Cheeks' and (abs(pt.y)<.89 or nn.y*side<.22):continue
            if name=='Fuselage' and abs(pt.y)<.08:continue
            if name=='Fin' and nn.y*side<.31:continue
        for i in p.loop_indices:
            v=vs[o.data.loops[i].vertex_index]
            x,y=v.x,v.z
            if name=='Deck':y=v.y
            if name=='Wings':y=abs(v.y)
            if name=='Covers':x=v.y
            u=(x-plate['x0'])/(plate['x1']-plate['x0'])
            t=(y-plate['y0'])/(plate['y1']-plate['y0'])
            if side>0 and plate['reflected']:u=1-u
            ar[i]=(u,(t+int(side<0 and plate['rows']==2))/plate['rows'])
    uv.data.foreach_set('uv',ar.ravel())
    o.data.uv_layers.active_index=0
    o.data.uv_layers[0].active_render=True
for o in model():
    n=o.name[6:]
    if n in ('Body','Spine','FinBase'):
        paint_map(o,'Fuselage')
        paint_map(o,'Deck')
    if n in ('Fin','FinRear'):paint_map(o,'Fin')
    if n.startswith(('Wing_','InnerEdge_','OuterEdge_')):paint_map(o,'Wings')
    if n.startswith(('Cheek_','Lip_')):paint_map(o,'Cheeks')
    if n.startswith('MainDoor_'):paint_map(o,'Covers')
def cylindrical(o):
    # 40 sectors already exist in the mesh. Wrap the same pair of trim motifs
    # around the arc using face-local UVs, including across the seam.
    uv=o.data.uv_layers.new(name='UV_Metal',do_init=False)
    a=coords(o)
    for p in o.data.polygons:
        idx=[o.data.loops[i].vertex_index%40 for i in p.loop_indices]
        start=39 if 0 in idx and 39 in idx else min(idx)
        for i,k in zip(p.loop_indices,idx):
            q=a@o.data.vertices[o.data.loops[i].vertex_index].co
            u=q.x+6.63
            t=(start%4+(k-start)%40)/4
            uv.data[i].uv=(u,t)
    o.data.uv_layers.active_index=0;o.data.uv_layers[0].active_render=True
def wheel_map(o):
    n=o.name[6:]
    tyre=obj(n.split('_')[0]+'_'+n.split('_')[1][0]+'Tyre')
    A=coords(tyre)
    v=[A@a.co for a in tyre.data.vertices]
    c=V([(min(q[j] for q in v)+max(q[j] for q in v))*.5 for j in range(3)])
    d=max(q.z for q in v)-min(q.z for q in v)
    uv=o.data.uv_layers.new(name='UV_Wheels',do_init=False)
    W=coords(o)
    for i,lp in enumerate(o.data.loops):
        q=(W@o.data.vertices[lp.vertex_index].co-c)/(d*1.04)
        uv.data[i].uv=(q.x+.5,q.z+.5)
    o.data.uv_layers.active_index=0;o.data.uv_layers[0].active_render=True
for n in ('Rim','RearRecess'):cylindrical(obj(n))
for o in model():
    if o.type=='MESH' and o.name.endswith(('Hub','Tyre','Centre')):wheel_map(o)
log('Packed images',list(images),len(atlas.files))
def rgb(s):
    a=bytes.fromhex(s)
    return tuple(pow((k/255+.055)/1.055,2.4) if k/255>.04045 else k/(255*12.92) for k in a)+(1.,)
def node(nt,kind,x,y,label=None):
    n=nt.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    if label:n.label=label
    return n
def plug(nt,fr,to):nt.links.new(fr,to)
def shade(label,hex,rough,met=0,*,paint=(),surface='',coat=0):
    m=bpy.data.materials.new('M_TJ_'+label)
    m.use_nodes=True
    nt=m.node_tree
    nt.nodes.clear()
    bs=node(nt,'BsdfPrincipled',530,370)
    sink=node(nt,'OutputMaterial',838,370)
    plug(nt,bs.outputs[0],sink.inputs[0])
    bs.inputs['Base Color'].default_value=rgb(hex)
    bs.inputs['Metallic'].default_value=met
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Specular IOR Level'].default_value=.298 if surface=='paint' else .418
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=.29
    m.diffuse_color=rgb(hex);m.roughness=rough;m.metallic=met
    if not surface and not paint:return m
    base_color=node(nt,'RGB',-1590,345,'Base coat')
    base_color.outputs[0].default_value=rgb(hex)
    color=base_color.outputs[0]
    if surface:
        steel=surface=='metal';rubber=surface=='rubber'
        tex=node(nt,'TexCoord',-1610,-10,'Local coordinates')
        broad=node(nt,'TexNoise',-1360,70,'Subtle tonal drift')
        plug(nt,tex.outputs['Object'],broad.inputs['Vector'])
        broad.inputs['Scale'].default_value=6.0 if rubber else 3.7 if steel else 2.70
        broad.inputs['Detail'].default_value=3.6
        broad.inputs['Roughness'].default_value=.64
        mixed=node(nt,'MixRGB',-1060,336,'Pigment variation')
        mixed.blend_type='OVERLAY'
        mixed.inputs[0].default_value=.39 if rubber else .32 if steel else .215
        plug(nt,color,mixed.inputs[1]);plug(nt,broad.outputs[0],mixed.inputs[2])
        color=mixed.outputs[0]
        granular=node(nt,'TexNoise',-985,-201,'Micro texture')
        plug(nt,tex.outputs['Object'],granular.inputs['Vector'])
        granular.inputs['Scale'].default_value=71. if steel else 124 if rubber else 89.
        granular.inputs['Detail'].default_value=2.18
        granular.inputs['Roughness'].default_value=.654
        r=node(nt,'MapRange',-716,-91,'Satin response')
        r.inputs['To Min'].default_value=rough-(.173 if steel else .117)
        r.inputs['To Max'].default_value=rough+(.185 if steel else .127)
        plug(nt,broad.outputs[0],r.inputs['Value'])
        plug(nt,r.outputs[0],bs.inputs['Roughness'])
        bump=node(nt,'Bump',155,-194,'Fine relief')
        bump.inputs['Strength'].default_value=.38 if rubber else .21 if steel else .119
        bump.inputs['Distance'].default_value=.00053 if rubber else .00043
        plug(nt,granular.outputs['Fac'],bump.inputs['Height'])
        plug(nt,bump.outputs[0],bs.inputs['Normal'])
    for j,name in enumerate(paint):
        tx=node(nt,'UVMap',-1002,779+362*j)
        tx.uv_map='UV_'+name
        img=node(nt,'TexImage',-749,780+362*j,'Packed • '+name)
        img.image=images[name];img.extension='CLIP'
        img.interpolation='Linear'
        plug(nt,tx.outputs[0],img.inputs['Vector'])
        mix=node(nt,'MixRGB',-310+j*292,424+158*j,'Paint • '+name)
        plug(nt,img.outputs['Alpha'],mix.inputs[0]);plug(nt,color,mix.inputs[1]);plug(nt,img.outputs['Color'],mix.inputs[2])
        color=mix.outputs[0]
    plug(nt,color,bs.inputs['Base Color'])
    return m
def glass():
    m=bpy.data.materials.new('M_TJ_Optical')
    m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    t=node(nt,'BsdfTransparent',-284,290,'Neutral tint')
    t.inputs['Color'].default_value=(.934,.966,.953,1)
    refl=node(nt,'BsdfPrincipled',-281,130,'Sky reflection')
    refl.inputs['Base Color'].default_value=(.513,.638,.691,1)
    refl.inputs['Metallic'].default_value=.81
    refl.inputs['Roughness'].default_value=.163
    fr=node(nt,'Fresnel',-831,609,'Glancing angle')
    fr.inputs['IOR'].default_value=1.47
    fac=node(nt,'MapRange',-563,615,'Preserve cockpit depth')
    fac.inputs['To Min'].default_value=.061
    fac.inputs['To Max'].default_value=.838
    plug(nt,fr.outputs[0],fac.inputs[0])
    mix=node(nt,'MixShader',87,370)
    plug(nt,fac.outputs[0],mix.inputs[0]);plug(nt,t.outputs[0],mix.inputs[1]);plug(nt,refl.outputs[0],mix.inputs[2])
    end=node(nt,'OutputMaterial',392,365)
    plug(nt,mix.outputs[0],end.inputs[0])
    m.diffuse_color=(.21,.328,.404,.29)
    m.roughness=.123
    if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
    return m

# All colour values are art swatches, in sRGB. No claim of paint matching.
def coat(n,c,plates=(),r=.467):
    return shade(n,c,r,paint=plates,surface='paint',coat=.064)
def metal(n,c,r=.373,m=.67):
    trim=('Metal',) if n.startswith(('Titanium','InnerPetal','LipJoint')) else ('Wheels',) if n=='WheelFace' else ()
    return shade(n,c,r,m,paint=trim,surface='metal')
skin='687783'
materials={
 'skin':coat('Satin',skin),
 'body':coat('Airframe',skin,('Fuselage','Deck')),
 'fin':coat('FinPaint',skin,('Fin',)),
 'finrear':coat('Rudder','65747f',('Fin',),.44),
 'cheek':coat('Shoulders',skin,('Cheeks',)),
 'wing':coat('Delta',skin,('Wings',)),
 'panel':coat('EdgePanels','657480',('Wings',),.45),
 'plate':coat('DoorDigits','6b7d87',('Covers',),.44),
 'door':coat('DoorPaint','697c87',(),.438),
 'nose':coat('PaleNose','a4abab',(),.51),
 'lip':coat('IntakeLip','687883',('Cheeks',)),
 'return':shade('Opening','2d3d48',.554),
 'hole':shade('Depth','1b2229',.67),
 'slot':shade('Break','37444d',.56),
 'seam':shade('Line','455866',.481),
 'rim':shade('EdgeLight','8e9ca4',.393,.2),
 'inset':shade('BayShadow','465760',.54),
 'well':shade('Lining','647682',.553,.06),
 'welllip':shade('LiningLip','8c989d',.482,.22),
 'gear':metal('Cast','b5bec0',.456,.265),
 'hub':metal('Hub','a4b0b6',.373,.54),
 'face':metal('WheelFace','9da7af',.399,.474),
 'cuff':metal('Piston','717d84',.273,.82),
 'steel':metal('Hardware','737e85',.361,.57),
 'recess':shade('Graphite','26313a',.601),
 'tyre':shade('Tyre','222528',.692,surface='rubber',paint=('Wheels',)),
 'sole':shade('ContactBand','323337',.76,surface='rubber'),
 'seal':shade('Seal','29343c',.616),
 'frame':coat('CanopyFrame','64757e'),
 'clear':glass(),
 'pad':shade('SeatTextile','404735',.86,surface='rubber'),
 'belt':shade('Harness','9a9681',.73),
 'edge':shade('SoftEdge','586256',.78),
 'strap':shade('Liner','343c3f',.767),
 'buck':metal('Buckles','b7b4a8',.358,.704),
 'strip':shade('PaleInsert','c0cfa1',.342),
 'aft0':metal('TitaniumA','95928d',.488,.65),
 'aft1':metal('TitaniumB','858585',.451,.62),
 'aft2':metal('TitaniumC','969796',.485,.65),
 'aft3':metal('TitaniumD','8e8b87',.487,.62),
 'metaljoin':metal('LipJoint','635f5b',.537,.58),
 'throat':metal('InnerPetal','756b62',.66,.34),
 'throat2':metal('InnerPetalLight','766b61',.641,.37),
 'dark':shade('EndShadow','191817',.75),
 'hotband':metal('ShoulderBand','615d5e',.303,.821),
 'ring':metal('SteelBand','aca79f',.348,.796),
 'light':bpy.data.materials['M_TJ_LensStudy'],
}
def matkey(n,old,i):
    if old=='LensStudy':return 'light'
    if n in ('Body','Spine','FinBase'):return 'body'
    if n=='Fin':return 'fin'
    if n=='FinRear':return 'finrear'
    if n=='Nose':return 'nose'
    if n in ('Canopy','Screen'):return 'clear'
    if n.startswith('Wing_'):return ('wing','slot','hole')[i]
    if n.startswith(('InnerEdge_','OuterEdge_')):return 'panel'
    if n.startswith(('InnerEdgeReturn','OuterEdgeReturn','FinBoundary','FinTopBreak','FinFootBreak','FinSillReturn','FinFrontReturn')):return 'slot'
    if n.startswith('Cheek_'):return 'cheek'
    if n.startswith('Lip_'):return 'lip'
    if n.startswith('Mouth_'):return 'return'
    if n.startswith(('ShoulderShade','Gap_')):return 'slot'
    if n.startswith('MainDoor_') and i==0:return 'plate'
    if n.startswith(('FrontLeaf_','FrontDoor_','FrontStep_','MainLeaf_')) and i==0:return 'door'
    if n in ('Projection','End'):return 'recess'
    if n.startswith('ShelfBreak'):return 'slot'
    if n in ('Tip',):return 'ring'
    if n=='Blade':return 'slot'
    if n.startswith(('BowSeal','AftFrameSeal','Seal_','CanopyLiner','CanopyInner','CanopyArchLiner','TubEdge','SillJoint','CanopyRail','ScreenToe')):return 'seal'
    if n in ('AftFrame','Bow','CanopyArch') or n.startswith(('Sill_','CanopyFlange_')):return 'frame'
    if n in ('Cushion','HeadPad'):return 'pad'
    if n in ('Backrest','Headrest') or n.startswith('Bolster'):return 'strap'
    if n.startswith(('SeatSide','ShoulderPad')):return 'edge'
    if n.startswith('SeatWeb'):return 'belt'
    if n.startswith('SeatTrim'):return 'buck'
    if n.startswith(('DeckTrim','SeatRail','AftCoaming')):return 'steel'
    if n.startswith(('Coaming','GlareShield','Tub','Brow','AftDeck','Seat','SillPad')):return 'recess'
    if n=='Collar':return 'hotband'
    if n=='Rim':return 'aft0' if i==0 else 'metaljoin'
    if n=='Back':return 'dark'
    if n=='RearRecess':return 'throat'
    if n.startswith(('Oval_','RearMark','AftInset','LightMask')):return 'hole'
    if n.startswith(('OvalBar','OvalRim','AftLip','BrightCore')):return 'rim'
    if n.startswith(('ForwardStrip','FinStrip','AftStrip','LightFace')):return 'strip'
    if n.endswith('Tyre'):return 'tyre'
    if n.endswith(('Hub','Centre')):return 'face'
    if n.startswith(('MainRim','FrontRim')):return 'hub'
    if n.startswith(('HubInset','FrontInset','MainInset')):return 'slot'
    if n.startswith(('MainCentreCap','FrontCentreCap','MainBoss','FrontBoss')):return 'cuff'
    if n.startswith(('Cuff_','MainBand','NoseBand','LightFrame','FrontBrace','MainLink')):return 'cuff'
    if n.startswith(('Leg_','Strut_','FrontLeg','FrontAxle','Fork','UpperFork','Axle_')):return 'gear'
    return {'CheekShadow':'return','Clay':'skin','Glass':'clear','Joint':'slot','Metal':'steel','Nose':'rim','Panel':'skin','Recess':'hole','Strip':'strip','Trim':'seam','WellBacking':'well','WellInset':'inset','WellReturn':'well','WellRim':'welllip'}[old]
def addmat(m,k):
    m.materials.append(materials[k])
    return len(m.materials)-1
for o in model():
    n=o.name[6:];m=o.data
    for i,mat in enumerate(list(m.materials)):
        k=matkey(n,mat.name[5:] if mat else 'Joint',i)
        m.materials[i]=materials[k]
    if n in ('Rim','RearRecess'):
        tf=coords(o)
        if n=='Rim':
            row=[0]+[addmat(m,'aft'+str(k)) for k in [1,2,3]]
            bright=addmat(m,'ring');collar=addmat(m,'hotband');join=1
        else:row=[0,addmat(m,'throat2')]
        for p in m.polygons:
            x,y,z=tf@p.center
            step=math.floor((math.atan2(z-2.02,y)+math.pi)*20/math.tau)
            if n=='RearRecess':p.material_index=row[step%2]
            elif x> -5.875:p.material_index=bright if p.material_index==0 else collar
            elif x< -6.575:p.material_index=join
            elif x< -6.51:p.material_index=collar if p.material_index==0 else join
            else:p.material_index=row[(step*7+step//3)%4]
    if n.endswith('Tyre'):
        slot=addmat(m,'sole')
        A=coords(o)
        u=[A@v.co for v in m.vertices]
        mid=(min(p.y for p in u)+max(p.y for p in u))*.5
        width=max(p.y for p in u)-min(p.y for p in u)
        for p in m.polygons:
            if abs((A@p.center).y-mid)<.227*width:p.material_index=slot
    if n.startswith('Mouth_'):
        step=addmat(m,'hole')
        for p in m.polygons:
            if (coords(o)@p.center).x<1.39:p.material_index=step
# Reuse the existing lens shader and its animated strength socket exactly.
# A soft concentric reflector prevents the blank rectangle look in the off pose.
nt=materials['light'].node_tree
bs=nt.nodes['Principled BSDF']
local=node(nt,'TexCoord',-1445,226,'Lens space')
vec=node(nt,'VectorMath',-1244,206,'Reflector width and height')
vec.operation='MULTIPLY'
vec.inputs[1].default_value=(0,16.8,14.26)
plug(nt,local.outputs['Object'],vec.inputs[0])
rad=node(nt,'VectorMath',-1032,220,'Local radius');rad.operation='LENGTH'
plug(nt,vec.outputs[0],rad.inputs[0])
rmp=node(nt,'ValToRGB',-780,228,'Reflector rings')
rmp.color_ramp.elements[0].color=rgb('faf2d3')
rmp.color_ramp.elements[1].color=rgb('545d64')
for t,col in [(.155,'f5eccc'),(.185,'b8b5a0'),(.237,'ded8be'),(.31,'a4acaf'),(.345,'e6e2ce'),(.449,'c2c7c8'),(.472,'dadacb'),(.58,'8d999f'),(.648,'bdc5c6'),(.663,'dedcc5'),(.80,'a2abb0'),(.836,'f7eed9'),(.871,'c0bca9'),(.91,'535c60'),(.94,'818587')]:
    e=rmp.color_ramp.elements.new(t);e.color=rgb(col)
plug(nt,rad.outputs['Value'],rmp.inputs['Fac'])
plug(nt,rmp.outputs[0],bs.inputs['Base Color'])
plug(nt,rmp.outputs[0],bs.inputs['Emission Color'])
bs.inputs['Roughness'].default_value=.228
bs.inputs['Metallic'].default_value=.28
materials['light'].name='M_TJ_Lens'
for m in list(bpy.data.materials):
    if m.users==0:bpy.data.materials.remove(m)
assert signature()==before
log('Assigned materials',len(materials))

# Studio sits outside the editable aircraft. The sweep is keyed only in the
# presentation collection. Its rotation follows each cut, with no intersecting
# foreground while the camera looks up from below. No keyed visibility or scale.
exec((base/'motion_studio.py').read_text())
studio_group=next(c for c in bpy.data.collections if 'Studio and' in c.name)
floor=studio()
light('Studio • low card R',(1.35,-5.1,1.05),(-.52,-.61,.787),54,3.8,(.95,.97,1),1.95)
light('Studio • low card L',(1.42,5.1,1.02),(-.51,.61,.79),63,3.8,(.897,.931,1),1.95)
floor.name='Studio • matte sweep'
floor['scope']='Presentation ground. Hidden in the modelling viewport. Exclude the studio from asset selection.'
floor.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.154,.187,.215,1)
floor.hide_set(True)
floor.hide_select=True
for a in tuple(sc.collection.objects):
    if a.type=='LIGHT' or a==floor:
        studio_group.objects.link(a)
        sc.collection.objects.unlink(a)
for first,last,*_ in shots:
    for frame in (first,(first+last)//2,last):
        _,_,_,visible,heading=shot(frame)
        floor.rotation_euler.z=heading
        floor.location.z=0 if visible else -900.
        floor.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        floor.keyframe_insert(data_path='location',index=2,frame=frame)
act=floor.animation_data.action
act.name='Studio • floor follow'
bag=act.layers[0].strips[0].channelbag(floor.animation_data.action_slot)
for fc in bag.fcurves:
    for p in fc.keyframe_points:p.interpolation='CONSTANT' if p.co.x in [s[1]for s in shots]else 'LINEAR'
sc.frame_set(1)
# Neutral soft key, a long strip reflection and a very restrained warm edge.
sc.objects['Key'].data.energy=784
sc.objects['Key'].data.color=(1,.942,.863)
sc.objects['Key'].data.size=6.1
sc.objects['Fill'].data.energy=427
sc.objects['Edge'].data.energy=909
sc.objects['Review • rim'].data.energy=149
sc.objects['Review • long white card'].data.energy=333
sc.objects['Review • low fill'].data.energy=159
sc.objects['Review • well bounce'].data.energy=145
sc.world.name='Studio • cool horizon'
nt=sc.world.node_tree
bg=nt.nodes['Background']
bg.inputs[0].default_value=(.329,.370,.431,1)
bg.inputs[1].default_value=.348
# Window colour is camera-only. Separate direction-dependent sky for reflections.
for n in nt.nodes:
    if n.type=='VALTORGB':
        n.name='Studio falloff'
        n.color_ramp.elements[0].color=(.155,.218,.291,1)
        n.color_ramp.elements[1].color=(.012,.023,.043,1)
env=next(n for n in nt.nodes if n.type=='TEX_COORD')
split=node(nt,'SeparateXYZ',-670,-195,'Sky elevation')
plug(nt,env.outputs['Normal'],split.inputs[0])
height=node(nt,'MapRange',-467,-213,'Horizon')
height.inputs['From Min'].default_value=-1.
height.inputs['From Max'].default_value=1.
plug(nt,split.outputs['Z'],height.inputs[0])
ramp=node(nt,'ValToRGB',-209,-240,'Clear sky and apron')
ramp.name='Reflection gradient'
ramp.color_ramp.elements[0].color=(.235,.371,.572,1)
ramp.color_ramp.elements[1].color=(.137,.152,.191,1)
for t,c in ((.343,(.608,.737,.885,1)),(.455,(1.30,1.392,1.48,1)),(.497,(.751,.8,.846,1)),(.553,(.116,.136,.162,1)),(.755,(.244,.253,.256,1))):
    e=ramp.color_ramp.elements.new(t);e.color=c
plug(nt,height.outputs[0],ramp.inputs[0]);plug(nt,ramp.outputs[0],bg.inputs[0])
# Node graph remains usable when the author opens the world editor.
for n in nt.nodes:
    if n.type=='TEX_COORD':n.location=(-1250,405)
    if n.type=='VECT_MATH':n.location=(-904,592)
    if n.name=='Studio falloff':n.location=(-645,577)
    if n.type=='BACKGROUND':n.location=(118,235 if n==bg else 517)
    if n.type=='LIGHT_PATH':n.location=(84,990)
    if n.type=='MIX_SHADER':n.location=(489,484)
    if n.type=='OUTPUT_WORLD':n.location=(760,488)
sc.view_settings.exposure=-.27
sc.cycles.samples=32
sc.cycles.max_bounces=6
sc.cycles.transparent_max_bounces=8
sc.cycles.adaptive_threshold=.041
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.filepath='//review/frame_'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.film_transparent=False
sc.render.use_motion_blur=False
sc.render.use_persistent_data=True
sc.render.fps=24
sc.frame_start=1;sc.frame_end=601
R['revision']=rev
R['source']=src.name
R['review']='Visual exterior  •  original game artwork  •  no runtime or systems data'
R['identity']=serial+'   /   example identity'
R['appearance']='Parked 1    Open 73    Lowered 241    Clean 337    Settle 601'
sc.frame_set(1)
for ob in sc.objects:ob.select_set(False)
bpy.context.view_layer.objects.active=R
t=bpy.data.texts['START HERE • Tejas Mk1']
t.clear()
t.write(f"""TEJAS Mk1       /       {serial}       /       {rev}

One aircraft. All eight original graphic sheets are packed. The number is a
fictional livery choice. No photos or videos are needed to open this file.

01    Tejas Mk1     /  root and 10 editable collections including controls
02    Studio        /  one cut camera, soft lighting and a render-only floor
03    Construction  /  the retained cockpit aperture cutter

Use the main timeline. Camera view follows the cuts. F12 renders one shot.

001    Parked               073    Canopy open
145    Roll and turn        217    Unloaded
241    Extended             289    Mid travel         337    Clean
349    Edges                398    Fin                446    Rear view
469    Reverse              565    Extended           601    Parked

Motion is an artist's proposal. Gear outlines, size and path are provisional.
Changing the serial requires updating both Fin and Covers. The paint layers
are local UVs. UV_Base and the object's Base sheet identify the editable
projection layouts. Curves use generated coordinates. Studio is separate.

This is an original visual model for review. No runtime bindings or export.
""")
# Frame only this new file. No application preferences and no live Blender.
for screen in bpy.data.screens:
    if screen.name!='Layout':continue
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.region_3d.view_location=(0,0,1.87)
        space.region_3d.view_distance=16.78
        space.region_3d.view_rotation=(-V((.78,-1,.309))).to_track_quat('-Z','Y')
        space.region_3d.view_perspective='PERSP'
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.shading.type='MATERIAL'
assert set(o.name for o in model())==oldobjects
assert not bpy.data.libraries and not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
assert len([o for o in sc.objects if o.type=='CAMERA'])==1
assert signature()==before
assignments={a.name[6:]:[m.name for m in a.data.materials] for a in model()}
out.mkdir(parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)
record=dict(source=src.name,source_sha256=psha,sha256=digest(save),revision=rev,serial=serial,door=serial[-2:],visible=len(oldobjects),unchanged_except_fin_strips=signature()==before,position_digest=before,images=[dict(name=im.name,size=list(im.size),packed=bool(im.packed_file),source_sha256=digest(tmp/'art'/(key+'.png'))) for key,im in images.items()],base_sheets=data['sheets'],actions=sorted(a.name for a in bpy.data.actions if a.users),note='Artist placements, visual material study only. Fitting both existing fin accents is the only intended mesh edit after P4-r10.')
(out/'study.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
(out/'materials.json').write_text(json.dumps(assignments,indent=1)+'\n')
assert digest(src)==psha
log('Saved',save,record['sha256'][:16])

