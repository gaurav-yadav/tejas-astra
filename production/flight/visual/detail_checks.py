"""Temporary repeat checks on a reopened file. Never save scene edits.
-- <preview tag or 'final'> <day or shade> <sills, aft or recess>
"""
import bpy,sys,json,hashlib
from mathutils import Vector
from math import atan2,tan,radians
from pathlib import Path

root=Path.cwd()
proof=root/'production/evidence/mac-visual-r01'
scratch=root/'.research/mac-visual-r01'
source=Path(bpy.data.filepath)
tag,light,subject=sys.argv[sys.argv.index('--')+1:]
assert tag.isalnum() and light in {'day','shade'} and subject in {'sills','recess','aft'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
record=json.loads((proof/'study.json').read_text())
before=source==root/record['direct_parent']
digest=sha(source)
assert bpy.app.background and digest==record['direct_parent_sha256' if before else 'sha256']
assert source==root/record['direct_parent'] or source==proof/record['file']
assert subject!='recess' or not before
final=tag=='final'
folder=(proof/'detail' if final else scratch/'frames'/tag)/('r04' if before else 'v01')
folder.mkdir(exist_ok=True,parents=True)
manifest=folder/(subject+'-'+light+'.json')
assert not manifest.exists()
rec=json.loads((proof/'v01'/(light+'-pilot.json')).read_text())['photos']
s=bpy.context.scene
assert s.frame_current==1
eye=s.camera
assert eye.parent==s.objects['TJ • Root']
stage=bpy.data.collections['Review • Horizon and fill']
sweep=s.objects['Studio • matte sweep']
sweep.animation_data_clear()
sweep.location.z=0
original_clip=eye.data.clip_start
def lamp(name,kind):
 l=bpy.data.lights.new(name,kind)
 o=bpy.data.objects.new(name,l)
 s.collection.objects.link(o)
 return o
sun=lamp('Detail light','SUN')
bounce=lamp('Return from sky','AREA')
bounce.parent=eye.parent
bounce.data.shape='RECTANGLE'
bounce.data.size,bounce.data.size_y=.89,.22
bounce.data.color=(1,.975,.93)
sun.data.color=(1,.951,.871)
r=s.render
r.resolution_percentage=100
r.use_persistent_data=True
r.use_motion_blur=False
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
s.cycles.use_denoising=True
s.cycles.use_animated_seed=False
s.cycles.seed=5
exposure=s.view_settings.exposure
batch=dict(sha256=digest,source=source.name,blender=bpy.app.version_string,subject=subject,photographs={})

def lighting(label, inside, sign):
 cfg=rec[label+'-'+light+'.png']['recipe']
 assert exposure==cfg['exposure']
 stage.hide_render=not inside
 sweep.hide_render=inside
 s.world=bpy.data.worlds[cfg['world']]
 s.world.node_tree.nodes['Background'].inputs[1].default_value=cfg['background']
 for name,val in cfg['lamps'].items():
  s.objects[name].data.energy=val
 if not inside:
  s.objects['Key'].data.color=(1,.975,.942)
  grad=s.world.node_tree.nodes['Studio falloff'].color_ramp
  grad.elements[0].color,grad.elements[1].color=(((.50,.625,.76,1),(.123,.225,.34,1)) if light=='day'
        else ((.196,.259,.32,1),(.064,.098,.138,1)))
 sun.data.energy=cfg['sun']
 sun.rotation_euler=cfg['sun_direction']
 sun.data.angle=cfg['sun_angle']
 bounce.data.energy=cfg['window']*2.2
 bounce.location=(2.858,sign*.12,2.756)
 bounce.rotation_euler=(Vector((2.858,sign*.39,2.387))-bounce.location).to_track_quat('-Z','Y').to_euler()
 return cfg

if subject=='recess':
 # A render-only observation. Keep the face and the seven positions unchanged.
 trim=bpy.data.materials['M_TJ_V01_PaintedCaps']
 changes={}
 for part,strength in [('MainOuterRecess',.61),('MainInset',.80)]:
  m=trim.copy()
  m.name='Test '+part
  b=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
  b.default_value=(*(v*strength for v in b.default_value[:3]),1)
  changes[part]=strength
  for side in 'LR':
   slot=s.objects['SM_TJ_'+part+'_'+side].material_slots[0]
   assert slot.material==trim and slot.link=='OBJECT'
   slot.material=m
 batch['unsaved_colour_multipliers']=changes
 names=['recessL','recessR']
elif subject=='aft':
 names=['aftR','aftL']
else:
 names=['insideR','insideL','railR','railL']
for key in names:
 side=key[-1];sign=1 if side=='L' else -1
 inside=key.startswith('inside') or subject=='aft'
 ref='main'+side if subject=='recess' else ('bezel' if inside else 'shoulder'+side)
 cfg=lighting(ref,inside,sign)
 d=eye.data
 d.type='ORTHO'
 d.sensor_fit='HORIZONTAL'
 d.shift_x=d.shift_y=0
 d.clip_start=original_clip
 if subject=='recess':
  w,h=cfg['resolution'];d.ortho_scale=cfg['span']
  vec=Vector((.711,sign,.105)).normalized()
  eye.location=Vector((-1.433,sign*1.25,.742))+vec*35
  eye.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
 else:
  if subject=='aft':
   # Actual unsectioned view looking aft from the side of the headrest.
   # Original near clip, seat and trim retained. This is an inspection lens.
   eye.location=(2.574,sign*.172,2.635)
   target=Vector((2.295,sign*.368,2.447))
   vec=eye.location-target
   w,h=1440,864
   d.type='PERSP'
   d.sensor_width=36
   d.lens=18/tan(radians(52)*.5)
  elif inside:
   # Orthographic section. Keep the seat for shadow and reflection.
   target=Vector((2.858,sign*.395,2.397))
   vec=Vector((0.,-sign,.36))
   w,h=1824,520
   d.ortho_scale=1.576
   eye.location=target+vec*.395
   d.clip_start=.302
  else:
   target=Vector((3.445,sign*.27,2.384))
   vec=Vector((0.,sign,.086))
   w,h=2016,558
   d.ortho_scale=2.94
   eye.location=target+vec.normalized()*35
  eye.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
 sweep.rotation_euler.z=atan2(vec.x,-vec.y)
 r.resolution_x=w if final else round(w*.52)
 r.resolution_y=h if final else round(h*.52)
 s.cycles.samples=cfg['samples'] if final else 6
 s.cycles.adaptive_threshold=.022 if final else .055
 bpy.context.view_layer.update()
 transform=[list(v)for v in eye.matrix_world]
 if subject=='recess':
  assert transform==cfg['transform']
 path=folder/(key+'-'+light+'.png')
 assert not path.exists()
 r.filepath=str(path)
 bpy.ops.render.render(write_still=True)
 batch['photographs'][path.name]=dict(sha256=sha(path),recipe=dict(
    transform=transform,span=d.ortho_scale,clip_start=d.clip_start,section=inside,
    resolution=[r.resolution_x,r.resolution_y],exposure=exposure,light=light,
    reference_lamps=ref+'-'+light+'.png',world=s.world.name,
    bounce=bounce.data.energy,bounce_transform=[list(row) for row in bounce.matrix_world],
    sun=sun.data.energy,sun_direction=list(sun.rotation_euler),sun_angle=sun.data.angle,
    shift=[d.shift_x,d.shift_y],background=s.world.node_tree.nodes['Background'].inputs[1].default_value,
    lamps={k:s.objects[k].data.energy for k in cfg['lamps']},frame=1,samples=s.cycles.samples))
 if subject=='aft':
  batch['photographs'][path.name]['recipe'].update(section=False,span=None,lens_mm=d.lens,type=d.type)
 print('DETAIL',path.name,flush=True)
 manifest.write_text(json.dumps(batch,indent=2)+'\n')
assert sha(source)==digest
