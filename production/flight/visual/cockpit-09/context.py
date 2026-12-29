"""Additional checks for C09. Use a distinct output folder from study.py."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import study

JOBS = ('parked.day','farSide.day','halfPull.day','halfPush.day',
        'across.day','acrossLeft.day','acrossRight.day')
ACROSS = ((3.115,.089,2.457),(3.210,0.,2.283),.296,1.485)
INPUTS = dict(halfPull=(.5,0.),halfPush=(-.5,0.),across=(0.,0.),
              acrossLeft=(1.,-1.),acrossRight=(1.,1.))


def shoot():
    import render
    study.setup(render)
    render.EXTERIOR['farSide'] = (73,(-.4,0,1.94),(.70,-1,.31),15.65)
    study.STICK.update(INPUTS)
    render.DETAIL.update({key:ACROSS if key.startswith('across') else study.DETAIL['clearance']
                          for key in INPUTS})
    render.JOBS = study.JOBS = JOBS
    study.capture(render)
    args = sys.argv[sys.argv.index('--')+1:]
    for job in (args[3:] or JOBS):
        if job in JOBS:
            dest = Path(args[0])/(job+'.json')
            data = json.loads(dest.read_text(encoding='utf8'))
            data['context'] = render.sha(Path(__file__))
            dest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
