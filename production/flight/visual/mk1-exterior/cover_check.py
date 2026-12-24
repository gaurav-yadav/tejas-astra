"""Diagnostic views of the main door edge, outside the solid body.
Run from a fresh background save, with -- series pixels samples L310h R310h ...
L310h = left at scene frame 310.5. Suffix w widens the view.
"""
import bpy,hashlib,json,re,sys,time,math
from mathutils import Vector, Matrix
from pathlib import Path
file=Path(__file__).resolve()
folder=file.parents[4]/'.research/mk1-exterior'
model=Path(bpy.data.filepath).resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=sha(model)
assert bpy.app.background and model.parent==folder/'models'
series,width,samples,*shots=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch('[a-zA-Z0-9_-]+',series)
out=folder/'proofs'/series
out.mkdir(exist_ok=True)
scene=bpy.context.scene
assert scene.frame_current==1 and scene.frame_end==673
root=scene.objects["TJ • Root"]
layer=bpy.context.view_layer
r=scene.render
r.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=int(samples)
scene.cycles.seed=49
scene.cycles.use_animated_seed=False
scene.cycles.use_adaptive_sampling=False
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.cycles.transparent_max_bounces=20
scene.cycles.diffuse_bounces=1
r.resolution_percentage=100
r.resolution_x=int(width)
r.resolution_y=round(int(width)/1.58)
r.pixel_aspect_x=r.pixel_aspect_y=1
r.use_persistent_data=True
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.film_transparent=r.use_stamp=r.use_motion_blur=False
world=bpy.data.worlds.new('Clearance backdrop')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.096,.130,.181,1.)
scene.world=world

def tint(name,colour,ratio=1):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*colour,1)
    bs.inputs['Roughness'].default_value=.54
    # A section exposes back faces. Keep their identity in shadow.
    bs.inputs['Emission Color'].default_value=(*colour,1)
    bs.inputs['Emission Strength'].default_value=.81
    if ratio<1:
        mix=nodes.new('ShaderNodeMixShader')
        link=mat.node_tree.links.new
        mix.inputs[0].default_value=ratio
        link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
        link(bs.outputs[0],mix.inputs[2])
        link(mix.outputs[0],nodes['Material Output'].inputs[0])
    return mat

palette={
    'V4_MainTie': tint('Outer cheek',(.054,.63,.501)),
    'V4_MainLine': tint('Outer arc',(.72,.80,.86)),
    'V1_Joint': tint('Original link',(.11,.28,.45)),
    'MainLeafEdge': tint('Secondary cover edge',(.99,.208,.039)),
    'MainLeafInset': tint('Moving inset',(.793,.40,.086),.72),
    'MainLeaf': tint('Secondary cover',(.98,.64,.232),.113),
    'Cuff': tint('Post',(.135,.179,.25),.49),
    'MainHubLip': tint('Cap',(.128,.182,.244),.49),
}
groups={key:[]for key in "LR"}
for ob in scene.objects:
    if ob.type not in {'MESH','CURVE','SURFACE','FONT','LIGHT'}: continue
    name=ob.name
    if name.startswith('SM_TJ_') and name[-1] in groups and name[6:-2] in palette:
        assert not ob.hide_render
        for slot in ob.material_slots:
            slot.link='OBJECT'
            slot.material=palette[name[6:-2]]
        groups[name[-1]].append(ob)
    else:
        ob.hide_render=True
assert len(groups['L'])==len(groups['R'])>=4
def add(name,data):
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.parent=root
    return ob
cam=add('Cover review',bpy.data.cameras.new('Cover review'))
cam.data.type='ORTHO'
cam.data.clip_start=.005
cam.data.clip_end=50
scene.camera=cam
def face(target,n):
    n=Vector(n).normalized()
    x=Vector((0,0,1)).cross(n).normalized()
    return Matrix.Translation(Vector(target)+n*2.7)@Matrix((x,n.cross(x),n)).transposed().to_4x4()
suns=[]
for name,energy in [('Key',4.4),('Bounce',2.23)]:
    ob=add(name,bpy.data.lights.new(name,'SUN'))
    ob.data.energy=energy
    ob.data.angle=math.radians(21.)
    suns.append(ob)
for tag in shots:
    start=time.monotonic()
    side,f,half,wide=re.fullmatch('([LR])([0-9]+)(h?)(w?)',tag).groups()
    frame=int(f)+(.5 if half else 0)
    scene.frame_set(int(f),subframe=frame%1)
    sg=1 if side=='L' else -1
    for k,parts in groups.items():
        for ob in parts: ob.hide_render=(k!=side)
    # A narrow orthographic slice across the old contact. This clips
    # the camera rays only. No geometry is cut or backfilled.
    v=(0,sg,0)
    focus=(-1.472,sg*.646,1.515)
    span=.323
    cam.data.clip_start=2.692
    cam.data.clip_end=2.708
    if wide:
        cam.data.clip_start=.005
        cam.data.clip_end=50
        v=(.54,-sg*.61,.43)
        focus=(-1.661,sg*.711,1.469)
        span=1.374
    cam.matrix_basis=face(focus,v)
    cam.data.ortho_scale=span
    for light,d in zip(suns,[(.74,sg,.86),(-.48,sg*.51,-.93)]):
        light.matrix_basis=face((0,0,0),d)
    layer.update()
    p=out/('section'+tag+'.png')
    assert not p.exists() and not p.with_suffix('.json').exists()
    r.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    data=dict(shot='section'+tag,model=model.relative_to(folder).as_posix(),source=digest,frame=frame,
              paired=False,pose=[list(row) for row in cam.matrix_basis],span=span,lens='orthographic',
              pixels=[r.resolution_x,r.resolution_y],samples=int(samples),eye=v,
              key=suns[0].data.energy,fill=suns[1].data.energy,clips=[cam.data.clip_start,cam.data.clip_end],
              sun=[list(row) for row in suns[0].matrix_basis],apron=False,script=sha(file),
              blender=bpy.app.version_string,image=sha(p),seconds=round(time.monotonic()-start,3),
              diagnostic='Isolated link, cuff and second door. Turquoise cheek, light cable, blue link, orange edge, gold inset, translucent cover. Other parts omitted.')
    p.with_suffix('.json').write_text(json.dumps(data,indent=1)+'\n')
    print('SECTION',tag,data['seconds'],flush=True)
assert sha(model)==digest
