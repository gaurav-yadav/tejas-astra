"""Check both ends of the fin at three frames on the saved 36.
Use -- fin36 960 8 lowR:349,373,421 crestR:349,373,421 ...
"""
from pathlib import Path
from types import ModuleType
import sys,json
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home))
from cameras import REVISION
stage=home.parent/'capture.py'
c=ModuleType('fin')
c.__file__=str(stage)
exec(compile(stage.read_text().split('\nfor job in jobs:')[0],str(stage),'exec'),c.__dict__)
assert c.info['sha256']==REVISION
for side,sg in [('L',1),('R',-1)]:
    c.lenses['foot'+side]=((-.655,sg*.75,.49),(-5.93,0,2.851),1.25)
    c.lenses['crest'+side]=((-.63,sg*.95,.165),(-5.855,.0,4.092),2.36)
for key in c.jobs:
    view,steps=key.split(':')
    for f in map(int,steps.split(',')):
        c.capture(view,f)
        p=c.out/f'{view}-{f:04}.json'
        d=json.loads(p.read_text())
        assert d['frame']==f and d['lens']==view and d['source']==REVISION
        assert d['image']==c.sha(p.with_suffix('.png'))and d['capture']==c.sha(stage)
        if 'optic'in d:
            assert d['optic']==c.sha(__file__)
            continue
        d.update(optic=c.sha(__file__),field=c.lenses[view])
        p.write_text(json.dumps(d,indent=1)+'\n')
assert c.sha(c.source)==REVISION
