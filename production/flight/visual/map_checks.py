"""Map a texel-centre classification back onto the reopened, evaluated study.
Blender background only. -- <tag or final> <sheen or ink>. No .blend writes.
"""
from pathlib import Path
import hashlib, json, sys
import bpy
import numpy as np
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import uv_review as uv

tag,mode=sys.argv[sys.argv.index('--')+1:]
assert tag.isalnum() and mode in ('sheen','ink')
final=tag=='final'
proof=uv.src.parent
folder=proof/'detail'/'maps' if final else uv.root/'.research/mac-visual-r01/frames'/tag/'maps'
folder.mkdir(parents=True,exist_ok=True)
log=folder/(mode+'.json')
assert not log.exists()
scene=bpy.context.scene
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
data=dict(source=uv.src.name,sha256=uv.digest,blender=bpy.app.version_string,
    method='Frame 1, evaluated triangles. Same texel-centre rule as uv.json. Closest false-colour lookup on each camera ray. A projected texel shared by different faces need not be visible on both. Original render uses linear filtering.',
    mode=mode,files={p.name:sha(p) for p in (Path(__file__),Path(uv.__file__))},
    sheets={},photos={})
rec={}
for path in (proof/'v01').glob('*.json'):
    batch=json.loads(path.read_text())
    assert batch['sha256']==uv.digest
    for name,shot in batch['photos'].items():
        rec[name]=shot

def distance_to_stack(ink,many):
    """Exact pixel-centre Chebyshev distance via clipped, non-wrapping squares."""
    y,x=np.nonzero(many)
    h,w=ink.shape
    if not len(x) or not ink.any(): return None
    # Signed sums avoid wrapping at a corner or a negative intermediate value.
    sums=np.zeros((h+1,w+1),np.int32)
    sums[1:,1:]=ink.cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32)
    def count(d):
        x0=np.maximum(0,x-d);y0=np.maximum(0,y-d)
        x1=np.minimum(w,x+d+1);y1=np.minimum(h,y+d+1)
        n=sums[y1,x1]+sums[y0,x0]-sums[y0,x1]-sums[y1,x0]
        return int(np.count_nonzero(n))
    lo,hi=-1,max(h,w)
    while hi-lo>1:
        mid=(lo+hi)//2
        if count(mid):hi=mid
        else:lo=mid
    return dict(closest_centre_radius=hi,unit='native texel steps, max(|dx|,|dy|)',
        method='All non-neutral samples including unmapped ones. Count multiple-coverage centres within each square radius. Image edges clipped, no wrapping.',
        reached_by_radius={str(d):count(d) for d in (0,1,2,4,8,16)})

def linear(code):
    return tuple((x/255/12.92 if x<11 else ((x/255+.055)/1.055)**2.4) for x in bytes.fromhex(code))+(1.,)
classes=['5d7082','fbb75c','40efd7','ff3189'] if mode=='sheen' else ['5d7082','384958','d2e2ed','bf8bff']
data['legend_sRGB']={name:'#'+v for name,v in zip(('neutral','neutral shared','active','active shared'),classes)}
def projected(key):
    report,hits,ink=uv.inspect(key,evaluated=True,diagnostic=True)
    layer='UV_'+key.removesuffix(' sheen')
    w,h=report['probe_size']
    if mode=='sheen':
        report['distance']=distance_to_stack(ink,hits>1)
        report['materials_receiving_mask']=[]
        report['materials_without_mask']=[]
        # Verify the saved shader, not just UV layer presence.
        image=bpy.data.images['TJ • '+key]
        for part in report['objects']:
            obj=scene.objects['SM_TJ_'+part]
            assert len(obj.material_slots)==1
            mat=obj.material_slots[0].material
            tree=mat.node_tree
            tex=[n for n in tree.nodes if n.type=='TEX_IMAGE' and n.image==image]
            bucket='materials_receiving_mask' if tex else 'materials_without_mask'
            report[bucket].append([part,mat.name])
            if tex:
                assert tex[0].inputs[0].links[0].from_node.uv_map==layer
                assert (tex[0].interpolation,tex[0].extension)==('Linear','EXTEND')
                plus=tree.nodes['Principled BSDF'].inputs['Roughness'].links[0].from_node
                delta=plus.inputs[1].links[0].from_node
                assert plus.operation=='ADD' and delta.operation=='MULTIPLY_ADD'
                assert delta.inputs[0].links[0].from_node==tex[0]
                assert abs(delta.inputs[1].default_value-.25)<1e-6
                assert abs(delta.inputs[2].default_value+32/255)<1e-6
            else:
                assert part in ('Lip_L','Lip_R')
    data['sheets'][key]=report
    # Grey also covers parked coordinates. For the inherited art, show
    # both kinds of ink. Parked UVs should never map to a coloured corner.
    codes=np.uint8(hits>1)+2*np.uint8(ink & (hits>0))
    code_img=bpy.data.images.new('Inspection '+key,width=w,height=h,alpha=False)
    code_img.colorspace_settings.name='Non-Color'
    rgba=np.asarray([linear(x)for x in classes],dtype=np.float32)[codes]
    rgba[0,0]=linear(classes[0])
    code_img.pixels.foreach_set(rgba.ravel())
    code_img.update()
    return code_img,layer

sheets=['Fuselage sheen','Cheeks sheen'] if mode=='sheen' else ['Fuselage','Cheeks','Deck']
masks={name:projected(name) for name in sheets}
def override(mat,key):
    nt=bpy.data.materials['M_TJ_'+mat].node_tree
    output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    link=nt.links.new
    code,layer=masks[key]
    source=nt.nodes.new('ShaderNodeUVMap')
    source.uv_map=layer
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=code
    tex.extension='EXTEND'
    tex.interpolation='Closest'
    link(source.outputs[0],tex.inputs[0])
    emission=nt.nodes.new('ShaderNodeEmission')
    link(tex.outputs[0],emission.inputs[0])
    link(emission.outputs[0],output.inputs['Surface'])

if mode=='sheen':
    override('Airframe','Fuselage sheen')
    override('Shoulders','Cheeks sheen')
    data['exclusions']='Lips counted in collision test. No sheen mask is connected to IntakeLip, so the lips appear as grey context. Wing, radome and other context are outside these two texture layers.'
    views=['cheekR-rake','cheekL-rake','wholeR-day','wholeL-day','v08-rake','top-day','shoulderR-day','shoulderL-day']
else:
    override('Airframe','Fuselage')
    override('Shoulders','Cheeks')
    override('IntakeLip','Cheeks')
    views=['wholeR-day','wholeL-day','top-day']
    data['exclusions']='Original decal alpha greater than .01. Fuselage and Cheeks in both quarters. Deck replaces Fuselage in the upper view. Shows layer coordinates, not final stacked opacity.'
if not final:
    views=views[:1]+views[2:3]
# A matte context keeps the comparison readable without colouring unrelated
# surfaces. Treat those parts as opaque silhouettes in this diagnostic.
def context_clay():
    m=bpy.data.materials.new('Inspection • matte context')
    if not m.node_tree:m.use_nodes=True
    tree=m.node_tree
    link=tree.links.new
    add=tree.nodes.new
    normal=add('ShaderNodeNewGeometry')
    transform=add('ShaderNodeVectorTransform')
    transform.vector_type='NORMAL'
    transform.convert_from='WORLD'
    transform.convert_to='CAMERA'
    link(normal.outputs['Normal'],transform.inputs[0])
    dot=add('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(-.48,.64,.6)
    link(transform.outputs[0],dot.inputs[0])
    gain=add('ShaderNodeMath')
    gain.operation='MULTIPLY_ADD'
    gain.inputs[1].default_value=.44
    gain.inputs[2].default_value=.54
    link(dot.outputs['Value'],gain.inputs[0])
    emit=add('ShaderNodeEmission')
    emit.inputs[0].default_value=linear('93a4af')
    link(gain.outputs[0],emit.inputs[1])
    link(emit.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    kept={'M_TJ_Airframe','M_TJ_Shoulders'}
    if mode=='ink':kept.add('M_TJ_IntakeLip')
    for o in scene.objects:
        if not o.name.startswith('SM_TJ_'):continue
        for slot in o.material_slots:
            if slot.material and slot.material.name in kept:continue
            slot.link='OBJECT'
            slot.material=m
context_clay()
data['context']='Outside the inspected materials, opaque grey normal shading for context. Transparency, paint, highlights and other decals are omitted.'
stage=bpy.data.collections['Review • Horizon and fill']
stage.hide_render=True
sweep=scene.objects['Studio • matte sweep']
sweep.animation_data_clear()
sweep.hide_render=True
scene.world=bpy.data.worlds.new('Inspection • dark ground')
scene.world.color=linear('0f1e2a')[:3]
if scene.world.node_tree:
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=linear('0f1e2a')
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=1.0
for o in scene.objects:
    if o.type=='LIGHT':o.data.energy*=.35
# Standard keeps flat mask hues intact. Neighbouring surfaces use a matte inspection shader.
# These are diagnostics, never actual paint views.
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.view_settings.exposure=0.
scene.view_settings.gamma=1.
r=scene.render
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.resolution_percentage=100
r.film_transparent=False
r.use_persistent_data=True
r.use_motion_blur=False
r.dither_intensity=0
scene.cycles.use_denoising=False
scene.cycles.use_animated_seed=False
scene.cycles.seed=5
scene.cycles.samples=6 if final else 2
eye=scene.camera
for name in views:
    shot=rec[name+'.png']
    cfg=shot['recipe']
    if mode=='ink' and name=='top-day':
        override('Airframe','Deck')
    assert cfg['type']=='ORTHO' and cfg['shift']==[0,0]
    scene.frame_set(cfg['frame'])
    eye.data.type='ORTHO'
    eye.data.sensor_fit='HORIZONTAL'
    eye.data.ortho_scale=cfg['span']
    eye.data.shift_x=eye.data.shift_y=0
    eye.matrix_world=Matrix(cfg['transform'])
    bpy.context.view_layer.update()
    diff=max(abs(a-b)for f,g in zip(eye.matrix_world,cfg['transform'])for a,b in zip(f,g))
    assert diff<1e-5
    r.resolution_x,r.resolution_y=[int(round(d*(1 if final else .45))) for d in cfg['resolution']]
    dest=folder/(name+'-'+mode+'.png')
    assert not dest.exists()
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    data['photos'][dest.name]=dict(sha256=sha(dest),compared_to=name+'.png',compared_sha256=shot['sha256'],
        max_camera_matrix_delta=diff,frame=cfg['frame'],width=r.resolution_x,height=r.resolution_y,span=eye.data.ortho_scale)
    print('CLASSIFIED',dest.name,'matrix error',diff,flush=True)
    log.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
assert sha(uv.src)==uv.digest
