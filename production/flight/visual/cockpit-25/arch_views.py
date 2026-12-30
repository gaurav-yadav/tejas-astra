"""Matched V89 and V90 with existing R3, seated, and R32 high camera positions."""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import arch as spec
from arch import require
import relief_views as parent

R32=spec.ROOT/'production/evidence/mac-visual-r32/captures.json'
POSE_SHA='48bff762c11c97fbe0e2766141841f299d6844ecd0252f8173753e7201ef5c4d'
SHARED={k:parent.GROUPS[k] for k in ('pilot','seated','outside','light','shade')}
FRESH={
    'offset':(2400,40,('A2.day','A3.day','crown.day','leftAlt.day','leftAlt.night')),
    'elbow':(1512,32,('lowR.day','angleR.day','returnR.day','angleR.night')),
    'lining':(1512,32,('linerR.day','glanceR.day','linerR.night','belowL.day')),
    'travel':(1696,36,('shut.day','crack.day','up.day','closing.day')),
    'follow':(1456,32,('liftShelf.day','raisedShelf.day','raisedLiner.day')),
}
GROUPS={**SHARED,**FRESH}
REPEAT=tuple(j for _,_,jobs in SHARED.values() for j in jobs)
NEW=tuple(j for _,_,jobs in FRESH.values() for j in jobs)
JOBS=REPEAT+NEW
DETAIL={
    'lowR': ((3.285,-.321,2.533),(3.459,-.375,2.479),.133,1.22),
    'angleR': ((3.362,-.222,2.535),(3.462,-.376,2.478),.114,1.36),
    'returnR': ((3.136,-.094,2.609),(3.465,-.356,2.518),.320,1.20),
    'linerR': ((3.245,-.108,2.662),(3.470,-.150,2.757),.209,1.42),
    'glanceR': ((3.247,-.309,2.634),(3.470,-.151,2.760),.210,1.42),
    'crown': ((2.875,0.,2.656),(3.452,-.143,2.699),.720,1.78),
    'leftAlt': ((2.875,0.,2.656),(3.452,-.236,2.572),.839,1.68),
    'belowL': ((3.136,.094,2.609),(3.465,.356,2.518),.320,1.20),
    'liftShelf': ((3.224,-.199,2.735),(3.46,-.448,2.488),.211,1.40),
    'raisedShelf': ((3.194,-.494,2.714),(3.455,-.611,2.386),.218,1.40),
    'raisedLiner': ((3.154,-.513,2.805),(3.467,-.829,2.65),.274,1.40),
}
# A fixed view from inside clears the glass reflection seen from behind the canopy.
TRAVEL={'shut':1,'crack':44,'up':73,'closing':126}
DETAIL.update({k:((3.104,-.107,2.668),(3.462,-.511,2.574),.872,1.65) for k in TRAVEL})
FOLLOW={'liftShelf':44,'raisedShelf':73,'raisedLiner':73}
EXTERIOR={k:(n,(3.456,-.459,2.56),(-1.,.31,.65),.91)
          for k,n in {**TRAVEL,**FOLLOW}.items()}


def poses():
    require(sha256(R32.read_bytes()).hexdigest()==POSE_SHA,'R32 camera index')
    data=json.loads(R32.read_text(encoding='utf8'))['poses']
    return {name:data[name+'-0001'] for name in ('A2','A3')}


def aspect(name):
    return DETAIL[name][-1] if name in DETAIL else 16/9


def shoot():
    import bpy
    import render
    from mathutils import Matrix
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    require(bpy.app.background and jobs and set(jobs)<=set(NEW) and
            len(set(jobs))==len(jobs),'use the earlier rigs for shared groups')
    out=Path(args[0]).absolute()
    require(out.resolve()==out and out.is_relative_to(spec.ROOT/'.research') and
            all(not (out/(key+ext)).exists() and not (out/(key+ext)).is_symlink()
                for ext in ('.json','.png') for key in jobs),'fresh local outputs')
    study=parent.parent.study
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.EXTERIOR.update(EXTERIOR)
    render.JOBS=study.JOBS=NEW
    base=render.camera
    high=poses() if any(j in ('A2.day','A3.day') for j in jobs) else {}
    def camera(view):
        if view in high:
            frame=high[view]
            return Matrix(frame['transform']),frame['lens_mm'],aspect(view)
        return base(view)
    render.camera=camera
    study.capture(render)
    for key in jobs:
        path=out/(key+'.json')
        data=json.loads(path.read_text(encoding='utf8'))
        data['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
