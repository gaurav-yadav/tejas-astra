"""Hold aircraft frame, display artwork and the position of the provisional
eye. Test two true render resolutions, two light levels and five view angles.
Background Blender on Mac visual 36. After -- use eyes 1280 10 all or
eyes 1920 10 all. The 373 test data are synthetic. No simulator camera.
"""
from pathlib import Path
from mathutils import Vector
from math import radians, tan, cos, sin
import bpy,sys,math,json
i=sys.argv.index('--')+4
which=sys.argv[i:]
assert which
sys.argv[i:]=['wheel:145']
sys.path.insert(0,str(Path('production/flight/motion').resolve()))
import capture as c
from capture import s,r,root,sha,out,views
r.use_persistent_data=True
assert c.info['revision'] in ('mac-visual-r36','mac-visual-r37','mac-visual-r38')
assert c.width in (1280,1920) and c.tanks.exclude
eye=views.EYE
assert eye==(2.913,0,2.681)
field=dict(level=(0,92),forward=(-17,92),look=(-30,92),zoom=(-17,61),panel=(-30,61))
# Match the r26 day/dim difference. Keep the display emissions intact.
subdued=[n.inputs[1]for n in c.haze.node_tree.nodes if n.type=='BACKGROUND']
subdued.extend(n.inputs[1]for m in bpy.data.materials if m.name.startswith('Review · ')and m.use_nodes
    for n in m.node_tree.nodes if n.type=='EMISSION')
levels=[a.default_value for a in subdued]
ld=Path('production/flight/visual/r26/review/see.py')
def stage(gain):
    c.light(True,False)
    for n,(power,_)in c.lights.items():s.objects[n].data.energy=power*gain
    for port,base in zip(subdued,levels):port.default_value=base*gain
    return {n:s.objects[n].data.energy for n in c.lights}
s.camera=cam=c.cabin
assert cam.data.sensor_fit=='HORIZONTAL' and cam.data.sensor_width==36
s.frame_set(373)
assert all(abs(p)<1.e-6 for p in (cam.data.shift_x,cam.data.shift_y))
for lighting,gain in [('day',1.),('dim',.205)]:
    lamps=stage(gain)
    for key,(pitch,hfov)in field.items():
        if 'all' not in which and key not in which and key+'-'+lighting not in which:continue
        dest=out/f'{key}-{lighting}-{c.width}.png'
        record=dest.with_suffix('.json')
        if record.exists():
            old=json.loads(record.read_text())
            assert old['source']==c.info['sha256'] and old['image']==sha(dest)
            assert old['shoot']==sha(__file__) and old['samples']==s.cycles.samples
            continue
        views.LOOKS[key]=(0,pitch,hfov)
        views.aim(cam,key)
        bpy.context.view_layer.update()
        mat=root.matrix_world.inverted()@cam.matrix_world
        assert (mat.translation-Vector(eye)).length<1.e-6
        forward=Vector((cos(radians(pitch)),0,sin(radians(pitch))))
        assert (mat.col[2].xyz+forward).length<1.e-6
        assert abs(math.degrees(2*math.atan(18/cam.data.lens))-hfov)<1.e-4
        r.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
        assert s.frame_current==373 and s.camera==c.cabin and c.tanks.exclude
        d=dict(source=c.info['sha256'],frame=s.frame_current,shoot=sha(__file__),optics=sha(views.__file__),
            capture=sha(c.__file__),light_reference=sha(ld),samples=s.cycles.samples,eye=eye,hfov=hfov,pitch=pitch,
            matrix=[list(row)for row in mat],light=lighting,gain=gain,lamps=lamps,world=s.world.name,
            sensor_width=cam.data.sensor_width,focal_length=cam.data.lens,pixel_aspect=[r.pixel_aspect_x,r.pixel_aspect_y],
            resolution=[r.resolution_x,r.resolution_y],image=sha(dest),key=key)
        record.write_text(json.dumps(d,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
