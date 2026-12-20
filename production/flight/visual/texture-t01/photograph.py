"""Reopen one saved aircraft per lighting family. Only the review images are written.
In Blender background mode use -- folder width samples <views...>. See README.
"""
from pathlib import Path
import bpy, hashlib, sys, json, math
from mathutils import Matrix, Vector, Quaternion
import numpy as np

project = Path.cwd()
ev = project/'production/evidence'
source = Path(bpy.data.filepath)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

master = json.loads((ev/'mac-visual-r45/study.json').read_text())['sha256']
sig = sha(source)
assert bpy.app.background
if sig != master:
    log = json.loads((source.parent/'study.json').read_text())
    assert sig == log['sha256'] and master == log['parent']
s = bpy.context.scene
r = s.render
root = s.objects['TJ • Root']
assert s.frame_end == 673 and s.frame_current == 1
out, width, samples, *keys = sys.argv[sys.argv.index('--')+1:]
width, samples = int(width), int(samples)
dest = (project/'.research/texture-t01'/out).resolve()
assert dest.is_relative_to(project/'.research/texture-t01')
dest.mkdir(parents=True, exist_ok=True)
cam = bpy.data.objects.new('T01 review',bpy.data.cameras.new('T01 review'))
s.collection.objects.link(cam)
d = cam.data
d.sensor_fit = 'HORIZONTAL'
d.sensor_width = 36
d.clip_start = .015
d.clip_end = 550
tanks = bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
sweep = s.objects['Studio • matte sweep']
stage = bpy.data.collections['Review • Horizon and fill']
studio = bpy.data.worlds['Studio • cool horizon']
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.image_settings.color_depth = '8'
r.film_transparent = r.use_stamp = r.use_motion_blur = False
r.use_persistent_data = True
s.cycles.use_denoising = True
s.cycles.use_animated_seed = False
s.cycles.samples = samples

# Frame, paired tanks, direction from centre, lens, roll, optional focus and width
views = {
    'parked': (1, False,(.83,-1,.244),65,0,None),
    'paired': (1, True,(.83,-1,.244),65,0,None),
    'port': (1, False,(.12,1,.09),117,0,None),
    'open': (73, False,(.74,1,.29),79,0,None),
    'front': (1, True,(1,0,.036),94,0,None),
    'seat': (73,False,(.44,1,.48),70,0,((3.18,0,2.78),4.62)),
    'web': (73,False,(.79,.26,1.11),44,0,((2.714,0,2.43),1.51)),
    'leg': (1,False,(.44,-1,-.041),77,0,((3.316,-.02,1.096),4.45)),
    'blade': (337,False,(.33,-1,.70),90,9,None),
    'edge': (373,False,(-.78,1,.57),71,-6,None),
    'belly': (337,True,(.22,-.85,-.78),89,-10,None),
    'brake': (601, False,(.285,-1,.30),82,0,((-4.73,-.51,2.778),4.12)),
    'closed': (673, False,(.285,-1,.30),82,0,((-4.73,-.51,2.778),4.12)),
    'nozzle': (601,False,(-1,-.48,.32),82,0,((-4.91,-.16,2.192),4.96)),
    'doorL': (1,False,(.335,1,-.059),81,0,((-.93,1.09,1.018),3.79)),
    'doorR': (1,False,(.335,-1,-.059),81,0,((-.93,-1.09,1.018),3.79)),
    'tailL': (1,False,(-.21,1,.096),77,0,((-4.817,.08,3.609),4.48)),
    'tailR': (1,False,(-.21,-1,.096),77,0,((-4.817,-.08,3.609),4.48)),
    'wingL': (337,False,(.23,.5,1),90,-4,((-2.26,2.03,2.14),6.43)),
    'wing': (337,False,(.23,-.5,1),90,4,((-2.26,-2.03,2.14),6.43)),
    'rake': (337,False,(.23,-.5,1),90,4,((-2.26,-2.03,2.14),6.43)),
    'rakeL': (337,False,(.23,.5,1),90,-4,((-2.26,2.03,2.14),6.43)),
    'nose': (1,False,(.35,-1,.15),94,0,((2.811,-.57,2.137),5.59)),
    'metal': (337,False,(-.45,1,.37),85,0,((-5.707,.357,2.147),2.36)),
    'tanks': (1,True,(.49,1,-.045),85,0,((.076,1.779,1.347),6.97)),
}
eye = json.loads((ev/'mac-visual-r45/captures.json').read_text())['images']

def family(k):
    if k in ('bank','runR','runL','aft'): return 'match'
    if k in ('blade','belly','edge','wing','wingL','rake','rakeL','metal'): return 'air'
    if k in views: return 'studio'
    return 'inside'
mode = family(keys[0])
assert all(family(k)==mode for k in keys)
if mode != 'inside':
    sweep.animation_data_clear()
    stage.hide_render = True
    s.world = studio
    sun = bpy.data.objects.new('T01 day',bpy.data.lights.new('T01 day','SUN'))
    s.collection.objects.link(sun)
    sun.data.color = (1,.897,.767)
    grad = studio.node_tree.nodes['Studio falloff'].color_ramp.elements
    sky = studio.node_tree.nodes['Background'].inputs[1]
    s.cycles.seed = 41
    s.cycles.adaptive_threshold = .019
else:
    cam.parent = root
    s.cycles.seed = 5
    s.cycles.adaptive_threshold = .018

def update(f,pair=False):
    tanks.exclude = not pair
    s.frame_set(f)
    s.camera = cam
    d.shift_x = d.shift_y = 0
    bpy.context.view_layer.update()

def fit(direction,lens,roll,detail,ground):
    # Use identical projected extents for clean and paired presentations.
    n = Vector(direction).normalized()
    q = (-n).to_track_quat('-Z','Y') @ Quaternion((0,0,1),math.radians(roll))
    cam.rotation_euler = q.to_euler()
    d.lens = lens
    if detail:
        centre,span = detail
        cam.location = root.matrix_world@Vector(centre)+n*(span*lens/36.)
        return
    dep = bpy.context.evaluated_depsgraph_get()
    cloud = []
    for obj in root.children_recursive:
        if obj.type!='MESH' or obj.hide_render or obj.name not in bpy.context.view_layer.objects: continue
        o = obj.evaluated_get(dep)
        if not o.data.vertices: continue
        m = np.array(o.matrix_world)
        raw = np.empty(len(o.data.vertices)*3, dtype=np.float32)
        o.data.vertices.foreach_get('co',raw)
        cloud.append(raw.reshape(-1,3)@m[:3,:3].T + m[:3,3])
    pts = np.concatenate(cloud,0) @ np.array(q.to_matrix())
    centre = (pts.max(0)+pts.min(0))*.5
    p = pts-centre
    lo,hi = .65*max(np.ptp(pts[:,0]),np.ptp(pts[:,1])),90.
    for _ in range(32):
        z = .5*(lo+hi)
        xy = p[:,:2]/(z-p[:,2,None])*(lens/36.)
        dx,dy = np.ptp(xy,axis=0)
        if dx>.90 or dy*16/9>.818: lo=z
        else: hi=z
    mid = (xy.min(0)+xy.max(0))/2
    cam.location = q @ Vector((centre[0],centre[1],centre[2]+hi))
    d.shift_x, d.shift_y = float(mid[0]), float(mid[1]+(.012 if ground else 0.))

def exterior(k):
    f,pair,back,lens,roll,detail = views[k]
    ground = mode=='studio'
    update(f,pair)
    sweep.hide_render = not ground
    sweep.rotation_euler.z = math.atan2(back[0],-back[1])
    bpy.context.view_layer.update()
    fit(back,lens,roll,detail,ground)
    flip = -1 if back[1]>0 else 1
    sun.rotation_euler = Vector((-.71,.86*flip,-1.48)).to_track_quat('-Z','Y').to_euler()
    if ground:
        m = sweep.data.materials[0].node_tree.nodes['Principled BSDF']
        m.inputs['Base Color'].default_value = (.036,.052,.073,1)
        m.inputs['Roughness'].default_value = .635
        sky.default_value = .315
        grad[0].color,grad[1].color = (.53,.685,.858,1),(.095,.181,.31,1)
        sun.data.energy = .34
        sun.data.angle = math.radians(17)
        s.objects['Key'].data.color=(1,.912,.814)
        levels = 1395,1780,356,810,(255 if k=='leg' else 130),385,(285 if k.startswith('door') or k=='leg' else 57)
    else:
        sky.default_value = .46
        grad[0].color,grad[1].color = (.226,.39,.59,1),(.029,.058,.122,1)
        sun.data.energy = 1.31
        sun.data.angle = math.radians(9)
        levels = 765,1010,(926 if k=='belly' else 375),455,112,260,63
        if k in ('wing','wingL','rake','rakeL','metal'):
            # Same wing camera, grey environment, a broad overhead source or a low raking one.
            grad[0].color,grad[1].color = (.56,.59,.62,1),(.255,.284,.32,1)
            sky.default_value = .65
            low=k in ('rake','rakeL')
            sun.data.angle = math.radians(3 if low else 8)
            sun.data.energy = 3.25 if low else 1.94
            sun.rotation_euler = Vector((-.044,-flip,-.17) if low else (-.5,.35,-1.8)).to_track_quat('-Z','Y').to_euler()
            levels = 163,150,69,49,29,60,7
    for name,power in zip(['Key','Edge','Fill','Review • long white card','Review • low fill','Review • rim','Studio • low card L','Studio • low card R'],[*levels,levels[-1]]):
        s.objects[name].data.energy=power

def match(k):
    # Earlier fitted cameras, translated for the saved body height. No optical refit.
    ref = 'runR' if k=='aft' else k
    bank = ref=='bank'
    file = 'day-bank.json' if bank else 'day-runR@1.json'
    old = ev/'mac-visual-r10/v10'/file
    row = json.loads(old.read_text())['photos'][ref+('-day.png' if bank else '@1-day.png')]['recipe']
    assert row['type']=='ORTHO'
    update(601 if k=='aft' else row['frame'])
    sweep.hide_render = True
    d.type = 'ORTHO'
    d.ortho_scale = row['span']
    d.clip_start = row['clip_start']
    d.shift_x,d.shift_y = row['shift']
    cam.matrix_world = Matrix.Translation((0,0,root.location.z-(-.03 if bank else -.086))) @ Matrix(row['transform'])
    if k=='aft':
        x,y,w,h = 164,1320,1488,837
        # R21 reference was fitted to [0,1020,4095,1620].
        d.ortho_scale *= w/4095
        d.shift_x = (d.shift_x*4095 + x+w/2-4095/2)/w
        d.shift_y = (d.shift_y*4095 + 1020+810-y-h/2)/w
    else:
        r.resolution_y = round(width * row['resolution'][1]/row['resolution'][0])
    sun.data.energy = row['sun']
    sun.data.angle = row['sun_angle']
    sun.data.color = row['lamp_colour']
    sun.rotation_euler = row['sun_direction']
    sky.default_value = row['background']
    grad[0].color,grad[1].color = (.591,.665,.727,1),(.21,.238,.292,1)
    for name,power in row['lamps'].items():
        if name in s.objects: s.objects[name].data.energy = power

seat_studies = {
    # Local artist coordinates and horizontal field of view from the r31 seat study.
    'pad': (73,(3.349,.365,2.979),(2.788,.08,2.672),30.),
    'pan': (73,(3.01,.059,2.94),(3.021,0,2.249),48.),
    'panSun': (73,(3.01,.059,2.94),(3.021,0,2.249),48.),
    'down': (373,(2.913,0,2.681),(3.041,0,2.252),76.),
}
def cabin(k):
    if k in seat_studies:
        frame,here,there,angle=seat_studies[k]
        update(frame)
        d.clip_start=.009
        cam.matrix_basis=Matrix.Translation(Vector(here)) @ (Vector(there)-Vector(here)).to_track_quat('-Z','Y').to_matrix().to_4x4()
        d.lens=18/math.tan(math.radians(angle*.5))
        if k=='panSun':
            lamp=bpy.data.objects.new('T01 cabin daylight',bpy.data.lights.new('T01 cabin daylight','AREA'))
            s.collection.objects.link(lamp)
            lamp.data.color=(1.,.906,.778)
            lamp.data.shape='DISK'
            lamp.data.size=.16
            lamp.data.energy=3.8
            lamp.location=root.matrix_world@Vector((3.29,-.295,2.642))
            lamp.rotation_euler=Vector((-.29,.295,-.392)).to_track_quat('-Z','Y').to_euler()
        return
    name = {'touch':'panel','touchSun':'panel','sun':'panel','rim':'panel'}.get(k,k)
    info = eye[f'views/45-{name}.webp']['render']
    assert info['source']==master
    update(info['frame'])
    d.clip_start=.009
    cam.matrix_basis = Matrix(info['transform'])
    d.lens=info['lens_mm']
    d.shift_x,d.shift_y=info['shift']
    if k in ('touch','touchSun','rim'):
        centre = Vector((3.331,0,2.469) if k!='rim' else (3.387,.169,2.394))
        where = Vector((2.950,-.127,2.543) if k!='rim' else (3.003,.062,2.531))
        cam.matrix_basis=Matrix.Translation(where) @ (centre-where).to_track_quat('-Z','Y').to_matrix().to_4x4()
        d.lens=57 if k!='rim' else 63
    if k in ('sun','touchSun'):
        # A second source in the review scene for grazing highlights only.
        lamp=bpy.data.objects.new('T01 cabin daylight',bpy.data.lights.new('T01 cabin daylight','AREA'))
        s.collection.objects.link(lamp)
        lamp.data.color=(1.,.90,.767)
        lamp.data.shape='DISK'
        lamp.data.size=.115
        lamp.data.energy=1.08
        lamp.location=root.matrix_world@Vector((3.013,.208,2.735))
        lamp.rotation_euler=Vector((.328,-.208,-.289)).to_track_quat('-Z','Y').to_euler()

for key in keys:
    target=dest/(key+'.png')
    assert not target.exists(),target
    r.resolution_x,r.resolution_y=width,width*9//16
    if mode=='inside': cabin(key)
    elif mode=='match': match(key)
    else: exterior(key)
    bpy.context.view_layer.update()
    lampdata={a.name:[a.data.energy,list(a.data.color),list(a.rotation_euler),list(a.location),getattr(a.data,'size',None),getattr(a.data,'angle',None)] for a in s.objects if a.type=='LIGHT'}
    setup=dict(family=mode,frame=s.frame_current,samples=samples,seed=s.cycles.seed,
        lens=d.lens if d.type=='PERSP' else None, span=d.ortho_scale if d.type=='ORTHO' else None,
        camera=[list(row) for row in cam.matrix_world],shift=[d.shift_x,d.shift_y],
        world=s.world.name, view=s.view_settings.view_transform, look=s.view_settings.look,
        exposure=s.view_settings.exposure, tanks=not tanks.exclude,size=[r.resolution_x,r.resolution_y],
        lights=hashlib.sha256(json.dumps(lampdata,sort_keys=True).encode()).hexdigest())
    if mode!='inside':
        setup['sky']=[sky.default_value,*[list(q.color) for q in grad]]
    r.filepath=str(target)
    bpy.ops.render.render(write_still=True)
    target.with_suffix('.json').write_text(json.dumps(dict(source=sig,recipe=setup,sha256=sha(target),script=sha(Path(__file__))),indent=1)+'\n')
    if mode=='inside' and key in ('sun','touchSun','panSun'):
        light=s.objects['T01 cabin daylight']
        bpy.data.objects.remove(light,do_unlink=True)
assert sha(source)==sig
