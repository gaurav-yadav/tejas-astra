"""Matched V81 and assembled Phase 7 evidence. Work only in an unsaved background session."""
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector, Matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE),str(HERE.parent/'hardware-h01')]
import backlight
from throttle import TRAVEL_MM
from cameras import PILOT

JOBS = ('lap.day','pilot.day','left.day','right.day','instruments.day',
        'grip.day','palm.day','idle.day','mid.day','slot.day','feet.day','heel.day',
        'starboard.day','bank.day','rail.day','grip.rake','feet.rake','bank.rake',
        'lap.night','bank.night','grip.night','open.day','parked.day')
POWER = {'idle':0.,'mid':.5,'slot':1.}
# Inherited aircraft coordinates. Positions are virtual camera poses in the game asset.
# Eye xyz, target xyz, field width at target and aspect ratio.
DETAIL = {
    'grip': ((3.065,.067,2.529),(3.221,.222,2.350),.258,1.50),
    'slot': ((3.107,.268,2.615),(3.235,.231,2.320),.353,1.50),
    'feet': ((3.021,0.,2.462),(3.387,0.,2.174),.466,1.73),
    'heel': ((3.271,.11,2.266),(3.429,.137,2.18),.172,1.45),
    'starboard': ((3.271,-.11,2.266),(3.429,-.137,2.18),.172,1.45),
    'palm': ((3.084,.159,2.586),(3.215,.232,2.363),.202,1.65),
    'bank': ((3.171,-.184,2.562),(3.312,-.227,2.276),.213,1.36),
    'rail': ((3.052,-.091,2.568),(3.195,-.281,2.315),.359,1.50),
}
EXTERIOR = {
    'open': (73,(3.08,.07,2.68),(-.87,1,.66),4.28),
    'parked': (1,(-.4,0,1.94),(.70,1,.31),15.65),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def look(at, direction):
    return Matrix.Translation(Vector(at)) @ Vector(direction).to_track_quat('-Z','Y').to_matrix().to_4x4()


def camera(view):
    if view in PILOT:
        eye,yaw,dip,roll,fov = PILOT[view]
        yaw,dip,roll,fov = map(math.radians,(yaw,dip,roll,fov))
        direction = (math.cos(dip)*math.cos(yaw),math.cos(dip)*math.sin(yaw),-math.sin(dip))
        return look(eye,direction) @ Matrix.Rotation(roll,4,'Z'),18/math.tan(fov/2),3440/1440
    if view in POWER:
        view = 'slot'
    if view in DETAIL:
        eye,target,span,ratio = DETAIL[view]
        direction = Vector(target)-Vector(eye)
        return look(eye,direction),36*direction.length/span,ratio
    _,target,ray,span = EXTERIOR[view]
    delta = Vector(ray).normalized()*span*70/36
    return look(Vector(target)+delta,-delta),70.,16/9


def main():
    args = sys.argv[sys.argv.index('--')+1:]
    metal = args[-2:]==['--cycles-device','METAL']
    out,width,samples,*jobs = args[:-2] if metal else args
    out = Path(out).absolute()
    source = Path(bpy.data.filepath)
    if not (bpy.app.background and source.resolve()==source and source.is_relative_to(ROOT)
            and not bpy.data.libraries and out.resolve()==out and out.is_relative_to(ROOT/'.research')):
        raise ValueError('Expected a project aircraft and a local .research output')
    jobs = jobs or list(JOBS)
    if (len(set(jobs))!=len(jobs) or not set(jobs)<=set(JOBS) or not 320<=int(width)<=4096
            or not 1<=int(samples)<=512):
        raise ValueError('Expected a width, sample count and optional list of unique views')
    out.mkdir(parents=True,exist_ok=True)
    if any((out/(job+suffix)).exists() for job in jobs for suffix in ('.png','.json')):
        raise FileExistsError('Choose unused capture names or a fresh review folder')
    original = sha(source)
    recipes = json.loads((ROOT/'production/evidence/hardware-h01/study.json').read_text())['capture_recipes']
    scene = bpy.context.scene
    root = scene.objects['TJ • Root']
    layer = bpy.context.view_layer
    for marker in scene.timeline_markers:
        marker.camera = None
    def add(data):
        obj = bpy.data.objects.new('C08 • Review',data)
        scene.collection.objects.link(obj)
        obj.parent = root
        return obj
    old_lights = [(obj,obj.hide_render) for obj in scene.objects if obj.type=='LIGHT']
    day = scene.world
    night = bpy.data.worlds.new('C08 • Midnight')
    if night.node_tree is None:
        night.use_nodes = True
    bg = night.node_tree.nodes['Background']
    bg.inputs[0].default_value = (.0028,.0054,.0119,1.)
    bg.inputs[1].default_value = .336
    sweep = scene.objects['Studio • matte sweep']
    sweep.animation_data_clear()
    sweep.location.z = 0
    backdrop = bpy.data.collections['Review • Horizon and fill']
    tanks = layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
    tanks.exclude = True
    for obj in scene.objects:
        if obj.name.startswith('Backdrop · '):
            obj.hide_render = True
    grip = scene.objects['SM_TJ_In_PowerGrip']
    base = grip.matrix_basis.copy()
    cam = add(bpy.data.cameras.new('C08 • Matched'))
    scene.camera = cam
    cam.data.sensor_fit,cam.data.sensor_width = 'HORIZONTAL',36
    cam.data.clip_start,cam.data.clip_end = .0017,280
    cam.data.dof.use_dof = False
    r,c = scene.render,scene.cycles
    r.engine = 'CYCLES'
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth = 'PNG','RGB','8'
    r.film_transparent = r.use_motion_blur = r.use_stamp = False
    r.use_compositing = r.use_sequencer = False
    r.use_persistent_data = True
    c.device,c.samples,c.seed = ('GPU' if metal else 'CPU'),int(samples),45
    c.use_animated_seed = False
    c.use_denoising,c.use_adaptive_sampling = True,True
    c.adaptive_threshold,c.max_bounces = .012,7
    c.diffuse_bounces,c.glossy_bounces,c.sample_clamp_indirect = 3,4,5
    def pose(obj):
        return [list(row) for row in obj.matrix_world]
    for job in jobs:
        view,light = job.split('.')
        outside,dark = view in EXTERIOR,light=='night'
        scene.frame_set(EXTERIOR[view][0] if outside else 1)
        scene.world = night if dark else day
        backdrop.hide_render = sweep.hide_render = not outside
        sweep.rotation_euler.z = math.atan2(EXTERIOR[view][2][0],-EXTERIOR[view][2][1]) if outside else 0
        for obj,hidden in old_lights:
            obj.hide_render = hidden or not outside
        backlight.set_look('dark' if dark else 'day')
        bpy.data.node_groups['C06 • Ambient finish'].nodes['Day'].outputs[0].default_value = float(not dark)
        grip.matrix_basis = Matrix.Translation((TRAVEL_MM*.001*POWER.get(view,0.),0,0)) @ base
        position,lens,ratio = camera(view)
        cam.matrix_basis,cam.data.lens = position,lens
        lamps = []
        if outside:
            sun = add(bpy.data.lights.new('C08 • Sky fill','SUN'))
            sun.data.energy,sun.data.angle = 1.6,.39
            sun.rotation_euler = (position.to_3x3() @ Vector((-.51,.64,1))).to_track_quat('Z','Y').to_euler()
            lamps.append(sun)
        else:
            def card(matrix,size,tint,watts):
                obj = add(bpy.data.lights.new('C08 • Softbox','AREA'))
                obj.data.shape = 'RECTANGLE'
                obj.data.size,obj.data.size_y = size
                obj.data.color,obj.data.energy = tint,watts
                obj.matrix_basis = matrix
                lamps.append(obj)
            for item in recipes['pilot/'+('night' if dark else 'day')]['lamps']:
                multiplier = 1.06 if light=='rake' else 1.52 if dark else 2.16
                card(Matrix(item['pose']),item['size'],item['tint'],item['watts']*multiplier)
            if not dark:
                # Overhead reflection and a soft bounce in each recessed footwell.
                card(look((3.27,.04,2.73),(.06,-.04,-.41)),(.36,.37),(1.,.957,.912),
                     1.05 if light=='rake' else 2.55)
                for sign in (1,-1):
                    foot = (3.275,sign*.138,2.277)
                    card(look(foot,(.13,0,-.093)),(.10,.055),(.94,.973,1.),
                         .045 if light=='rake' else .135)
            if light=='rake':
                eye = {'grip':(3.365,.066,2.405),'feet':(3.322,.098,2.255),'bank':(3.148,-.17,2.321)}[view]
                card(look(eye,Vector(DETAIL[view][1])-Vector(eye)),(.132,.019),(1.,.861,.704),.14 if view=='feet' else 1.72)
        r.resolution_x,r.resolution_y = int(width),round(int(width)/ratio)
        layer.update()
        assert scene.camera==cam
        visible = [o for o in scene.objects if o.type=='LIGHT' and not o.hide_render]
        grade = scene.view_settings
        settings = dict(view=job,frame=scene.frame_current,blender=bpy.app.version_string,
                        size=[r.resolution_x,r.resolution_y],device='METAL' if metal else 'CPU',
                        samples=c.samples,seed=c.seed,lens=cam.data.lens,pose=pose(cam),grip=pose(grip),
                        world=scene.world.name,background=[backdrop.hide_render,sweep.hide_render,pose(sweep)],
                        lights=[[o.data.type,pose(o),list(o.data.color),o.data.energy,
                                 getattr(o.data,'size',None),getattr(o.data,'size_y',None)] for o in visible],
                        settings=[c.use_denoising,c.adaptive_threshold,c.max_bounces,c.diffuse_bounces,
                                  c.glossy_bounces,c.sample_clamp_indirect,grade.view_transform,grade.look,
                                  grade.exposure,grade.gamma],panel=backlight.looks['dark' if dark else 'day'])
        stamp = hashlib.sha256(json.dumps(settings,sort_keys=True).encode()).hexdigest()
        target = out/(job+'.png')
        r.filepath = str(target)
        start = time.monotonic()
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:
            raise RuntimeError(job)
        result = dict(aircraft=original,script=sha(Path(__file__)),image=sha(target),settings=settings,
                      matched=stamp,seconds=round(time.monotonic()-start,2))
        (out/(job+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        print('C08 FRAME',job,result['seconds'],stamp[:10],flush=True)
        for obj in lamps:
            bpy.data.objects.remove(obj,do_unlink=True)
    assert sha(source)==original


if __name__=='__main__':
    main()
