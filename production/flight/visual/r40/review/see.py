"""Matched grip, screen and panel views on saved 39/40. The optional
artwork substitution is a layout audition, in memory on 39 only. It
is recorded in the metadata. The regular before and after use the
respective packed images on the actual models without substitutions.
"""
from pathlib import Path
from mathutils import Vector as V
from types import ModuleType
import bpy,sys,math,json,hashlib
base=Path('production/flight/motion/capture.py')
c=ModuleType('capture')
c.__file__=str(base)
exec(compile(base.read_text().split('\nfor job in jobs:')[0],str(base),'exec'),c.__dict__)
s,root,cam,r,sha=c.s,c.root,c.cam,c.r,c.sha
cam.data.sensor_fit='HORIZONTAL'
cam.data.sensor_width=36.
cam.data.type='PERSP'
current=c.info['revision']
assert current in ('mac-visual-r39','mac-visual-r40')
centre=s.objects['SM_TJ_In_Display_centre']
tile=centre.material_slots[0].material.node_tree.nodes['Study 02 • Film']
stored=tile.image
digest=lambda im:hashlib.sha256(im.packed_file.data).hexdigest()
assert digest(stored)==json.loads(c.source.with_name('reopen.json').read_text())['packed'][stored.name]
options={'packed':stored}
offsets={'centre':(0,0,0),'lower':(0,0,-.028),'higher':(0,0,.028),
    'low':(0,0,-.052),'left':(0,.067,.012),'right':(0,-.067,.012),
    'lowL':(0,.067,-.052),'lowR':(0,-.067,-.052)}
c.views.LOOKS.update(near=(0,-35,26),flying=(0,-24,70),chin=(0,-24,68))
env=[n.inputs[1]for n in c.haze.node_tree.nodes if n.type=='BACKGROUND']
env.extend(n.inputs[1]for m in bpy.data.materials if m.name.startswith('Review · ')and m.use_nodes
        for n in m.node_tree.nodes if n.type=='EMISSION')
levels=[q.default_value for q in env]
def stage(light):
    c.light(True,False)
    assert light in ('day','dim')
    gain=.207 if light=='dim' else 1.
    for name,(power,_) in c.lights.items():s.objects[name].data.energy=power*gain
    for q,v in zip(env,levels):q.default_value=v*gain
def pose(view,eye):
    c.views.aim(cam,view)
    cam.location=V(c.views.EYE)+V(offsets[eye])
    r.resolution_y=c.width*9//16
    if view=='near':
        # An inspection camera aimed at the centre from each eye.
        # Preserve translation. This is a zoom, not the forward field.
        a=sum((root.matrix_world.inverted()@centre.matrix_world@v.co for v in centre.data.vertices),V())*.25
        cam.rotation_euler=(a-cam.location).to_track_quat('-Z','Y').to_euler()
        r.resolution_y=c.width
def take(item):
    opt,view,eye,light,when=item.split(':')
    f=int(when)
    out=c.out/(item.replace(':','-')+'.png')
    meta=out.with_suffix('.json')
    if opt not in options:
        assert current=='mac-visual-r39'and opt in ('strip','column')
        path=Path('.research/mac-visual-r40')/('art-'+opt)
        sheet=json.loads((path/'manifest.json').read_text())['centre']
        img=bpy.data.images.load(str(path/'centre.png'),check_existing=False)
        img.pack()
        assert sheet['sha256']==digest(img) and list(img.size)==list(stored.size)
        options[opt]=img
    tile.image=options[opt]
    s.frame_set(f)
    s.camera=cam
    stage(light)
    pose(view,eye)
    bpy.context.view_layer.update()
    record=dict(source=c.info['sha256'],layout=opt,art=digest(tile.image),
        samples=s.cycles.samples,view=view,eye=eye,offset=offsets[eye],light=light,frame=f,
        size=[r.resolution_x,r.resolution_y],projection=cam.data.type,lens=cam.data.lens,
        transform=[list(row)for row in root.matrix_world.inverted()@cam.matrix_world],
        setup=sha(base),capture=sha(__file__),reference=sha(c.views.__file__))
    if meta.exists():
        old=json.loads(meta.read_text())
        assert old.pop('image')==sha(out) and old==json.loads(json.dumps(record))
        return
    r.filepath=str(out)
    bpy.ops.render.render(write_still=True)
    record['image']=sha(out)
    with meta.open('x')as fp:json.dump(record,fp,indent=1);fp.write('\n')
for arg in c.jobs:take(arg)
assert sha(c.source)==c.info['sha256']
