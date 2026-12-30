"""V92 · Recheck V87 obstruction cameras and inspect both decks in V91 and V92."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import deck_fit as spec
from deck_fit import require
import sight_views as parent
import flank_views as left

study=parent.study
station=parent.station
SHARED={k:parent.GROUPS[k] for k in ('pilot','seated','outside','light','shade','bank','right','reveal')}
SHARED['cloth']=(*parent.GROUPS['cloth'][:2],('trackL.day',))
RECOVER={
    'guide':(*station.GROUPS['guide'][:2],('mouldHi.day','mid.day','mould.day','runL.day')),
    'upright':(*left.GROUPS['junction'][:2],('wallL.day','wallFull.day','postL.day','elbowL.day')),
    'leftDark':(*left.GROUPS['lining'][:2],('postL.night',)),
    'rows':(*station.GROUPS['dials'][:2],('keyRows.day','keyRows.night')),
}
FRESH={
    'legends':(1504,32,('clearL.day','clearL.night','alongL.day')),
    'catches':(1568,32,('tips.day','tips.night','glints.day','shadowR.day')),
}
GROUPS={**SHARED,**RECOVER,**FRESH}
REPEAT=tuple(j for _,_,jobs in SHARED.values() for j in jobs)
ADDITIONS=tuple(j for _,_,jobs in FRESH.values() for j in jobs)
NEW=tuple(j for _,_,jobs in RECOVER.values() for j in jobs)+ADDITIONS
JOBS=REPEAT+NEW
DETAIL={
    'clearL':((3.198,.179,2.439),(3.345,.235,2.294),.165,1.50),
    'alongL':((3.246,.130,2.330),(3.343,.248,2.311),.132,1.40),
    'tips':((3.153,-.189,2.356),(3.226,-.231,2.278),.114,1.57),
    'glints':((3.167,-.143,2.315),(3.227,-.233,2.278),.120,1.62),
    'shadowR':((3.172,-.221,2.406),(3.229,-.230,2.273),.132,1.35),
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
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.JOBS=study.JOBS=ADDITIONS
    study.capture(render)
    for key in jobs:
        path=out/(key+'.json')
        data=json.loads(path.read_text(encoding='utf8'))
        data['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    shoot()
