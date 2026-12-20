"""Temporary underside inspection of both main covers. Same fixed
camera relative to the fuselage in both lights. Timeline and saved art unchanged.
Usage -- bays 960 5 valley:295-315,491-511 valleyAlt:295-315,491-511
"""
from pathlib import Path
import sys,json,bpy
start=sys.argv.index('--')+4
queue=sys.argv[start:]
sys.argv[start:]=['wheel:145']
sys.path.insert(0,str(Path.cwd()/'production/flight/motion'))
import capture as c
c.r.use_persistent_data=False
assert c.info['revision']=='mac-visual-r24'
c.lenses['valley']=((.346,0.,-1.),(-1.105,0,1.353),5.49)
c.lenses['lit']=((.406,1,-.545),(-.029,-.231,1.445),13.98)
c.lenses['return']=((.406,-1,-.545),(-.029,.231,1.445),13.98)
c.lenses['valleyAlt']=c.lenses['valley']
from mathutils import Vector
import math
previous=c.light
def set_lights(inside,raking):
    previous(inside,raking)
    if key=='valleyAlt':
        # A low temporary warm card rakes across the underside from the right.
        c.sun.rotation_euler=Vector((.22,.92,.42)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.angle=math.radians(9)
        c.sun.data.energy=3.25
    else:
        c.sun.rotation_euler=Vector((-.65,.84,-1.02)).to_track_quat('-Z','Y').to_euler()
        c.sun.data.angle=math.radians(4)
c.light=set_lights
for task in queue:
    key,numbers=task.split(':')
    for interval in numbers.split(','):
        span=list(map(int,interval.split('-')))
        for f in range(span[0],span[-1]+1):
            c.s.frame_set(f)
            assert 241<=f<=565
            c.capture(key,f)
            path=c.out/(key.replace('!','Rake')+f'-{f:04d}.json')
            data=json.loads(path.read_text())
            assert data['image']==c.sha(path.with_suffix('.png'))and data['source']==c.info['sha256']
            assert data['size']==[c.width,c.width*9//16]and data['samples']==c.s.cycles.samples
            assert c.s.frame_current==f and not data['tanks']
            if 'wrapper'in data:
                assert data['wrapper']==c.sha(__file__)
                continue
            data.update(wrapper=c.sha(__file__),ctrl={},studio='low cross-light'if key=='valleyAlt'else 'day',
                sun=dict(power=c.sun.data.energy,angle=c.sun.data.angle,rotation=list(c.sun.rotation_euler)))
            for role in ['MainSupport','MainLeaf']:
                for hand in 'LR':
                    name=role+'_'+hand
                    ob=c.s.objects['CTRL_TJ_'+name]
                    data['ctrl'][name]=[list(row)for row in c.root.matrix_world.inverted()@ob.matrix_world]
            path.write_text(json.dumps(data,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
