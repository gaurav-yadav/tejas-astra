"""Light the V92 cockpit for presentation on an isolated, unsaved copy.

These pictures are separate from the camera-matched Cycles comparisons.
Launch Blender in background at the checkout root with a V92 file in .research.
"""
from pathlib import Path
import json
import sys
import time

import bpy
from mathutils import Vector, Matrix

ROOT = Path.cwd().resolve()
sys.path[:0] = [str(ROOT/'production/flight/visual/cockpit-08')]
from render import look, sha, backlight
from throttle import TRAVEL_MM

# Position and aim in model space, horizontal span at focus, format and aperture.
# These off-axis studies are illustration cameras, independent of the R3 pilot fit.
ANGLES = {
    'quarter': ((2.713,.208,2.928),(3.266,-.036,2.370),.944,1.54,16),
    'pilot': ((2.875,0.,2.656),(3.347,0.,2.349),1.02,1.49,18),
    'throttle': ((3.118,.035,2.555),(3.235,.236,2.333),.344,1.55,13),
    'switches': ((3.12,-.104,2.450),(3.246,-.229,2.280),.213,1.52,9),
    'pedals': ((3.015,0.,2.465),(3.352,0.,2.202),.465,1.46,28),
    'harness': ((3.297,-.083,2.663),(2.972,-.014,2.354),.625,1.13,14),
}
# One shared light direction for all six views. These are illustration choices.
SUN = ((-.452,.91,.62), 11., (1.,.69,.431), .057)

def camera_scene():
    scene = bpy.context.scene
    root = scene.objects['TJ • Root']
    for mark in scene.timeline_markers:
        mark.camera = None
    for obj in scene.objects:
        if obj.name.startswith('Backdrop · ') or obj.type == 'LIGHT':
            obj.hide_render = True
    bpy.data.collections['Review • Horizon and fill'].hide_render = True
    scene.objects['Studio • matte sweep'].hide_render = True
    def add(data):
        obj = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(obj)
        obj.parent = root
        return obj
    cam = add(bpy.data.cameras.new('V92 portrait camera'))
    scene.camera = cam
    cam.data.sensor_fit,cam.data.sensor_width = 'HORIZONTAL',36
    cam.data.clip_start,cam.data.clip_end = .002,300.
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades = 9
    def area(eye,aim,width,height,tint):
        card = add(bpy.data.lights.new('V92 bounce','AREA'))
        card.data.shape = 'RECTANGLE'
        card.data.size,card.data.size_y = width,height
        card.data.color = tint
        card.matrix_basis = look(eye, Vector(aim)-Vector(eye))
        return card
    key = add(bpy.data.lights.new('V92 low sun','SUN'))
    cards = [
        area((3.21,.037,2.932),(3.298,-.02,2.231),.45,.64,(.713,.835,1.)),
        area((2.972,-.198,2.547),(3.41,.05,2.271),.426,.174,(.898,.95,1.)),
        area((3.38,.041,2.620),(3.08,.08,2.274),.33,.029,(1.,.824,.67)),
        area((3.181,.12144,2.340),(3.381,.12144,2.227),.096,.055,(.788,.874,1.)),
        area((3.181,-.12144,2.340),(3.381,-.12144,2.227),.096,.055,(.788,.874,1.))]
    cards.append(area((3.246,.018,2.437),(3.223,.227,2.355),.055,.177,(.65,.828,1.)))
    return scene,cam,key,cards


def main():
    args = sys.argv[sys.argv.index('--')+1:]
    gpu = args[-2:]==['--cycles-device','METAL']
    dest,w,n,*jobs = args[:-2] if gpu else args
    out=Path(dest).absolute()
    model=Path(bpy.data.filepath)
    record=json.loads((ROOT/'production/evidence/cockpit-29/manifest.json').read_text())
    if not (bpy.app.background and not bpy.data.libraries and model.resolve()==model
            and model.is_relative_to(ROOT/'.research') and model.stat().st_nlink==1
            and sha(model)==record['aircraft_sha256'] and out.resolve()==out
            and out.is_relative_to(ROOT/'.research') and jobs and len(set(jobs))==len(jobs)
            and set(jobs) <= ANGLES.keys()
            and 320<=int(w)<=4608 and 1<=int(n)<=512):
        raise ValueError('Use a V92 copy, a local destination and valid camera names')
    out.mkdir(parents=True,exist_ok=True)
    for job in jobs:
        for ext in ('.json','.png'):
            f=out/(job+ext)
            if f.exists() or f.is_symlink():
                raise FileExistsError(f)
    scene,cam,key,cards=camera_scene()
    scene.frame_set(73)
    grip=scene.objects['SM_TJ_In_PowerGrip']
    grip.matrix_basis=Matrix.Translation((TRAVEL_MM*.001*.25,0.,0.)) @ grip.matrix_basis.copy()
    r,c=scene.render,scene.cycles
    r.engine='CYCLES'
    r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth='PNG','RGB','8'
    r.film_transparent=r.use_motion_blur=r.use_stamp=False
    r.use_compositing=r.use_sequencer=False
    r.use_persistent_data=True
    c.device,c.samples,c.seed=('GPU' if gpu else 'CPU'),int(n),146
    c.use_animated_seed=False
    c.use_denoising,c.use_adaptive_sampling=True,True
    c.adaptive_threshold,c.max_bounces=.009,8
    c.diffuse_bounces,c.glossy_bounces,c.sample_clamp_indirect=4,4,6
    for job in jobs:
        eye,aim,span,ratio,fstop=ANGLES[job]
        ray=Vector(aim)-Vector(eye)
        cam.matrix_basis=look(eye,ray)
        cam.data.lens=36*ray.length/span
        cam.data.dof.focus_distance=ray.length
        cam.data.dof.aperture_fstop=fstop
        direction,power,colour,width=SUN
        key.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler()
        key.data.color,key.data.energy,key.data.angle=colour,power,width
        for light,energy in zip(cards,[2.3*.97,2.75*.81,.86*.66,.148*.97,.148*.97,.60*.66],strict=True):
            light.data.energy=energy
        backlight.set_look('day')
        bpy.data.node_groups['C06 • Ambient finish'].nodes['Day'].outputs[0].default_value=1.
        r.resolution_x,r.resolution_y=int(w),round(int(w)/ratio)
        bpy.context.view_layer.update()
        if scene.camera != cam: raise ValueError('Animated camera override')
        path=out/(job+'.png')
        r.filepath=str(path)
        start=time.monotonic()
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:
            raise RuntimeError(job)
        stamp=dict(view=job,model=record['aircraft_sha256'],image=sha(path),script=sha(Path(__file__)),
                exposure=scene.view_settings.exposure, transform=scene.view_settings.view_transform,
                aperture=cam.data.dof.aperture_fstop, focus=cam.data.dof.focus_distance, lens=cam.data.lens,
                version=bpy.app.version_string,camera=ANGLES[job],sun=SUN,
                size=[r.resolution_x,r.resolution_y],frame=scene.frame_current,
                samples=c.samples,seed=c.seed,device='METAL' if gpu else 'CPU',
                seconds=round(time.monotonic()-start,2))
        path.with_suffix('.json').write_text(json.dumps(stamp,indent=2)+'\n')
        print('PORTRAIT',job,stamp['seconds'],flush=True)
    if sha(model)!=record['aircraft_sha256']:
        raise ValueError('Source mismatch')


if __name__=='__main__':
    main()
