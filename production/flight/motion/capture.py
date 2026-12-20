"""Offline visual review camera. Only the loaded process is staged.
    -- tag width samples lens:frame,frame lens:start-end ...
Ranges include both endpoints. Optional + for the tank pair and ! for raking light.
The output folder is always under the current study's project scratch directory.
"""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import bpy
from mathutils import Vector

ROOT = Path.cwd()
source = Path(bpy.data.filepath)
info = json.loads(source.with_name('study.json').read_text())
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert bpy.app.background and sha(source) == info['sha256']
tag, width, samples, *jobs = sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'[a-z0-9-]+',tag) and jobs
width = int(width)
assert width%32 == 0
out = ROOT/'.research'/info['revision']/'shots'/tag
out.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
root = s.objects['TJ • Root']
assert s.frame_current == 1 and s.camera.name == 'Review • Eye'
cabin = s.camera
sys.path.insert(0,str(ROOT/'production/flight/cockpit'))
import views
r = s.render
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.resolution_percentage = 100
r.resolution_x, r.resolution_y = width, width*9//16
r.film_transparent = False
r.use_motion_blur = False
r.use_persistent_data = True
for k in dir(r):
    if k.startswith('use_stamp'):
        setattr(r,k,False)
s.cycles.samples = int(samples)
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.seed = 5
s.cycles.adaptive_threshold = .023
haze = s.world
studio = bpy.data.worlds['Studio • cool horizon']
stage = bpy.data.collections['Review • Horizon and fill']
sweep = s.objects['Studio • matte sweep']
sweep.animation_data_clear()
sweep.hide_render = True
tanks = bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
cam = bpy.data.objects.new('Take',bpy.data.cameras.new('Take'))
s.collection.objects.link(cam)
cam.parent = root
cam.data.clip_start, cam.data.clip_end = .005, 180
lights = {o.name:(o.data.energy,tuple(o.data.color)) for o in s.objects if o.type == 'LIGHT'}
sun = bpy.data.objects.new('Warm key',bpy.data.lights.new('Warm key','SUN'))
s.collection.objects.link(sun)
sun.rotation_euler = Vector((-.65,.84,-1.02)).to_track_quat('-Z','Y').to_euler()
sun.data.angle, sun.data.color = math.radians(4), (1.,.951,.871)


def light(inside,raking):
    for n, (power, rgb) in lights.items():
        s.objects[n].data.energy = power
        s.objects[n].data.color = rgb
    stage.hide_render = not inside
    s.world = haze if inside else studio
    sun.data.energy = 0 if inside or raking else 1.54
    if inside:
        return
    s.objects['Key'].data.color = (1, .975, .942)
    s.objects['Key'].data.energy = 180 if raking else 907
    s.objects['Fill'].data.energy = 421
    if raking:
        s.objects['Review • long white card'].data.energy = 1880
        s.objects['Review • rim'].data.energy = 570
    nodes = studio.node_tree.nodes
    nodes['Background'].inputs[1].default_value = .225 if raking else .46
    grad = nodes['Studio falloff'].color_ramp.elements
    grad[0].color,grad[1].color = (((.196,.259,.32,1),(.064,.098,.138,1)) if raking
                                    else ((.50,.625,.76,1),(.123,.225,.34,1)))


# Back vector from target, focus in aircraft space, horizontal span.
lenses = dict(
    axis=((-1,0,.113),(-4.92,0,2.405),3.74),
    roof=((-1,0,1.387),(-4.66,0,2.48),3.954),
    stern=((-1,0,.30),(-4.2,0,2.30),10.7),
    front=((1,0,.035),(0,0,2.22),10.6),
    head=((1,0,.045),(3.64,0,2.78),3.70),
    wheel=((.99,0,-.42),(3.04,0,1.24),2.76),
    belly=((0,0,-1),(.56,0,1.37),14.98))
for side, sign in [('L',1),('R',-1)]:
    table = dict(
        plate=((.069,sign,.457),(-4.67,sign*.586,2.44),1.77),
        late=((-1,sign*.767,.339),(-4.71,sign*.62,2.44),2.16),
        broad=((.243,sign,.07),(-4.811,sign*.564,2.418),3.692),
        tail=((-1,sign*.589,.267),(-4.65,0,2.71),5.8),
        approach=((-1,sign*.596,.215),(-.426,sign*.115,2.043),12.118),
        side=((0,sign,0),(-.1,0,2.18),14.642),
        landing=((-.18,sign,.08),(-.1,0,2.13),14.63),
        glass=((.121,sign,.086),(3.67,0,2.77),4.29),
        hinge=((-1,sign*.8,.46),(3.57,0,2.80),3.793),
        forward=((1,sign*.43,.063),(3.63,0,2.81),3.88),
        tyre=((.22,sign,-.37),(-.88,sign*1.23,1.04),3.57))
    lenses.update({k+side:v for k,v in table.items()})


def capture(view, frame):
    name = view.replace('+','Pair').replace('!','Rake')
    dest = out/f'{name}-{frame:04d}.png'
    if dest.exists() and dest.with_suffix('.json').exists():
        assert sha(dest) == json.loads(dest.with_suffix('.json').read_text())['image']
        return
    key = view.rstrip('+!')
    tanks.exclude = '+' not in view
    s.frame_set(frame)
    inside = key in views.LOOKS
    light(inside, '!' in view)
    if inside:
        s.camera = cabin
        views.aim(cabin,key)
    else:
        s.camera = cam
        back, focus, span = lenses[key]
        normal = Vector(back).normalized()
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = span
        cam.rotation_euler = normal.to_track_quat('Z','Y').to_euler()
        cam.location = Vector(focus) + normal * 35
    bpy.context.view_layer.update()
    r.filepath = str(dest)
    bpy.ops.render.render(write_still=True)
    pose = dict(lens=key, frame=frame, world=s.world.name, size=[r.resolution_x,r.resolution_y],
                light='rake' if '!' in view else 'day', tanks='+' in view, samples=int(samples),
                transform=[list(row) for row in root.matrix_world.inverted() @ s.camera.matrix_world],
                projection=s.camera.data.type, span=s.camera.data.ortho_scale if not inside else None,
                source=info['sha256'], image=sha(dest), capture=sha(__file__))
    dest.with_suffix('.json').write_text(json.dumps(pose,indent=1)+'\n')


for job in jobs:
    view, frames = job.split(':')
    for word in frames.split(','):
        nums = [int(x) for x in word.split('-')]
        for f in range(nums[0],nums[-1]+1):
            assert 1 <= f <= s.frame_end
            capture(view,f)
assert sha(source) == info['sha256']
