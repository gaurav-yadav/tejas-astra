"""Perspective port and starboard matches. Use -- root 1216 8 meena singapore v06 v05 aw04 open meena:up:detail meena:down:detail.
All eyes are temporary children of the same aircraft root. Only art
coordinates are used. Full and crop share a projection in source pixels.
"""
from pathlib import Path
from types import ModuleType
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
import bpy,sys,json,math

src=Path('production/flight/motion/capture.py')
# Initialise the historical camera and light definitions without executing
# the older job loop. This study sets its own lens, sensor and image bounds.
c=ModuleType('capture')
c.__file__=str(src)
exec(compile(src.read_text().split('\nfor job in jobs:')[0],str(src),'exec'),c.__dict__)
s,r,cam,sha=c.s,c.r,c.cam,c.sha
source=Path('.research/mac-visual-r39/poses.json')
if not source.exists():source=Path('production/evidence/mac-visual-r39/poses.json')
poses=json.loads(source.read_text())
assert sha(Path(__file__).with_name('angles.py'))==poses['script']
assert c.info['revision'] in ('mac-visual-r36','mac-visual-r37','mac-visual-r38','mac-visual-r39','mac-visual-r40','mac-visual-r41','mac-visual-r42')
assert bpy.app.background and c.root==cam.parent
d=cam.data
s.camera=cam
d.sensor_fit='HORIZONTAL'
d.sensor_width=36.
d.clip_start=.01
d.clip_end=1400.
r.use_persistent_data=True
def shoot(key,tag,mode='weighted'):
    name=key+(''if mode=='weighted'else '-'+mode)+'-'+tag
    data=poses['views'][key]
    f=data['frame']
    s.frame_set(f)
    c.tanks.exclude=not data['tanks']
    p=data['fits'][mode]
    v=p['v']
    assert v[6]>0
    w,h=data['size']
    x,y,dx,dy=([0,0,w,h]if tag=='full'else data['local'])
    r.resolution_x=c.width if tag=='full'else int(c.width*13/19)
    r.resolution_y=2*round(.5*r.resolution_x*dy/dx)
    im=c.out/f'{name}-{f:04d}.png'
    meta=im.with_suffix('.json')
    if meta.exists():
        prev=json.loads(meta.read_text())
        assert prev['image']==sha(im)and prev['poses']==sha(source)
        assert prev['script']==sha(__file__) and prev['source']==c.info['sha256']
        assert prev['size']==[r.resolution_x,r.resolution_y]and prev['samples']==s.cycles.samples
        return
    d.type='PERSP'
    d.lens=36*v[3]*p['range_art']/dx
    d.shift_x=(x+dx/2.-v[4])/dx
    d.shift_y=(v[5]-y-dy/2.)/dx
    cam.location=p['origin']
    cam.rotation_euler=Matrix(p['basis']).transposed().to_euler()
    c.light(False,False)
    c.sun.data.energy=0.
    s.objects['Key'].data.energy=980
    s.objects['Fill'].data.energy=569
    s.objects['Review • rim'].data.energy=311
    grad=c.studio.node_tree.nodes['Studio falloff'].color_ramp.elements
    grad[0].color=(.417,.612,.83,1)
    grad[1].color=(.094,.185,.294,1)
    c.studio.node_tree.nodes['Background'].inputs[1].default_value=.64
    bpy.context.view_layer.update()
    result={}
    for k,(a,b) in p['predicted'].items():
        obj=c.root.matrix_world@V(poses['coordinates'][k])
        q=world_to_camera_view(s,cam,obj)
        sx=dx/r.resolution_x
        px=x+q.x*dx
        py=y+dy*.5+(.5-q.y)*r.resolution_y*sx
        result[k]=math.hypot(px-a,py-b)
    assert max(result.values())<.14,(key,result)
    r.filepath=str(im)
    bpy.ops.render.render(write_still=True)
    rec=dict(source=c.info['sha256'],image=sha(im),size=[r.resolution_x,r.resolution_y],
        frame=f,light='studio',mode=mode,projection=d.type,span=[x,y,dx,dy],key=key,view=tag,samples=s.cycles.samples,
        shift=[d.shift_x,d.shift_y],art_lens=d.lens,transform=[list(row)for row in c.root.matrix_world.inverted()@cam.matrix_world],
        tanks=not c.tanks.exclude,poses=sha(source),max_camera_transfer_native_px=max(result.values()),setup=sha(src),script=sha(__file__))
    meta.write_text(json.dumps(rec,indent=1)+'\n')
for job in c.jobs:
    parts=job.split(':')
    mode=parts[1] if len(parts)>1 else 'weighted'
    for tag in parts[2:]or ('detail','full'):shoot(parts[0],tag,mode)
assert sha(c.source)==c.info['sha256']
