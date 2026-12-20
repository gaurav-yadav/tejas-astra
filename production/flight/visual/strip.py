"""Isolate the two new panel roughness masks under a low strip light.
-- <tag or 'final'> <neutral or saved> <L R or both letters>
This is a paired diagnostic in a fresh process, never a saved edit.
"""
from pathlib import Path
import bpy,sys,hashlib,json
from mathutils import Vector
from math import atan2
root=Path.cwd()
source=Path(bpy.data.filepath)
out=root/'production/evidence/mac-visual-r01'
x=root/'.research/mac-visual-r01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record=json.loads((out/'study.json').read_text())
digest=sha(source)
assert bpy.app.background and source==out/record['file'] and digest==record['sha256']
tag,trial,sides=sys.argv[sys.argv.index('--')+1:]
assert tag.isalnum() and trial in ('neutral','saved')and sides in ('L','R','RL')
final=tag=='final'
folder=out/'detail/strip' if final else x/'frames'/tag/'strip'
folder.mkdir(exist_ok=True,parents=True)
log=folder/(trial+'.json')
assert not log.exists()
s=bpy.context.scene
assert s.frame_current==1
batch=dict(sha256=digest,source=source.name,blender=bpy.app.version_string,trial=trial,coefficients={},photos={})
for name in ('Airframe','Shoulders'):
    tree=bpy.data.materials['M_TJ_'+name].node_tree
    plus=tree.nodes['Principled BSDF'].inputs['Roughness'].links[0].from_node
    mask=plus.inputs[1].links[0].from_node
    assert plus.operation=='ADD' and mask.operation=='MULTIPLY_ADD'
    assert abs(mask.inputs[1].default_value-.25)<1e-7 and abs(mask.inputs[2].default_value+32/255)<1e-7
    if trial=='neutral':
        mask.inputs[1].default_value=0
        mask.inputs[2].default_value=0
    batch['coefficients'][name]=[mask.inputs[i].default_value for i in (1,2)]
eye=s.camera
assert eye.parent==s.objects['TJ • Root']
sweep=s.objects['Studio • matte sweep']
sweep.animation_data_clear()
sweep.location.z=0
bpy.data.collections['Review • Horizon and fill'].hide_render=True
s.world=bpy.data.worlds['Studio • cool horizon']
s.world.node_tree.nodes['Background'].inputs[1].default_value=.192
for o in s.objects:
    if o.type=='LIGHT':o.data.energy*=.21
# Long, narrow reflection along the lower panels, below the wing.
strip_data=bpy.data.lights.new('Inspection strip','AREA')
strip=bpy.data.objects.new('Inspection strip',strip_data)
s.collection.objects.link(strip)
strip.parent=eye.parent
strip_data.shape='RECTANGLE'
strip_data.size=6.30
strip_data.size_y=.206
strip_data.energy=226
r=s.render
r.resolution_x,r.resolution_y=(2208,778) if final else (1104,389)
r.resolution_percentage=100
r.use_persistent_data=True
r.use_motion_blur=False
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
s.cycles.use_denoising=True
s.cycles.samples=32 if final else 7
s.cycles.adaptive_threshold=.018 if final else .055
s.cycles.use_animated_seed=False
s.cycles.seed=5
for side in sides:
    sign=1. if side=='L' else -1.
    d=eye.data
    d.type='ORTHO'
    d.sensor_fit='HORIZONTAL'
    d.shift_x=d.shift_y=0.
    d.ortho_scale=6.14
    center=Vector((1.87,sign*.83,1.864))
    back=Vector((.163,sign,-.044)).normalized()
    eye.location=center+35*back
    eye.rotation_euler=(-back).to_track_quat('-Z','Y').to_euler()
    strip.location=(1.14,sign*4.29,.438)
    strip.rotation_euler=(Vector((1.8,sign*.85,1.73))-strip.location).to_track_quat('-Z','Y').to_euler()
    sweep.rotation_euler.z=atan2(back.x,-back.y)
    bpy.context.view_layer.update()
    dest=folder/('strip'+side+'-'+trial+'.png')
    assert not dest.exists()
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    recipe=dict(frame=s.frame_current,span=d.ortho_scale,shift=[d.shift_x,d.shift_y],type=d.type,
        resolution=[r.resolution_x,r.resolution_y],transform=[list(row)for row in eye.matrix_world],
        strip=[list(row)for row in strip.matrix_world],area=[strip_data.size,strip_data.size_y],
        lamps={o.name:o.data.energy for o in s.objects if o.type=='LIGHT'},exposure=s.view_settings.exposure,
        world=s.world.name,background=s.world.node_tree.nodes['Background'].inputs[1].default_value,
        samples=s.cycles.samples,look=s.view_settings.look)
    batch['photos'][dest.name]=dict(recipe=recipe,sha256=sha(dest))
    log.write_text(json.dumps(batch,indent=2,ensure_ascii=False)+'\n')
assert sha(source)==digest
