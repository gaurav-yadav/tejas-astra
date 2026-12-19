"""Inspect the saved vacant seat at a head-down glance, close and from
outside. Temporary perspective cameras only. The open views are not the
pilot eye. Light presets from the earlier panel comparison."""
from pathlib import Path
from mathutils import Vector
p=Path('production/flight/visual/r26/review/see.py')
src=p.read_text().replace("['panel:373']","['wheel:145']")
observations={
 'down':(1,(2.913,0,2.681),(3.041,0,2.252),76.,'day'),
 'glance':(373,(2.913,0,2.681),(3.259,.028,2.285),85.,'day'),
 'shadeSeat':(373,(2.913,0,2.681),(3.041,0,2.252),76.,'dark'),
 'openLeft':(73,(3.847,.979,3.287),(2.831,.017,2.506),38.,'day'),
 'openRight':(73,(3.65,-.86,3.376),(2.836,-.017,2.468),39.,'sweepR'),
 'over':(73,(3.258,.075,3.482),(2.928,0,2.41),44.,'day'),
 'pad':(73,(3.349,.365,2.979),(2.788,.08,2.672),30.,'sweepL'),
 'buckle':(73,(3.381,-.178,2.745),(2.881,-.012,2.488),39.,'day'),
 'seatpan':(73,(3.01,.059,2.94),(3.021,0,2.249),48.,'day'),
 'seatSun':(73,(3.01,.059,2.94),(3.021,0,2.249),48.,'sweepR'),
 'bankL':(73,(3.16,.209,2.842),(2.914,.119,2.414),28.,'day'),
 'bankR':(73,(3.16,-.209,2.842),(2.914,-.119,2.414),28.,'day')}
initial=src.split('for k in jobs:')[0]
exec(compile(initial,str(p),'exec'))
for k in jobs:
    f,eye,target,hfov,cue=observations[k]
    s.frame_set(f)
    illumination=light(cue)
    dest=out/f'{k}-{f:04d}.png'
    s.camera=cam
    cam.data.type='PERSP'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    cam.data.shift_x=cam.data.shift_y=0
    cam.location=eye
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=18/math.tan(math.radians(hfov*.5))
    bpy.context.view_layer.update()
    r.resolution_x=c.width
    r.resolution_y=c.width*9//16
    mat=root.matrix_world.inverted()@cam.matrix_world
    assert (mat.translation-Vector(eye)).length<1.e-5
    r.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
    d=dict(source=c.info['sha256'],image=sha(dest),lens=k,frame=f,light=illumination,
        samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=cam.data.type,
        transform=[list(row)for row in mat],lens_mm=cam.data.lens,hfov=hfov,eye=eye,focus=target,
        seated=eye==tuple(c.views.EYE),capture=sha(__file__),lighting=sha(p),base=sha(c.__file__))
    dest.with_suffix('.json').write_text(json.dumps(d,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
