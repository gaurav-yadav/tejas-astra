"""Matched underside artwork views and equal-travel checks on a separate copy."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'live3d'))
from rig import Rig, REST, V80
rig = Rig()
s = rig.scene
out = rig.path.parent/'doors'
out.mkdir(exist_ok=True)
s.render.engine = 'CYCLES'
s.cycles.device = 'CPU'
s.cycles.samples = 5
s.cycles.max_bounces = 4
s.cycles.use_denoising = True
s.render.use_persistent_data = True
s.render.threads_mode = 'FIXED'
s.render.threads = 5
s.render.use_motion_blur = s.render.use_compositing = s.render.use_sequencer = False
s.render.resolution_percentage = 100
s.render.resolution_x, s.render.resolution_y = 880, 560
s.render.image_settings.file_format = 'JPEG'
s.render.image_settings.quality = 94
s.render.film_transparent = False
s.view_settings.exposure += .35
for marker in s.timeline_markers:
    marker.camera = None
camera = bpy.data.objects.new('Door study',bpy.data.cameras.new('Door study'))
s.collection.objects.link(camera)
s.camera = camera
camera.data.type = 'ORTHO'
camera.data.clip_end = 200
fill = bpy.data.objects.new('Door fill',bpy.data.lights.new('Door fill','SUN'))
s.collection.objects.link(fill)
fill.data.energy, fill.data.angle = 2.1,.36

def sample(i):
    rig.apply({**REST,'gearTravel':i/400})
    digest = sha256()
    values = {}
    for side in 'LR':
        pairs = []
        for name,offset in [('Door',0),('Leaf',22)]:
            obj = bpy.data.objects['SM_TJ_Main'+name+'_'+side]
            assert len(obj.data.vertices)==690
            pairs.append([obj.matrix_world @ obj.data.vertices[j*23+offset].co for j in range(15)])
        for name in ('Door','DoorInset','DoorEdge','Leaf','LeafInset','LeafEdge'):
            obj = bpy.data.objects['SM_TJ_Main'+name+'_'+side]
            for row in obj.matrix_world:
                digest.update(str(tuple(row)).encode("ascii"))
        # Relative visual comparison only. Corresponding mesh-row endpoints
        # are not necessarily the nearest points of the evaluated surfaces.
        values[side] = round(max((u-v).length for u,v in zip(*pairs)),7)
    return dict(travel=i/400, matrix=digest.hexdigest(), pairedEndpoints=values)

sweep = [sample(i) for i in range(401)]
for i in reversed(range(401)):
    assert sweep[i]==sample(i)
report = dict(source=V80, description="Largest paired endpoint separation in scene units. Same 12 component matrices on the reverse sweep. No clearance claim.",
              samplesPerDirection=len(sweep), reverseMatched=True, rows=sweep)
(out/'sweep.json').write_text(json.dumps(report,indent=2)+'\n')

views = {'below':((-1.16,0,1.36),(0,.001,-1),2.56),
         'port':((-1.24,.55,1.29),(.25,.48,-1),1.62),
         'starboard':((-1.24,-.55,1.29),(-.25,-.48,-1),1.62)}
steps = [45,50,55,60,62,64,65,66,68,70,72,74,75,80,85,90,95,100]
count = 0
for name,(focus,axis,width) in views.items():
    rotation = Vector(axis).to_track_quat('Z','Y')
    camera.location = Vector(focus)+rotation @ Vector((0,0,15))
    camera.rotation_euler = rotation.to_euler()
    camera.data.ortho_scale = width
    for light,sign in [('near',1),('far',-1)]:
        fill.rotation_euler = (rotation @ Vector((sign*.76,.32,1))).to_track_quat('Z','Y').to_euler()
        for i in (steps if sign==1 else reversed(steps)):
            rig.apply({**REST,'gearTravel':i/100})
            key = '%s-%s-%03d'%(name,light,i)
            s.render.filepath = str(out/(key+'.jpg'))
            bpy.ops.render.render(write_still=True)
            count += 1
            print('Door study',count,key,flush=True)
print("PASS",count,"door views and",len(sweep),"matched samples per direction")
