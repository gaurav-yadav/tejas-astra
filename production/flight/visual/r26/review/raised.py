"""Explicit raised pilot perspective. The existing camera name 'high'
belongs to a historical exterior orthographic view. Avoid this ambiguity.
"""
from pathlib import Path
import sys
shared=Path(__file__).with_name('see.py')
template=shared.read_text()
init=template.split('for k in jobs:')[0].replace("['panel:373']","['wheel:145']")
exec(compile(init,str(shared),'exec'))
assert not jobs
label='raisedEye'
assert label not in c.views.ORTHO
c.views.LOOKS[label]=(0,-33,66)
frame=373
s.frame_set(frame)
illumination=light(label)
s.camera=cam
d=cam.data
d.sensor_fit='HORIZONTAL'
d.sensor_width=36
d.shift_x=d.shift_y=0
r.resolution_x=c.width
r.resolution_y=c.width*9//16
c.views.aim(cam,label)
cam.location=Vector(c.views.EYE)+Vector((0,0,.048))
bpy.context.view_layer.update()
mat=root.matrix_world.inverted()@cam.matrix_world
assert d.type=='PERSP'and abs(mat.translation.z-c.views.EYE[2]-.048)<1.e-5
assert abs(d.lens-18/math.tan(math.radians(33)))<1.e-5
file=out/f'high-{frame:04d}.png'
r.filepath=str(file)
bpy.ops.render.render(write_still=True)
record=dict(source=c.info['sha256'],image=sha(file),lens='high',aim=label,frame=frame,light=illumination,
    samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],projection=d.type,
    transform=[list(row) for row in mat],lens_mm=d.lens,shift=[0,0],span=None,
    capture=sha(__file__),shared=sha(shared),base=sha(c.__file__),eyes=sha(c.views.__file__))
file.with_suffix('.json').write_text(json.dumps(record,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
