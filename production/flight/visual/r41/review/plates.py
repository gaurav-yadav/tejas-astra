"""Revisit the two shoulders under the original V07/V08 profile fits
and a series of inspection lights. Use -- return 1152 8 v08 v07 acrossL
acrossR ... . The original combined motion sources are left alone.
"""
from pathlib import Path
from mathutils import Vector as V,Matrix
import sys,math,bpy,json
home=Path('production/flight')
sys.path.insert(0,str((home/'motion').resolve()))
idx=sys.argv.index('--')+4
look=sys.argv[idx:]
from types import ModuleType
c=ModuleType('capture')
source=home/'motion/capture.py'
c.__file__=str(source)
exec(compile(source.read_text().split('\nfor job in jobs:')[0],str(source),'exec'),c.__dict__)
s,cam,r,sha,root=c.s,c.cam,c.r,c.sha,c.root
assert bpy.app.background and c.info['revision'] in ('mac-visual-r40','mac-visual-r41')
r.use_persistent_data=True
source=Path('production/evidence/P5-r04/registration.json')
poses=json.loads(source.read_text())['views']
for key in look:
    f=1
    s.frame_set(f)
    wide=key in ('v07','v08')
    c.tanks.exclude=not wide
    c.light(False,False)
    c.sun.data.energy=0
    s.camera=cam
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0.
    cam.data.sensor_fit='HORIZONTAL'
    x,y=c.width,c.width*9//16
    if wide:
        p=poses[key]
        a,b=V(p['right']).normalized(),V(p['up']).normalized()
        w=a.cross(b).normalized()
        cam.location=V(p['target'])+w*35
        cam.rotation_euler=Matrix((a,b,w)).transposed().to_euler()
        cam.data.ortho_scale=p['span']
        a,b,u,v=p['crop']
        y=2*round(.5*x*(v-b)/(u-a))
    elif key in ('top','both','below','whole','under'):
        direction,focus,span={
            'top':((0,0,1),(1.684,0,2.29),4.82),
            'both':((1,0,0),(2.,0.,1.79),4.61),
            'below':((.58,0,-.85),(2.,0.,1.79),4.42),
            'whole':((.85,-.54,.23),(-.46,0.,2.19),12.66),
            'under':((.124,.003,-1),(1.72,0,1.63),4.26)
        }[key]
        w=V(direction).normalized()
        cam.location=V(focus)+w*35
        cam.rotation_euler=w.to_track_quat('Z','Y').to_euler()
        cam.data.ortho_scale=span
        y=c.width*5//8
    else:
        sign=1 if key.endswith('L')else -1
        k=key[:-1]
        direction,focus,span={
            'side':((-.07,1,-.007),(1.335,1.09,1.907),2.52),
            'across':((.74,.72,-.21),(1.653,.787,1.829),1.829),
            'above':((.50,1,.301),(1.861,.807,2.207),2.82),
            'below':((.55,.91,-.49),(1.594,.784,1.839),2.58),
            'near':((1,.318,.01),(2.148,.808,1.844),1.887),
            'lower':((.976,.41,-.33),(2.13,.781,1.761),1.916),
            'cross':((1,.318,.01),(2.148,.808,1.844),1.887),
            'display':((1,.826,.106),(2.988,.482,2.07),3.553),
            'behind':((.48,1,-.046),(2.113,.78,1.811),1.883),
            'front':((1,.08,.015),(2.103,.801,1.87),2.036),
        }[k]
        a,b,h=direction
        w=V((a,sign*b,h)).normalized()
        cam.location=V((focus[0],sign*focus[1],focus[2]))+w*35
        cam.rotation_euler=w.to_track_quat('Z','Y').to_euler()
        cam.data.ortho_scale=span
        y=c.width*3//4
    grad=c.studio.node_tree.nodes['Studio falloff'].color_ramp.elements
    grad[0].color=(.417,.612,.83,1)
    grad[1].color=(.094,.185,.294,1)
    c.studio.node_tree.nodes['Background'].inputs[1].default_value=.64
    s.objects['Key'].data.energy=980
    s.objects['Fill'].data.energy=569
    s.objects['Review • rim'].data.energy=311
    if key.startswith('cross'):
        c.sun.rotation_euler=V((-.533,-sign*.89,.19)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.angle=math.radians(6)
        c.sun.data.energy=3.2
    bpy.context.view_layer.update()
    path=c.out/f'{key}-{f:04d}.png'
    r.resolution_x,r.resolution_y=x,y
    if path.with_suffix('.json').exists():
        old=json.loads(path.with_suffix('.json').read_text())
        assert old['image']==sha(path)and old['script']==sha(__file__)and old['source']==c.info['sha256']
        assert old['samples']==s.cycles.samples and old['size']==[x,y]
        continue
    r.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    d=dict(source=c.info['sha256'],image=sha(path),lens=key,frame=f,samples=s.cycles.samples,
        projection=cam.data.type,size=[x,y],tanks=not c.tanks.exclude,relative=[list(v)for v in root.matrix_world.inverted()@cam.matrix_world],
        span=cam.data.ortho_scale,light='cross'if key.startswith('cross')else 'studio',script=sha(__file__),setup=sha(c.__file__),
        registration=sha(source)if wide else None)
    path.with_suffix('.json').write_text(json.dumps(d,indent=1)+'\n')
assert sha(c.source)==c.info['sha256']
