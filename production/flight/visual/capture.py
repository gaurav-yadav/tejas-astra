"""Matched Cycles photographs for the Mac finish study.

In a fresh offline process with the source or its branch open, pass
-- <trial-name or 'review'> <preview or final> <day, shade or rake> <views ...>
Only the PNGs and a batch record are written. No camera or light edits are saved.
"""
from pathlib import Path
from math import radians, atan2, tan
import bpy, hashlib, json, re, sys, time
from mathutils import Vector, Matrix

root = Path.cwd()
sys.path.insert(0, str(root / 'production/flight/cockpit'))
import views
source = Path(bpy.data.filepath)
parent = root / 'production/evidence/mac-cockpit-r04/Tejas-Mk1-cockpit-r04.blend'
review = root / 'production/evidence/mac-visual-r01'
scratch = root / '.research/mac-visual-r01'
parent_hash = 'a0ac57f81fc8da9f5ea6333de5decaa6e5e8517f73db2e457972757848294b17'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
assert bpy.app.background and sha(parent) == parent_hash
tag, quality, light, *jobs = sys.argv[sys.argv.index('--')+1:]
assert quality in {'preview', 'final'} and light in {'day', 'shade', 'rake'} and jobs
assert re.fullmatch('[a-z0-9-]+', tag)
publish = tag == 'review'
folder = review if publish else scratch / 'frames' / tag
before = source == parent
version = 'r04' if before else 'v01'
if publish:
    assert quality == 'final' and (before or source.parent == review)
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
# Approximate registration to real LA-5018 views. Wheel, root and vent
# positions were held out of the fit. See the review for image-space errors.
registered = {
    'hal': ([[-0.980442999318081, 0.196803107554457, -0.000248887673783084], [0.0014199146787305644, 0.008338405816100933, 0.9999642267755138], [0.19679814259913753, 0.9804075723113092, -0.008454775229105694]], 15.727972420897327, 2304, 840),
    'bank': ([[-0.6349105308238733, 0.4871170863555224, 0.5996712116063718], [-0.011307870349838878, -0.7819633242682906, 0.6232218638393838], [0.7725029125622107, 0.3889091200779312, 0.5019850061536805]], 11.703086528814305, 1920, 1280),
}
# Reuse the approved right-side fit, including its roll and its residuals.
# Do not solve the camera around the features under review.
profile_file = root / 'production/evidence/P5-r04/registration.json'
v08 = json.loads(profile_file.read_text())['views']['v08']
assert v08['pixel_grid_width']==1010 and v08['crop']==[138,50,1010,464]
paired = {'tanksR':'wholeR','tanksL':'wholeL','v08tanks':'v08'}
assert all(k in inside or k in outside or k in registered or k=='v08' or k in paired for k in jobs)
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
    if tanks.exclude == (key in paired):
        tanks.exclude = key not in paired
        bpy.context.view_layer.update()
    key = paired.get(key,key)
    interior = key in inside
    frame = 337 if key in {'top','flight','bank'} else 1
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
    sky_data.energy = (2.86 if light == 'day' else 1.125) if interior and key != 'pilot' else 0.
    sweep.hide_render = interior or frame != 1
    sweep.location.z = 0
    d = eye.data
    d.sensor_fit = 'HORIZONTAL'
    d.sensor_width = 36
    d.shift_x = d.shift_y = 0
    if key == 'pilot':
        w,h = views.aim(eye,'forward')
    elif key == 'v08':
        w,h = 1744,828
        back = Vector(v08['direction'])
        d.type, d.ortho_scale = 'ORTHO',v08['span']
        eye.location = Vector(v08['target']) + 35*back
        eye.rotation_euler = Matrix([v08['right'],v08['up'],v08['direction']]).transposed().to_euler()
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
        sweep.rotation_euler.z = atan2(back.x,-back.y)
    if quality == 'preview':
        w,h=round(w*.4),round(h*.4)
        s.cycles.samples = 5
    else:
        s.cycles.samples = 32 if interior else 24
    r.resolution_x,r.resolution_y = w,h
    bpy.context.view_layer.update()
    return dict(frame=frame, light=light, resolution=[w,h], samples=s.cycles.samples,
                world=s.world.name, sun=sun_data.energy, window=sky_data.energy, type=d.type,
                sun_direction=list(sun.rotation_euler), sun_angle=sun_data.angle,
                transform=[list(x) for x in eye.matrix_world], shift=[d.shift_x,d.shift_y],
                span=d.ortho_scale if d.type=='ORTHO' else None,
                lens_mm=d.lens if d.type=='PERSP' else None,
                exposure=s.view_settings.exposure, look=s.view_settings.look,
                background=s.world.node_tree.nodes['Background'].inputs[1].default_value,
                lamps={n:round(s.objects[n].data.energy,4) for n in lights})
batch = dict(source=source.name, sha256=digest, blender=bpy.app.version_string, photos={})
report = dest/(light+'-'+jobs[0]+'.json')
assert not report.exists()
for key in jobs:
    t = time.monotonic()
    path = dest / (key+'-'+light+'.png')
    assert not path.exists()
    recipe = setup(key)
    if key in paired:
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
