"""Additional angles of the saved 36 in its own action.
Use standard cameras and illumination without overrides to geometry.
-- fine36 960 8 highL:349,373,421 lowL:349,373,421 tailR:349,373,421 ...
"""
from pathlib import Path
import sys,math,json,bpy
from types import ModuleType
directory=Path(__file__).resolve().parent
sys.path.insert(0,str(directory))
from cameras import REVISION
program=directory.parent/'capture.py'
c=ModuleType('tipviews')
c.__file__=str(program)
exec(compile(program.read_text().split('\nfor job in jobs:')[0],str(program),'exec'),c.__dict__)
assert c.info['sha256']==REVISION
for side,y in [('L',1),('R',-1)]:
    c.lenses['high'+side]=((-.64,.83*y,.53),(-4.42,3.91*y,1.806),1.57)
    c.lenses['low'+side]=((-.80,1.0*y,-.425),(-4.42,3.91*y,1.794),1.57)
    c.lenses['tail'+side]=((-1,.54*y,.077),(-5.637,.0,3.382),3.24)
    c.lenses['next'+side]=((-.93,-.36*y,.16),(-4.48,3.68*y,1.845),2.38)
    c.lenses['rake'+side]=((-.85,.37*y,.072),(-4.48,3.68*y,1.813),2.38)
for job in c.jobs:
    raw,span=job.split(':')
    lens=raw.rstrip('!')
    for f in map(int,span.split(',')):
        assert 349<=f<=456
        c.capture(raw,f)
        p=c.out/(raw.replace('!','Rake')+f'-{f:04}.json')
        saved=json.loads(p.read_text())
        assert saved['source']==REVISION and saved['frame']==f and saved['capture']==c.sha(program)
        assert saved['image']==c.sha(p.with_suffix('.png')) and saved['lens']==lens
        if 'optic'in saved:
            assert saved['optic']==c.sha(__file__)
            continue
        assert c.s.frame_current==f and not saved['tanks']
        assert all(abs(c.s.objects['SM_TJ_AirBrake_'+q].rotation_euler.x)<1.e-6 for q in 'LR')
        saved.update(optic=c.sha(__file__),field=c.lenses[lens])
        p.write_text(json.dumps(saved,indent=1)+'\n')
assert c.sha(c.source)==REVISION
