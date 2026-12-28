"""Generate matched Cycles views of isolated V80 control poses. Never save a scene."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rig import Rig
from views import frame

VIEWS = {
    'trailing': ('Trailing edges', 'neutral pitchUp pitchDown rollLeft rollRight combined'),
    'tail': ('Tail', 'neutral yawLeft yawRight'),
    'exterior': ('Exterior', 'neutral combined gear100'),
    'underside': ('Underside', 'gear0 gear25 gear50 gear75 gear100'),
    'nose': ('Nose wheels', 'neutral steerLeft steerRight light'),
    'canopy': ('Canopy', 'canopy0 canopy25 canopy50 canopy75 canopy100'),
    'main': ('Main wheels', 'gear0 gear25 gear50 gear75 gear100'),
    'bay': ('Nose bay', 'gear0 gear25 gear50 gear75 gear100'),
    'hinge': ('Canopy hinge', 'canopy0 canopy25 canopy50 canopy75 canopy100'),
    'brakes': ('Air brakes', 'airbrake0 airbrake25 airbrake50 airbrake75 airbrake100')
}
src, dest, width, samples, *jobs = sys.argv[sys.argv.index('--')+1:]
out = Path(dest)
out.mkdir(exist_ok=True, parents=True)
poses = {row['name']:row['state'] for row in json.loads(Path(src).read_bytes())['poses']}
rig = Rig()
s = rig.scene
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.cycles.samples = int(samples)
s.cycles.use_denoising = True
s.cycles.max_bounces = 5
# Build each inspection frame independently. A long cached sweep showed
# a black port sill through frame 053 that disappeared for the return.
s.render.use_persistent_data = False
s.render.use_motion_blur = False
s.render.resolution_percentage = 100
s.render.resolution_x = int(width)
s.render.resolution_y = int(width)*9//16
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 96
s.render.film_transparent = False
s.render.use_compositing = False
s.render.use_sequencer = False
s.view_settings.exposure += .35
for m in s.timeline_markers:
    m.camera = None
bpy.data.objects['Studio • matte sweep'].hide_render = True
camera = bpy.data.objects.new('Live review', bpy.data.cameras.new('Live review'))
s.collection.objects.link(camera)
s.camera = camera
camera.data.type = 'ORTHO'
camera.data.clip_end = 200
fill = bpy.data.objects.new('Preview fill', bpy.data.lights.new('Preview fill', 'SUN'))
s.collection.objects.link(fill)
fill.data.energy = 2.1
fill.data.angle = .5
if "scrub" in jobs:
    # True return timings for the brakes differ, so sample both directions.
    for code in ("trailing","main","bay","canopy","brakes"):
        VIEWS[code] = (VIEWS[code][0], " ".join(list(poses)))
for code, (view, names) in VIEWS.items():
    focus, rotation, size = frame(view)
    camera.location = focus + rotation @ Vector((0,0,26))
    camera.rotation_euler = rotation.to_euler()
    camera.data.ortho_scale = size
    fill.rotation_euler = (rotation @ Vector((-.35,.5,1))).to_track_quat('Z','Y').to_euler()
    for name in names.split():
        key = code+'-'+name
        if jobs and key not in jobs and code not in jobs:
            continue
        rig.apply(poses[name])
        s.render.filepath = str((out/(key+'.jpg')).resolve())
        bpy.ops.render.render(write_still=True)
        print('Captured', key, flush=True)
