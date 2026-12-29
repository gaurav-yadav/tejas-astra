"""Opposite-side grip, rear collar and low strap checks for V82. Use a fresh pair root."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import study

DETAIL = {
    'reverse': ((3.329,.142,2.357),(3.238,.0,2.323),.204,1.38),
    'under': ((3.334,-.059,2.274),(3.229,0.,2.318),.173,1.41),
    'rearBoot': ((3.368,-.107,2.306),(3.275,0.,2.235),.208,1.52),
    'lowL': ((3.177,.118,2.322),(3.070,.037,2.266),.156,1.42),
    'lowR': ((3.182,-.036,2.324),(3.070,-.113,2.266),.163,1.42),
    'softSeat': study.DETAIL['seat'],
    'softGrip': study.DETAIL['centre'],
}
JOBS = tuple(v+'.day' for v in DETAIL)


def shoot():
    import render
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.JOBS = study.JOBS = JOBS
    # Move the broad top card to the side and point it off the centreline.
    # The eye, exposure, environment, materials and grade stay fixed per pair.
    look = render.look
    def side_light(at,direction):
        if tuple(direction)==(.06,-.04,-.41):
            return look((3.073,-.216,2.612),(-.32,-.1,.08))
        if tuple(direction)==(.2,0,-.113) and at[1]<0:
            # One of the small bounce cards now grazes the far collar.
            return look((3.341,-.092,2.250),(-.104,.084,.054))
        return look(at,direction)
    render.look = side_light
    study.capture(render)
    args = sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args = args[:-2]
    for job in args[3:] or JOBS:
        dest = Path(args[0])/(job+'.json')
        record = json.loads(dest.read_text(encoding='utf8'))
        record['reverse'] = render.sha(Path(__file__))
        dest.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
