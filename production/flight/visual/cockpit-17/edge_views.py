"""Matched V85 / V86 evidence. Keep the original framing for every previous job."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cabin_parts as spec
import station_views as v85
from cabin_parts import require

# Use each job's V85 rig, resolution, device and sample limit unchanged.
SHARED={k:v85.GROUPS[k] for k in
        ('pilot','seated','bank','left','light','guide','dials','cloth','outside','shade')}
FRESH={
    'lip':(1584,32,('lipL.day','lipR.day','cutL.day','cutR.day')),
    'shelf':(1640,32,('shelfL.day','shelfR.day','shelfL.night','shelfR.night')),
    'case':(1480,30,('crestL.day','crestR.day','caseL.day','caseR.day')),
}
GROUPS={**SHARED,**FRESH}
JOBS=tuple(job for _,_,group in GROUPS.values() for job in group)
NEW=tuple(job for _,_,group in FRESH.values() for job in group)
REPEAT=tuple(job for job in JOBS if job not in NEW)
DETAIL={}
EXTERIOR={}
for side,s in (('L',1),('R',-1)):
    DETAIL['lip'+side]=((3.170,.129*s,2.38),(3.352,.232*s,2.298),.177,1.34)
    DETAIL['cut'+side]=((3.256,.176*s,2.329),(3.354,.22*s,2.293),.102,1.45)
    DETAIL['shelf'+side]=((3.110,.112*s,2.457),(3.34,.22*s,2.31),.255,1.55)
    EXTERIOR['crest'+side]=(73,(2.802,.21*s,2.513),(-.21,s,.27),.44)
    EXTERIOR['case'+side]=(73,(2.811,.21*s,2.507),(.26,s,.37),.404)


def shoot():
    import bpy
    import render
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    require(bpy.app.background and jobs and set(jobs)<=set(NEW),'request a new frame')
    folder=Path(args[0]).absolute()
    require(folder.resolve()==folder and folder.is_relative_to(spec.ROOT/'.research')
            and not any((folder/(key+ext)).is_symlink() for ext in ('.json','.png') for key in jobs),
            'fresh research outputs')
    study=v85.prior.study
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.EXTERIOR.update(EXTERIOR)
    camera=render.camera
    def frame(view):
        matrix,lens,aspect=camera(view)
        return matrix,lens,1.24 if view in EXTERIOR else aspect
    render.camera=frame
    render.JOBS=study.JOBS=NEW
    study.capture(render)
    for key in jobs:
        path=folder/(key+'.json')
        record=json.loads(path.read_text('utf8'))
        record['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
