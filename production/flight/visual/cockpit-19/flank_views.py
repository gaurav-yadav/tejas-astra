"""Matched V86 and V87. Preserve the documented pilot eye for the five R3 comparisons."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import flanks as spec
from flanks import require
import edge_views as parent

SHARED={key:parent.GROUPS[key] for key in (
    'pilot','seated','bank','left','light','shade','outside','guide','lip','shelf')}
FRESH={
    'junction':(1512,32,('elbowL.day','wallL.day','wallFull.day','postL.day','postR.day')),
    'lining':(1512,32,('braceL.day','braceR.day','wallR.day','postL.night','postR.night')),
}
GROUPS={**SHARED,**FRESH}
JOBS=tuple(job for _,_,group in GROUPS.values() for job in group)
NEW=tuple(job for _,_,group in FRESH.values() for job in group)
REPEAT=tuple(job for job in JOBS if job not in NEW)
DETAIL={'elbowL':((3.250,.147,2.346),(3.326,.252,2.310),.131,1.37)}
for side,s in (('L',1),('R',-1)):
    DETAIL['wall'+side]=((3.078,.113*s,2.435),(3.251,.309*s,2.310),.315,1.49)
    DETAIL['brace'+side]=((3.339,.096*s,2.422),(3.236,.307*s,2.307),.325,1.66)
    DETAIL['post'+side]=((3.189,.168*s,2.361),(3.351,.242*s,2.302),.214,1.43)
DETAIL['wallFull']=DETAIL['wallL']


def shoot():
    import bpy
    import render
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    require(bpy.app.background and jobs and set(jobs)<=set(NEW) and
            len(set(jobs))==len(jobs),'request a fresh angle')
    folder=Path(args[0]).absolute()
    require(folder.resolve()==folder and folder.is_relative_to(spec.ROOT/'.research')
            and all(not (folder/(key+ext)).exists() and not (folder/(key+ext)).is_symlink()
                    for ext in ('.json','.png') for key in jobs),'fresh research outputs')
    study=parent.v85.prior.study
    study.setup(render)
    render.DETAIL.update(DETAIL)
    # Preserve the left camera even at full travel. C08 otherwise uses its slot camera.
    camera=render.camera
    render.POWER['wallFull']=1.
    render.camera=lambda view:camera('wallL' if view=='wallFull' else view)
    render.JOBS=study.JOBS=NEW
    study.capture(render)
    for key in jobs:
        path=folder/(key+'.json')
        record=json.loads(path.read_text(encoding='utf8'))
        record['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
