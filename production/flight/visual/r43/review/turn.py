"""A single uninterrupted eye turn at aircraft pose 373. No aircraft key changes.
Offline Blender invocation after loading either saved file
-- lookturn 864 16 saved 1 121
"""
from pathlib import Path
import sys,math,hashlib,json
from types import ModuleType
from mathutils import Vector as V
import bpy
script=Path(__file__).resolve()
watch=script.with_name('watch.py')
w=ModuleType('static_glass')
w.__file__=str(watch)
exec(compile(watch.read_text().split('\nfor job in c.jobs[1:]:')[0],str(watch),'exec'),w.__dict__)
s,c,r,cam=w.s,w.c,w.r,w.cam
sha=w.sha
assert w.treatment=='saved' and c.tag=='lookturn'
assert c.width==864 and s.cycles.samples==16
start,last=map(int,c.jobs[1:])
assert 1<=start<=last<=121
r.use_persistent_data=True
s.frame_set(373)
# Use the same artificial light and surrounding cards as the hard light stills.
w.setup('glanceR','hard','eye')
eye=V(c.views.EYE)
assert cam.parent==w.root
for i in range(start,last+1):
    t=(i-1)/120
    side=math.cos(t*math.pi)
    yaw=68*side
    tilt=-10-3*(1-side**2)
    delta=(-.020*side**2,.056*side,.010*side**2)
    angles=(yaw,tilt,82)
    c.views.LOOKS['moving']=angles
    c.views.aim(cam,'moving')
    cam.location=eye+V(delta)
    bpy.context.view_layer.update()
    rel=w.root.matrix_world.inverted()@cam.matrix_world
    assert (rel.translation-eye).length<.062 and cam.data.type=='PERSP'
    path=c.out/f'look-{i:04}.png'
    meta=path.with_suffix('.json')
    record=dict(aircraft=c.info['sha256'],material=w.m.name,pose=s.frame_current,
      index=i,trajectory=sha(script),studio=sha(watch),base=sha(w.program),eyes=sha(c.views.__file__),
      samples=s.cycles.samples,size=[r.resolution_x,r.resolution_y],gloss=True,light='hard',
      energy=c.sun.data.energy,world=s.world.name,location=list(cam.location),angles=list(angles),
      camera=[list(row)for row in rel],lens=cam.data.lens)
    if meta.exists():
        assert json.loads(meta.read_text())==dict(record,image=sha(path)),meta
        continue
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    record['image']=sha(path)
    with meta.open('x')as f:json.dump(record,f,indent=1);f.write('\n')
assert sha(c.source)==c.info['sha256']
