"""V91 · fixed views of the right seat crown, exposed dial group and pedal surrounds."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import sight as spec
from sight import require
import arch_views as parent

study=parent.parent.parent.study
station=parent.parent.station
SHARED=dict(parent.SHARED)
RECOVER={
    'bank':(*station.GROUPS['bank'][:2],('closeR.day','edgeBank.day','rightTop.day')),
    'right':(*station.GROUPS['shade'][:2],('starboardBank.night',)),
    'feet':station.GROUPS['feet'],
    'toes':station.GROUPS['toes'],
    'cloth':(*station.GROUPS['cloth'][:2],('trackL.day','trackR.day','pad.day','hip.day')),
}
FRESH={
    'reveal':(1584,36,('rimCheck.day','rimCheck.night','corner.day')),
    'bolster':(1488,32,('form.day','edge.day')),
    'hood':(1456,32,('hoodL.day','hoodR.day')),
}
GROUPS={**SHARED,**RECOVER,**FRESH}
REPEAT=tuple(j for _,_,jobs in SHARED.values() for j in jobs)
ADDITIONS=tuple(j for _,_,jobs in FRESH.values() for j in jobs)
NEW=tuple(j for _,_,jobs in RECOVER.values() for j in jobs)+ADDITIONS
JOBS=REPEAT+NEW
DETAIL={
    'rimCheck': ((2.875,0.,2.656),(3.169,-.221,2.297),.245,1.36),
    'form': ((3.406,-.102,2.512),(3.085,-.204,2.326),.294,1.60),
    'edge': ((3.297,-.100,2.434),(3.134,-.194,2.335),.243,1.68),
    'corner': ((2.944,-.025,2.494),(3.132,-.207,2.335),.301,1.58),
}
for key,sign in (('L',1),('R',-1)):
    DETAIL['hood'+key]=((3.304,.134*sign,2.254),(3.449,.184*sign,2.208),.116,1.24)

def shoot():
    import bpy
    import render
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    require(bpy.app.background and jobs and set(jobs)<=set(ADDITIONS) and
            len(set(jobs))==len(jobs),'use the earlier rigs for shared groups')
    out=Path(args[0]).absolute()
    require(out.resolve()==out and out.is_relative_to(spec.ROOT/'.research') and
            all(not (out/(key+ext)).exists() and not (out/(key+ext)).is_symlink()
                for ext in ('.json','.png') for key in jobs),'fresh local outputs')
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.JOBS=study.JOBS=ADDITIONS
    study.capture(render)
    for key in jobs:
        path=out/(key+'.json')
        data=json.loads(path.read_text(encoding='utf8'))
        data['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
