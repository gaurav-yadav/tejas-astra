"""Photograph a saved Mac study or its parent, in a disposable background process.
-- 02 review final day pilot wholeR     creates new final evidence
-- 02 look preview day pilot          writes a scratch preview
The number identifies the study. Render resolution, exposure, lighting, camera
and visibility are recorded. The original Blender file is never saved here.
"""
from pathlib import Path
from math import radians, atan2, tan, cos, sin
import bpy, hashlib, json, re, sys, time, numpy as np
from mathutils import Vector, Matrix, Quaternion

root = Path.cwd()
sys.path.insert(0, str(root / 'production/flight/cockpit'))
import views
source = Path(bpy.data.filepath)
code, tag, quality, light, *jobs=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'\d\d',code) and 2<=int(code)<=10
ev=root/'production/evidence'
review=ev/('mac-visual-r'+code)
scratch=root/'.research'/review.name
prior='%02d'%(int(code)-1)
parent=ev/('mac-visual-r'+prior)/('Tejas-Mk1-visual-r'+prior+'.blend')
parent_hash=json.loads((parent.parent/'study.json').read_text())['sha256']
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.background and sha(parent) == parent_hash
assert quality in {'preview', 'medium', 'final','high'} and light in {'day', 'shade', 'rake'} and jobs
assert re.fullmatch('[a-z0-9-]+', tag)
publish = tag == 'review'
folder = review if publish else scratch / 'frames' / tag
before = source == parent
version = 'v'+(prior if before else code)
if publish:
    assert quality in {'medium','final','high'} and (before or source.parent == review)
else:
    assert before or scratch in source.parents or source.parent == review
if not before:
    record = json.loads((source.parent/'study.json').read_text())
    assert record['direct_parent_sha256'] == parent_hash
    assert source.name == record['file'] and sha(source) == record['sha256']
digest = sha(source)
dest = folder / version
dest.mkdir(parents=True, exist_ok=True)

# The installed eye, angle and test readings come directly from cockpit r04.
# Extra inside viewpoints are translated in aircraft coordinates for inspection.
inside = {
    'b1': ((3.308,-.388,2.702),(2.49,-.065,2.64),43,1640,1016),
    'innerL': ((3.242,.326,2.765),(2.48,.045,2.638),48,1640,1016),
    'rearArc': ((2.89,-.308,2.81),(2.339,-.135,2.608),40,1464,1120),
    'pilot': (views.EYE, None, 92, 1920, 1080),
    'bezel': ((3.052, -.008, 2.509), (3.394, -.15, 2.369), 44, 1536, 1080),
    'grip': ((2.986, .152, 2.470), (3.235, -.001, 2.304), 42, 1504, 1056),
    'bowR': ((2.936, .015, 2.605), (3.408, -.343, 2.494), 41, 1536, 968),
    'bowL': ((2.936, -.015, 2.605), (3.408, .343, 2.494), 41, 1536, 968),
}
# Directions point FROM the subject TO the camera. Both sides are real.
# The two whole views retain the P5-r04 parked-quarter framing.
outside = {
    'wholeR': ((.593, -1, .251), (-.332, 0, 1.897), 14.27, 2176, 1144),
    'wholeL': ((.628, 1, .25), (-.313, 0, 1.887), 14.27, 2176, 1144),
    'nose': ((.861, -.90, .191), (2.746, 0, .627), 1.48, 1440, 1280),
    'noseL': ((.48, 1, .104), (2.76, 0, .72), 1.65, 1440, 1280),
    'mainR': ((.711, -1, .105), (-1.433, -1.25, .742), 2.115, 1640, 1152),
    'mainL': ((.711, 1, .105), (-1.433, 1.25, .742), 2.115, 1640, 1152),
    'shoulderR': ((.385, -1, .305), (3.14, -.364, 2.035), 7.73, 1920, 1016),
    'shoulderL': ((.385, 1, .305), (3.14, .364, 2.035), 7.73, 1920, 1016),
    'cheekR': ((-.198,-1,.397),(1.67,-.79,2.066),3.85,1632,970),
    'cheekL': ((-.198,1,.397),(1.67,.79,2.066),3.85,1632,970),
    'canopyR': ((.243,-1,.221),(3.06,-.13,2.53),3.53,1568,928),
    'canopyL': ((.243,1,.221),(3.06,.13,2.53),3.53,1568,928),
    'top': ((-.14,-.369,.946),(-.11,-.81,1.38),15.20,1824,1176),
    'flight': ((.756,-1,.404),(-.484,0,2.135),13.63,1920,1080),
}
outside.update({
 'openSideR':((.31,-1,.20),(2.676,0,2.666),1.32,1504,952),
 'openSideL':((.31,1,.20),(2.676,0,2.666),1.32,1504,952),
 'seatL':((-.10,1,.146),(2.677,0,2.658),1.078,1380,970),
 'seatR':((-.10,-1,.146),(2.677,0,2.658),1.078,1380,970),
 'singh':((.323, .945,-.078),(2.47,0,2.652),1.024,1380,934),
 'aw':((.19,-1,.02),(2.48,-.017,2.681),1.028,1380,934),
 'lipR':((.29,-1,.115),(-1.54,-1.48,.434),.89,1232,1024),
 'lipL':((.29,1,.115),(-1.54,1.48,.434),.89,1232,1024),
 'rootR':((.035,-1,.128),(1.264,-.85,2.267),2.22,1620,860),
 'rootL':((.035,1,.128),(1.264,.85,2.267),2.22,1620,860)})
# Rear cover and seat are held out of the alignment. Some rear inspection
# directions are intentionally chosen to expose an otherwise hidden edge.
outside.update({
    'aftR':((-.82,-1,.241),(-4.637,-.537,2.099),4.96,1744,1016),
    'aftL':((-.82,1,.241),(-4.637,.537,2.099),4.96,1744,1016),
    'tail':((-1,-.229,.182),(-5.868,-.08,2.104),2.51,1592,1040),
    'slotLowR':((.24,-1,-.02),(1.064,-.785,2.276),1.71,1520,736),
    'slotLowL':((.24,1,-.02),(1.064,.785,2.276),1.71,1520,736),
    'lipsL':((.91,1,.028),(1.897,1.092,1.789),2.411,1632,962),
    'lipsR':((.91,-1,.028),(1.897,-1.092,1.789),2.411,1632,962),
    'profileR':((0,-1,0),(0,0,2.18),14.32,2240,848),
    'profileL':((0,1,0),(0,0,2.18),14.32,2240,848),
    'plan':((.0001,0,1),(-.025,0.,2.12),14.39,2100,1364),
    'front':((1,.0001,.018),(-.08,0,2.175),8.963,2048,1120),
    'belly':((.0001,0,-1),(-.025,0.,1.12),14.39,2100,1364),
    'downL':((.378,1,-.543),(.734,0,1.11),7.83,1792,864),
    'downR':((.378,-1,-.543),(.734,0,1.11),7.83,1792,864),
    'wellL':((.769,.517,-.703),(-1.333,.777,1.248),3.04,1656,1160),
    'wellR':((.769,-.517,-.703),(-1.333,-.777,1.248),3.04,1656,1160),
    'frontWell':((.093,-.548,-1),(3.15,0,1.159),3.36,1656,1072),
    'innerHubL':((.386,-.713,-.391),(-1.514,1.352,.555),1.62,1536,1144),
    'innerHubR':((.386,.713,-.391),(-1.514,-1.352,.555),1.62,1536,1144),
    'plateL':((1,.333,-.028),(-1.337,.92,.976),2.68,1544,1144),
    'plateR':((1,-.333,-.028),(-1.337,-.92,.976),2.68,1544,1144),
    'stance':((1,-.08,.121),(.251,.014,.945),4.81,1776,968),
    'floor':((.23,.762,-1),(.83,0,1.176),7.77,1888,1104),
    'rimK':((.574,-1,-.084),(2.982,-.04,2.73),2.323,1692,1128),
    'walk':((.958,.392,.25),(-.436,0,2.035),10.09,2120,1150),
    'openSeat':((.482,.698,.835),(2.852,.026,2.535),1.745,1632,1152),
    'openBanks':((-.48,.293,1),(3.168,.044,2.451),1.016,1620,1140)})
# Perspectives from the earlier matched study. The two fixed bow fits use the
# original shift, film roll and crop. Camera rotations are in aircraft coordinates.
extra={
    'bengaluru':((7.224154,1.556010,2.078276),-157.103137,7.995264,2.289372,26.542034,(-.07629032,.08788390),1536,1233),
    'guide17':((8.804319,-2.651326,1.615876),153.268308,9.856663,-7.299827,29.202226,(-.11811135,-.01380643),1392,972),
    'bengaluruL':((7.980183,12.343978,1.933802),-111.567125,2.918733,-1.587209,15.557368,(-.07455434,-.00703352),1600,896),
    'layout':((2.902,0,2.542),0,-7.4,0,94,(0,0),1920,1080),
    'depth':((2.923,.179,2.598),-21,-15,1,84,(0,0),1920,1080),
    'hud':((2.661,-.135,2.845),-.96,-3.99,-3.46,97.62,(0,0),1920,1080),
    'webbing':((3.277,.14,2.672),-157,-21,0,81,(0,0),1696,954),
    'headbox':((3.315,-.26,2.699),154,-1.5,0,72,(0,0),1696,954),
    'trimL':((3.112,.287,2.722),-39,-12,0,59,(0,0),1696,954),
    'trimR':((3.112,-.287,2.722),39,-12,0,59,(0,0),1696,954)}
outer_extra={'bengaluru','bengaluruL','guide17'}
offsets={k:(a,b,c) for k,a,b,c in [('offsetR','turn-R',-.055,0),('offsetL','turn-L',.055,0),
            ('leftEye','forward',.055,0),('rightEye','forward',-.055,0),
            ('upperEye','forward',0,.028),('lowerEye','forward',0,-.028)]}
open_views={'bengaluru','guide17','seatL','seatR','rimK','b1','rearArc','innerL','openSideL','openSideR','openSeat','openBanks'}
# Approximate registration to real LA-5018 views. Wheel, root and vent
# positions were held out of the fit. See the review for image-space errors.
registered = {
    'hal': ([[-0.980442999318081, 0.196803107554457, -0.000248887673783084], [0.0014199146787305644, 0.008338405816100933, 0.9999642267755138], [0.19679814259913753, 0.9804075723113092, -0.008454775229105694]], 15.727972420897327, 2304, 840),
    'bank': ([[-0.6349105308238733, 0.4871170863555224, 0.5996712116063718], [-0.011307870349838878, -0.7819633242682906, 0.6232218638393838], [0.7725029125622107, 0.3889091200779312, 0.5019850061536805]], 11.703086528814305, 1920, 1280),
}
# Preserve the P5-r04 camera fits with their known residuals.
photo_views=json.loads((ev/'P5-r04/registration.json').read_text())['views']
cabins=json.loads((ev/'mac-visual-r02/registration.json').read_text())['views']
cabin_fits={'portJ':cabins['J0'],'portL':cabins['L0']}
paired={'tanksR':'wholeR','tanksL':'wholeL','v08tanks':'v08','tankFlight':'flight','tankPlan':'plan','tankBelly':'belly'}
# A suffix like @289 photographs the existing pose. No keys are inserted.
def split_job(job):
    parts=job.split('@')
    assert len(parts) in {1,2}
    frame=int(parts[1]) if len(parts)>1 else None
    if frame is not None:assert 1<=frame<=601
    k=parts[0]
    assert k in set(inside)|set(outside)|set(extra)|set(offsets)|set(views.LOOKS)|set(registered)|set(paired)|set(photo_views)|set(cabin_fits),k
    return k,frame
for item in jobs:split_job(item)
def profiles(key):
    # Keep the P5 two-point nose and rim similarity fit for gear checks.
    data=photo_views[key]
    n,e=map(np.asarray,(data['picks']['nose'],data['picks']['rim']))
    _,_,w,h=data['crop']
    def basis(v,hand):
        u=v/np.linalg.norm(v)
        return np.stack([u,hand*np.array([-u[1],u[0]])],axis=1)
    tip=np.array([6.6,1.73])
    delta=np.array([-6.58,2.02])-tip
    scale=np.linalg.norm(e-n)/np.linalg.norm(delta)
    trans=scale*basis(e-n,-1 if n[0]>e[0]else 1)@basis(delta,1).T
    shift=n-trans@tip
    mat=np.column_stack((trans[:,0],np.zeros(2),trans[:,1]))
    right,up=Vector(mat[0]/scale),Vector(-mat[1]/scale)
    return dict(span=w/scale,right=right,up=up,direction=right.cross(up),
        target=right*((w*.5-shift[0])/scale)+up*((shift[1]-h*.5)/scale),crop=data['crop'])
s = bpy.context.scene
s.frame_set(1)
tanks = bpy.context.view_layer.layer_collection.children['01  •  Tejas Mk1'].children['10  |  Tank pair']
assert tanks.exclude
eye = s.camera
assert eye.name == 'Review • Eye' and eye.parent == s.objects['TJ • Root']
sweep = s.objects['Studio • matte sweep']
sweep.animation_data_clear()  # Only in this disposable render process.
stage = bpy.data.collections[views.STAGE]
runway = s.world
studio = bpy.data.worlds['Studio • cool horizon']
lights = {o.name: (o.data.energy, tuple(o.data.color)) for o in s.objects if o.type == 'LIGHT'}
sun_data = bpy.data.lights.new('Capture · sun', 'SUN')
sun = bpy.data.objects.new('Capture · sun', sun_data)
s.collection.objects.link(sun)
sun.rotation_euler = Vector((-.65, .84, -1.02)).to_track_quat('-Z','Y').to_euler()
sky_data = bpy.data.lights.new('Capture · window', 'AREA')
window = bpy.data.objects.new('Capture · window', sky_data)
s.collection.objects.link(window)
window.parent = eye.parent
window.location = (3.062, .274, 2.736)
window.rotation_euler = (Vector((3.291, -.024, 2.31))-window.location).to_track_quat('-Z','Y').to_euler()
sky_data.shape = 'RECTANGLE'
sky_data.size,sky_data.size_y = .485,.115
sky_data.color = (1,.975,.93)
sun_data.angle = radians(4)
sun_data.color = (1.0, .951, .871)
r = s.render
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.resolution_percentage = 100
r.film_transparent = False
r.use_motion_blur = False
r.use_persistent_data = True
s.cycles.use_denoising = True
s.cycles.seed = 5
s.cycles.use_animated_seed = False
s.cycles.adaptive_threshold = .022 if quality == 'final' else .05
# Leave view transform, look, exposure, camera optics and raw colours fixed.
def light_for(interior):
    stage.hide_render = not interior
    s.world = runway if interior else studio
    for name, (energy, colour) in lights.items():
        ob = s.objects[name]
        ob.data.energy, ob.data.color = energy, colour
        if not interior:
            if name == 'Key':
                ob.data.color = (1, .975, .942)
                ob.data.energy = 907
            if name == 'Fill':
                ob.data.energy = 421
        if light == 'shade':
            ob.data.energy *= .235 if interior else .35
    if light == 'rake':
        assert not interior
        s.objects['Key'].data.energy = 180
        s.objects['Review • long white card'].data.energy = 1880
        s.objects['Review • rim'].data.energy = 570
    sun_data.energy = (0.0 if interior else 1.54) if light == 'day' else 0.
    if interior:
        runway.node_tree.nodes['Background'].inputs[1].default_value = .348 * (.38 if light == 'shade' else 1.)
    else:
        studio.node_tree.nodes['Background'].inputs[1].default_value = {'day':.46,'shade':.504,'rake':.225}[light]
        grad = studio.node_tree.nodes['Studio falloff'].color_ramp
        grad.elements[0].color, grad.elements[1].color = ((.50,.625,.76,1),(.123,.225,.34,1)) if light=='day' else ((.196,.259,.32,1),(.064,.098,.138,1))

def setup(key):
    # Only in the disposable capture scene. No assembly, geometry or file edits.
    key,pose=split_job(key)
    if tanks.exclude == (key in paired):
        tanks.exclude = key not in paired
        bpy.context.view_layer.update()
    key = paired.get(key,key)
    gaze=key in views.LOOKS or key in offsets or key=='pilot'
    interior = (key in inside or key in extra or gaze) and key not in outer_extra
    frame = 337 if key in {'top','flight','bank','belly','plan','v03','v04','event'} else 1
    if key in open_views:frame=73
    if key in {'wellL','wellR','frontWell','downL','downR','pf','floor'}:frame=241
    if pose is not None:frame=pose
    s.frame_set(frame)
    light_for(interior)
    # On the two photograph registrations use a restrained environment and
    # a single strong direction. These are lighting hypotheses for the pair.
    sun.rotation_euler = Vector((-.65,.84,-1.02)).to_track_quat('-Z','Y').to_euler()
    sun_data.angle = radians(4)
    if key in registered:
        assert light=='day'
        bank=key=='bank'
        for name in lights:
            s.objects[name].data.energy *= .15 if bank else .24
        studio.node_tree.nodes['Background'].inputs[1].default_value = .825 if bank else .88
        # Neutral sky and warm bounce for the apron shot. Both builds use
        # these same values. The real photos have unknown exposure and grading.
        grad = studio.node_tree.nodes['Studio falloff'].color_ramp
        grad.elements[0].color, grad.elements[1].color = (
            ((.591,.665,.727,1),(.21,.238,.292,1)) if bank else
            ((.62,.635,.624,1),(.284,.258,.225,1)))
        sun.rotation_euler = Vector((-.46,1.56,-.966) if bank else (-1.31,.51,-1.55)).to_track_quat('-Z','Y').to_euler()
        sun_data.energy = 4.72 if bank else 3.21
        sun_data.angle = radians(1.2 if bank else 2.5)
    # Stock r04 cockpit lighting at eye level. A window bounce for the detail lenses.
    sky_data.energy = (2.86 if light == 'day' else 1.125) if interior and not gaze and key not in extra else 0.
    sweep.hide_render = interior or frame not in {1,601} or key in {'singh','slotLowR','slotLowL','profileR','profileL','nw','rimK','innerHubR','innerHubL','plateL','plateR','portJ','portL','guide17','bengaluru','bengaluruL','v08','v09','v05','v06','v01','v02','v07'}
    sweep.location.z = 0
    d = eye.data
    d.sensor_fit = 'HORIZONTAL'
    d.sensor_width = 36
    d.shift_x = d.shift_y = 0
    if gaze:
        goal,dy,dz=offsets.get(key,('forward' if key=='pilot' else key,0,0))
        w,h=views.aim(eye,goal)
        eye.location=Vector(views.EYE)+Vector((0,dy,dz))
        if goal.startswith('turn-'):w,h=1728,972
    elif key in extra:
        origin,yaw,pitch,roll,fov,shift,w,h=extra[key]
        y,p=radians(yaw),radians(pitch)
        direct=Vector((cos(y)*cos(p),sin(y)*cos(p),sin(p)))
        eye.location=origin
        eye.rotation_euler=(direct.to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))).to_euler()
        d.type='PERSP'
        d.lens=18/tan(radians(fov)*.5)
        d.shift_x,d.shift_y=shift
    elif key in cabin_fits:
        data=cabin_fits[key]
        _,_,w,h=data['crop']
        scale=1.5 if key=='portJ' else 3
        w,h=round(w*scale),round(h*scale)
        back=Vector(data['basis'][2])
        d.type,d.ortho_scale='ORTHO',data['span']
        eye.location=Vector(data['target'])+35*back
        eye.rotation_euler=Matrix(data['basis']).transposed().to_euler()
    elif key in photo_views:
        data=profiles(key) if key in {'nw','pf'} else photo_views[key]
        a,b,c,e=data['crop']
        w,h=2*(c-a),2*(e-b)
        back=Vector(data['direction'])
        d.type, d.ortho_scale = 'ORTHO',data['span']
        eye.location = Vector(data['target']) + 35*back
        eye.rotation_euler = Matrix([data['right'],data['up'],data['direction']]).transposed().to_euler()
        sweep.rotation_euler.z = atan2(back.x,-back.y)
    elif key in registered:
        rows,span,w,h = registered[key]
        back=Vector(rows[2])
        eye.rotation_euler = Matrix(rows).transposed().to_euler()
        if key=='hal':
            d.type = 'PERSP'
            d.lens = 36 * 28 / span
            d.shift_x, d.shift_y = [-0.01411086486954469, 0.02132699500611484]
            eye.location = Vector((0,0,2.02)) + back * 28
        else:
            d.type = 'ORTHO'
            d.ortho_scale = span
            eye.location = Vector([-0.22819382168466695, 0.21437347946101729, 2.2050824018166684]) + back * 35
        sweep.rotation_euler.z = atan2(back.x,-back.y)
    elif interior:
        p, q, fov, w, h = inside[key]
        d.type = 'PERSP'
        d.lens = 18/tan(radians(fov)*.5)
        eye.location = p
        eye.rotation_euler = (Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    else:
        vec, target, span, w, h = outside[key]
        d.type = 'ORTHO'
        d.ortho_scale = span
        back = Vector(vec).normalized()
        eye.location = Vector(target) + back * 35
        eye.rotation_euler = (-back).to_track_quat('-Z','Y').to_euler()
        if key in {'plan','belly'}:
            back=Vector((0,0,1 if key=='plan' else -1))
            eye.location=Vector(target)+back*35
            right=Vector((1,0,0))
            eye.rotation_euler=Matrix([right,back.cross(right),back]).transposed().to_euler()
        sweep.rotation_euler.z = atan2(back.x,-back.y)
    if quality == 'preview':
        w,h=round(w*.48),round(h*.48)
        s.cycles.samples = 6
    else:
        s.cycles.samples = 32 if interior else 24
        if quality=='medium':
            w,h=round(w*.8),round(h*.8)
            s.cycles.samples=17 if interior else 14
            s.cycles.adaptive_threshold=.032
        if quality=='high':
            s.cycles.samples=64 if interior else 48
            s.cycles.adaptive_threshold=.015
    r.resolution_x,r.resolution_y = w,h
    bpy.context.view_layer.update()
    return dict(frame=frame, light=light, resolution=[w,h], samples=s.cycles.samples,
                sweep=not sweep.hide_render, clip_start=d.clip_start, world=s.world.name, sun=sun_data.energy, window=sky_data.energy, type=d.type,
                sun_direction=list(sun.rotation_euler), sun_angle=sun_data.angle,
                transform=[list(x) for x in eye.matrix_world], shift=[d.shift_x,d.shift_y],
                span=d.ortho_scale if d.type=='ORTHO' else None,
                lens_mm=d.lens if d.type=='PERSP' else None,
                exposure=s.view_settings.exposure, look=s.view_settings.look,
                background=s.world.node_tree.nodes['Background'].inputs[1].default_value,
                lamps={n:round(s.objects[n].data.energy,4) for n in lights})
batch = dict(source=source.name, sha256=digest, blender=bpy.app.version_string, script=sha(Path(__file__)),quality=quality, photos={})
report = dest/(light+'-'+jobs[0]+'.json')
assert not report.exists()
for key in jobs:
    t = time.monotonic()
    path = dest / (key+'-'+light+'.png')
    assert not path.exists()
    recipe = setup(key)
    if split_job(key)[0] in paired:
        assert not tanks.exclude
        recipe['optional_pair'] = True
    else:
        assert tanks.exclude
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    batch['photos'][path.name] = dict(recipe=recipe, sha256=sha(path), seconds=round(time.monotonic()-t,2))
    print('VIEW',path.name,batch['photos'][path.name]['seconds'],flush=True)
    report.write_text(json.dumps(batch,indent=2)+'\n')
assert sha(source)==digest and sha(parent)==parent_hash
