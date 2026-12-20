"""Studio views of the saved study. Ground-registered takes keep the camera
and the concrete at constant world heights. Other lenses follow the fuselage.
No changes to the file. -- tag 1216 8 normalR:1 taxiL:193-217 ..."""
from pathlib import Path
import sys, json, math, hashlib
import bpy
from mathutils import Vector
stage=Path('production/flight/visual/r14/review/track.py')
assert hashlib.sha256(stage.read_bytes()).hexdigest()=='4f18ebb3855acfd1db74d505d5f28ab572eb09c4bf1042bf5cd8464a29d92de9'
exec(compile(stage.read_text().split('for job in jobs:')[0],str(stage),'exec'))
c.lenses.update(top=((0,0,1),(.06,0,2.44),15.46),nose=((1,0,.049),(-.50,0,2.16),10.66),
    six=((-1,0,.061),(-1,0,2.22),10.49),keel=((-1,.06,-.498),(-1.1,0,1.73),10.20),
    tailFace=((-1,.0,.042),(-5.44,0,3.67),4.07))
for side,v in [('L',1),('R',-1)]:
    spec=dict(normal=((0,v,0),(.10,0,2.16),14.76),
        taxi=((.218,v,.085),(.39,-.22,1.174),7.32),
        three=((1,v*.81,.277),(-.493,0,1.974),13.625),
        aft=((-1,v*.785,.288),(-.24,0,2.25),13.92),
        high=((-1,v*.66,.483),(-.151,0,1.79),14.20),
        back=((-1,v*.665,.05),(-.31,0,1.928),13.99),
        low=((.21,v,-.328),(.62,0,1.290),7.464),
        fin=((.053,v,.032),(-5.295,v*.015,3.614),4.50),
        cap=((1,v*.89,.21),(-5.918,0,4.392),1.89),
        edge=((-1,v*.454,.213),(-5.719,v*.10,3.88),4.0),
        wheelSide=((.53,v,.153),(-1.424,v*1.17,.718),2.86),
        nosePair=((.65,v,.165),(2.749,v*.01,.747),2.73))
    for k,q in spec.items():c.lenses[k+side]=q
for entry in jobs:
    view,frames=entry.split(':')
    k=view.rstrip('+!')
    grounded=k.startswith(('taxi','normal','back','wheelSide','nosePair','three','aft','nose','six'))
    c.cam.parent=None if grounded else root
    for token in frames.split(','):
        limits=list(map(int,token.split('-')))
        for f in range(limits[0],limits[-1]+1):
            s.frame_set(f)
            track.hide_render=not grounded
            ang=s.objects['CTRL_TJ_MainWheel_R'].rotation_euler.y
            track.location.x=-.347594*ang
            bpy.context.view_layer.update()
            assert abs((track.matrix_world@mesh.vertices[0].co).z)<.000001
            c.capture(view,f)
            file=c.out/(view.replace('+','Pair').replace('!','Rake')+f'-{f:04d}.json')
            info=json.loads(file.read_text())
            assert info['source']==c.info['sha256'] and info['image']==c.sha(file.with_suffix('.png'))
            if 'anchor'in info:
                assert info['wrapper']==c.sha(__file__)
                continue
            info.update(wrapper=c.sha(__file__),stage=c.sha(stage),anchor='floor'if grounded else 'body',
                world_camera=[list(row)for row in c.cam.matrix_world],
                root_z=root.location.z,angle=ang,floor=0 if grounded else None)
            file.write_text(json.dumps(info,indent=1)+'\n')
assert c.sha(c.source)==c.info['sha256']
