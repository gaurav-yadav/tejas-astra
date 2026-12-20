"""Alternate port and underside samples of the saved 36 main covers.
Use -- covers36 960 8 port+:289,292,295,300,304,306,308,313,337 ...
No changes to key timing or aircraft lighting in the Blend file.
"""
from pathlib import Path
from types import ModuleType
import sys,bpy,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from cameras import REVISION
stage=here.parent/'capture.py'
c=ModuleType('bays')
c.__file__=str(stage)
exec(compile(stage.read_text().split('\nfor job in jobs:')[0],str(stage),'exec'),c.__dict__)
assert c.info['sha256']==REVISION
c.lenses.update(port=((.153,.504,-.95),(-1.01,.294,1.31),3.84),
                near=((.346,0.,-1.),(-1.105,0,1.353),4.02),
                star=((.153,-.504,-.95),(-1.01,-.294,1.31),3.84))
for arg in c.jobs:
    view,poses=arg.split(':')
    for f in map(int,poses.split(',')):
        assert 241<=f<=565
        c.s.frame_set(f)
        c.capture(view,f)
        p=c.out/(view.replace('+','Pair')+f'-{f:04}.json')
        data=json.loads(p.read_text())
        assert data['source']==REVISION and data['frame']==f and data['image']==c.sha(p.with_suffix('.png'))
        assert data['lens']==view.strip('+')and data['tanks']==('+'in view)and data['capture']==c.sha(stage)
        if 'optic'in data:
            assert data['optic']==c.sha(__file__)
            continue
        data.update(optic=c.sha(__file__),field=c.lenses[data['lens']])
        p.write_text(json.dumps(data,indent=1)+'\n')
assert c.sha(c.source)==REVISION
