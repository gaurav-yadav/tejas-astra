"""Render the study eye and blank display apertures into project scratch.
Offline Blender process only.   -- TAG WIDTH SAMPLES close forward
"""
import hashlib, json, re, sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

base = Path.cwd()
sys.path.insert(0, str(base/'production/flight/cockpit'))
import views

src = Path(bpy.data.filepath)
study = json.loads(src.with_name('study.json').read_text())
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert bpy.app.background and study['sha256'] == sha(src)
tag, width, spp, *looks = sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch('[a-z0-9-]+', tag)
out = base/'.research/mac-movement/instruments/plates'/tag
out.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
s.frame_set(1)
assert s.camera.name == 'Review • Eye'
cam = s.camera
views.LOOKS['close'] = (0,-35,51)
screens = ('left','centre','right')
for side in screens:
    mesh = s.objects['SM_TJ_In_Display_'+side]
    mat = mesh.material_slots[0].material
    t = mat.node_tree
    t.links.new(t.nodes.new('ShaderNodeHoldout').outputs[0],t.nodes['Material Output'].inputs[0])
    assert [tuple(loop.uv) for loop in mesh.data.uv_layers['Face'].data] == [(0,0),(1,0),(1,1),(0,1)]
s.objects['Studio • matte sweep'].animation_data_clear()
s.objects['Studio • matte sweep'].hide_render = True
s.world.node_tree.nodes['Background'].inputs[1].default_value = .348
r = s.render
r.resolution_x, r.resolution_y, r.resolution_percentage = int(width), int(width)*9//16, 100
r.image_settings.file_format, r.image_settings.color_mode = 'PNG','RGBA'
r.film_transparent = True
r.use_persistent_data = True
r.use_motion_blur = False
for k in dir(r):
    if k.startswith('use_stamp'):
        setattr(r,k,False)
s.cycles.samples = int(spp)
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.seed = 5
s.cycles.adaptive_threshold = .022


def corners(side):
    ob = s.objects['SM_TJ_In_Display_'+side]
    points = []
    for i in (3,2,1,0):
        p = world_to_camera_view(s,cam,ob.matrix_world @ ob.data.vertices[i].co)
        points.append([round(p.x,8),round(1-p.y,8)])
    return points


for view in looks:
    views.aim(cam,view)
    bpy.context.view_layer.update()
    points = {side: corners(side) for side in screens}
    data = dict(source=study['sha256'], study=study['revision'], yaw_pitch_hfov=views.LOOKS[view],
                view=view, resolution=[r.resolution_x,r.resolution_y], corners=points, samples=int(spp))
    print('REGISTRATION',view,points,flush=True)
    dest = out/(view+'.png')
    r.filepath = str(dest)
    bpy.ops.render.render(write_still=True)
    data['sha256'] = sha(dest)
    if view == 'forward':
        # The physical windows also look onto the world. Record that sky
        # separately so only the three display holes get an alpha channel.
        r.film_transparent = False
        r.use_border, r.border_min_y = True, .50
        sky = out/'sky.png'
        r.filepath = str(sky)
        bpy.ops.render.render(write_still=True)
        data['sky'] = sha(sky)
        r.film_transparent, r.use_border = True, False
    dest.with_suffix('.json').write_text(json.dumps(data,indent=2)+'\n')
assert sha(src) == study['sha256']
