"""V89 paired floor and right console views.

Reuse the V88 pilot and pedal poses. Capture both halves of the older
right console views again, including the same dark-panel and rake setups.
"""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import recesses as spec
from recesses import require
import webbing_views as parent

station=parent.station
SHARED={k:parent.GROUPS[k] for k in ('pilot','seated','outside','light','shade','feet','toes')}
RECOVER={
    'bank':station.GROUPS['bank'],
    'shadows':(*station.GROUPS['light'][:2],('bank.day','bank.night','bank.rake')),
    'right':(*station.GROUPS['shade'][:2],('starboardBank.night',)),
    'dials':(*station.GROUPS['dials'][:2],('keyRows.day','outboardR.day','keyRows.night')),
}
FRESH={
    'edge':(1456,32,('rimR.day','tabR.day','lipRear.day')),
    'panel':(1536,32,('denseR.day','denseR.night')),
    'floor':(1512,32,('screwsL.day','screwsR.day')),
}
GROUPS={**SHARED,**RECOVER,**FRESH}
REPEAT=tuple(j for _,_,jobs in SHARED.values() for j in jobs)
ADDITIONS=tuple(j for _,_,jobs in FRESH.values() for j in jobs)
NEW=tuple(j for _,_,jobs in RECOVER.values() for j in jobs)+ADDITIONS
JOBS=REPEAT+NEW
DETAIL={
    'rimR':((3.194,-.118,2.318),(3.223,-.194,2.266),.090,1.64),
    'tabR':((3.283,-.123,2.346),(3.207,-.199,2.264),.147,1.46),
    'lipRear':((3.186,-.149,2.282),(3.224,-.188,2.265),.077,1.56),
    'denseR':((3.176,-.194,2.385),(3.279,-.225,2.272),.145,1.45),
    'screwsL':((3.227,.108,2.276),(3.363,.114,2.155),.207,1.55),
    'screwsR':((3.227,-.108,2.276),(3.363,-.114,2.155),.207,1.55),
}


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
    study=parent.study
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
