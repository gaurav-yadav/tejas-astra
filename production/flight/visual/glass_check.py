"""Unsaved control for a reflection in early_view camera A. Keep the
interior response at this one off-seat camera. No scene save.
"""
import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector, Euler

root=Path.cwd()
out=root/'production/evidence/mac-visual-r01'
saved=json.loads((out/'study.json').read_text())
folder=out/'detail/early'
model=Path(bpy.data.filepath)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.background and model==out/saved['file'] and sha(model)==saved['sha256']
s=bpy.context.scene
cam=s.camera
look=json.loads((folder/'v01/cameras.json').read_text())
assert look['sha256']==saved['sha256']
rec=look['cameras']['A.png']
assert sha(folder/'v01/A.png')==rec['sha256']
assert s.frame_current==rec['frame']==1 and s.view_settings.exposure==rec['exposure']
base=json.loads((out/'v01/day-pilot.json').read_text())['photos']['pilot-day.png']['recipe']
assert s.world.name==base['world']
s.world.node_tree.nodes['Background'].inputs[1].default_value=base['background']
bpy.data.collections['Review • Horizon and fill'].hide_render=False
s.objects['Studio • matte sweep'].hide_render=True
for name,power in base['lamps'].items():
    s.objects[name].data.energy=power
assert base['sun']==base['window']==0
r=s.render
r.resolution_x,r.resolution_y=rec['resolution']
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.use_persistent_data=True
r.use_motion_blur=r.film_transparent=False
s.cycles.samples=rec['samples']
s.cycles.use_denoising=True
s.cycles.seed=5
s.cycles.use_animated_seed=False
s.cycles.adaptive_threshold=.022
cam.data.type='PERSP'
cam.data.sensor_width=36
cam.data.sensor_fit='HORIZONTAL'
cam.data.lens=rec['lens_mm']
cam.data.shift_x,cam.data.shift_y=rec['shift']
assert cam.data.clip_start==rec['clip']
cam.location=Vector(rec['eye_root'])
cam.rotation_euler=(Vector((-1,0,0)).to_track_quat('-Z','Y').to_matrix()@Euler((0,0,0)).to_matrix()).to_euler()
bpy.context.view_layer.update()
assert [list(q)for q in cam.matrix_world]==rec['matrix']
mat=bpy.data.materials['M_TJ_Study_Optical']
nodes={n.label:n for n in mat.node_tree.nodes if n.label}
fall=nodes['Seated view only']
assert fall.interpolation_type=='SMOOTHSTEP' and fall.clamp
values={n:fall.inputs[n].default_value for n in ['From Min','From Max','To Min','To Max']}
assert values['To Min']==1 and values['To Max']==0
eye=Vector(nodes['Distance to study eye'].inputs[1].default_value)
distances={}
for name in ('SM_TJ_Canopy','SM_TJ_Screen'):
    pane=s.objects[name]
    assert mat in [m.material for m in pane.material_slots]
    length=(pane.matrix_world.inverted()@cam.matrix_world.translation-eye).length
    assert length>values['From Max']
    distances[name]=length
dest=folder/'control.png'
manifest=folder/'control.json'
assert not dest.exists() and not manifest.exists()
# Hold the distance multiplier at one while keeping the back-face criterion.
fall.inputs['To Max'].default_value=1
r.filepath=str(dest)
bpy.ops.render.render(write_still=True)
assert sha(model)==saved['sha256']
with manifest.open('x') as f:
    json.dump(dict(source=model.name,sha256=sha(model),script=sha(Path(__file__)),blender=bpy.app.version_string,
        recipe=rec,control_sha256=sha(dest),pane_distance_from_eye=distances,original_distance_fade=values,
        method='Disposable comparison only. Same pose, exposure, lighting and sample count as camera A. Set Seated view only / To Max to 1 in the temporary process, retaining the back-face check. No change saved to either aircraft. Reproduces the camera-specific contribution, not an optics or DCS test.'),f,indent=2)
    f.write('\n')
