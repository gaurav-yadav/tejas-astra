"""Measure a reversible visibility change at one camera and pose per trial."""
import json
import math
import re
import sys
import time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here/'distance')]
from shared import bpy, out, sha, protect, expected, apply
from distant import trial, digest, DETAIL
from plan import VIEWS, region, SENSOR

args=sys.argv[sys.argv.index('--')+1:]
metal=args[-2:]==['--cycles-device','METAL']
if metal:args=args[:-2]
controls=args[:1]==['--controls']
if controls:args=args[1:]
tag,width,samples,*names=args
assert re.fullmatch('[a-zA-Z0-9_-]+',tag) and names and len(set(names))==len(names)
assert set(names)<={k+'.'+pose for k in VIEWS for pose in ('closed','open')}
assert 320<=int(width)<=8192 and 1<=int(samples)<=4096
if controls:
    apply('controls')
sources=[Path(__file__).resolve(),here/'shared.py',here/'distant.py',here/'distance'/'plan.py']
if controls:
    sources.extend(Path(sys.modules[name].__file__).resolve() for name in
                   ('contact','daylight','wear','accents','finishes','cabin','hardware','surface'))
def code():
    return {str(p.relative_to(here.parent).as_posix()):sha(p) for p in sources}
scripts=code()
for suffix in ('Full','Repeat','Reduced'):
    folder=out/(tag+suffix)
    if folder.resolve()!=folder or folder.is_symlink():
        raise ValueError('Use a local output directory')
    if any(p.exists() or p.is_symlink() for name in names for p in
           (folder/(name+'.png'),folder/(name+'.json'),folder/(name+'.audit.json'))):
        raise FileExistsError('Capture exists. Choose a fresh tag or unrendered views.')
scene=bpy.context.scene
r=scene.render
c=scene.cycles
root=scene.objects['TJ • Root']
for marker in scene.timeline_markers:marker.camera=None
r.engine='CYCLES'
r.resolution_percentage=100
r.resolution_x=int(width)
r.resolution_y=round(r.resolution_x*9/16)
r.pixel_aspect_x=r.pixel_aspect_y=1
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.use_persistent_data=True
r.film_transparent=r.use_motion_blur=r.use_stamp=r.use_compositing=r.use_sequencer=False
c.device='GPU' if metal else 'CPU'
c.samples=int(samples)
c.use_denoising=True
c.use_adaptive_sampling=True
c.max_bounces=6
c.adaptive_threshold=.012
c.use_animated_seed=False
cam=bpy.data.objects.new('Study camera',bpy.data.cameras.new('Distance'))
scene.collection.objects.link(cam)
scene.camera=cam
cam.data.type='PERSP'
cam.data.sensor_width=SENSOR
cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_start=.01
cam.data.clip_end=320
cam.data.dof.use_dof=False
lamp=bpy.data.objects.new('Study skylight',bpy.data.lights.new('Review fill','SUN'))
lamp.data.energy=1.55
lamp.data.angle=.33
lamp.rotation_euler=Vector((-.61,.14,.78)).to_track_quat('Z','Y').to_euler()
scene.collection.objects.link(lamp)

def capture(job):
    view,pose=job.split('.')
    scene.frame_set(1 if pose=='closed' else 73)
    cfg=VIEWS[view]
    a,b=(root.matrix_world@Vector(cfg[k]) for k in ('eye','focus'))
    cam.location=a
    cam.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=cfg['lens']
    bpy.context.view_layer.update()
    assert scene.camera==cam
    size=[r.resolution_x,r.resolution_y]
    # Use the evaluated objects, independent of the approximate camera envelope.
    # Projected bounds identify where to inspect even if the parts are occluded.
    graph=bpy.context.evaluated_depsgraph_get()
    points=[]
    for name in DETAIL:
        obj=scene.objects[name].evaluated_get(graph)
        for corner in obj.bound_box:
            point=world_to_camera_view(scene,cam,obj.matrix_world@Vector(corner))
            assert point.z>0
            points.append((point.x*size[0],(1-point.y)*size[1]))
    xs,ys=zip(*points)
    panel=[math.floor(min(xs)),math.floor(min(ys)),math.ceil(max(xs)),math.ceil(max(ys))]
    x,y,right,bottom=region(cfg,*size)
    assert x<=panel[0]<panel[2]<=right and y<=panel[1]<panel[3]<=bottom
    def recipe():
        lamps=sorted((o.name,[list(row) for row in o.matrix_world],o.data.energy,list(o.data.color))
                     for o in scene.objects if o.type=='LIGHT' and not o.hide_render)
        grade=scene.view_settings
        return digest([scene.frame_current,scene.camera.name,[list(row) for row in cam.matrix_world],
            cam.data.sensor_width,cam.data.lens,cam.data.shift_x,cam.data.shift_y,scene.world.name,
            r.resolution_x,r.resolution_y,c.samples,c.device,c.use_denoising,c.adaptive_threshold,
            c.max_bounces,c.use_adaptive_sampling,grade.view_transform,grade.look,grade.exposure,
            grade.gamma,lamps,controls,scripts,panel])
    stamp=recipe()
    def render(suffix,seed):
        dest=out/(tag+suffix)
        assert dest.resolve()==dest
        dest.mkdir(exist_ok=True)
        image=dest/(job+'.png')
        c.seed=seed
        assert stamp==recipe() and scripts==code()
        r.filepath=str(image)
        start=time.monotonic()
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        elapsed=round(time.monotonic()-start,2)
        assert stamp==recipe()
        row=dict(source=expected,blender=bpy.app.version_string,device='METAL' if metal else 'CPU',
                 recipe=stamp,job=job,revision=suffix,seed=c.seed,size=size,samples=c.samples,
                 engine=r.engine,elapsed=elapsed,sha256=sha(image),region=region(cfg,*size),
                 frame=scene.frame_current,detailBounds=panel,scripts=scripts,
                 look='controls' if controls else 'V80',camera=cfg)
        (dest/(job+'.json')).write_text(json.dumps(row,indent=2)+'\n')
        print(job,suffix,elapsed,flush=True)
    render('Full',45)
    render('Repeat',139)
    with trial() as audit:
        render('Reduced',45)
    assert audit['restored'] and audit['before']==audit['after']
    (out/(tag+'Reduced')/(job+'.audit.json')).write_text(json.dumps(audit,indent=2)+'\n')
    protect()

for name in names:capture(name)
