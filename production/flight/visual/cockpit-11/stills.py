"""Matched V82 and V83 photographs of the whole saved aircraft. No asset writes."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import rim_parts
import study
import reverse

# Width, samples and shot names. Two copies of any batch must use the same device.
GROUPS = {
    'pilot': (3440,40,('lap.day','pilot.day','left.day','right.day')),
    'seat': (2070,40,('seat.day','front.day','diagonal.day','web.day')),
    'shoulder': (1840,36,('upperL.day','upperR.day','hardware.day','slider.day')),
    'cloth': (1808,36,('strap.day','hip.day','lowL.day','lowR.day','pad.day')),
    'rim': (1944,40,('linerL.day','linerR.day','outerL.day','outerR.day')),
    'side': (1860,34,('portIdle.day','portFull.day','starboardBank.day')),
    'shade': (1776,36,('softSeat.day','softL.day','softR.day')),
    'night': (2000,40,('lap.night','linerL.night','linerR.night','seat.night')),
    'glass': (1824,36,('crewL.day','crewR.day','capL.day','capR.day')),
    'outside': (2080,36,('aboveL.day','aboveR.day','parked.day','farSide.day')),
}
JOBS = tuple(job for _,_,batch in GROUPS.values() for job in batch)
UPPER = {
    'front': ((3.316,0.,2.628),(2.832,0.,2.551),.651,1.25),
    'hardware': ((2.996,.011,2.659),(2.756,.187,2.532),.414,1.20),
    'slider': ((3.124,-.035,2.693),(2.851,.114,2.565),.281,1.0),
    'diagonal': ((3.139,.294,2.661),(2.807,0.,2.493),.614,1.10),
}
DETAIL = {k:reverse.DETAIL[k] for k in ('lowL','lowR','softSeat')}
EXTERIOR = {'farSide': (73,(-.4,0,1.94),(.70,-1,.31),15.65)}
for side,s in (('L',1),('R',-1)):
    UPPER['upper'+side] = ((3.,s*.289,2.650),(2.735,s*.125,2.654),.39,1.28)
    DETAIL['liner'+side] = ((3.148,s*.04,2.606),(3.21,s*.348,2.343),.605,1.8)
    DETAIL['outer'+side] = ((3.33,-s*.056,2.686),(3.035,s*.365,2.359),.656,1.70)
    DETAIL['soft'+side] = DETAIL['liner'+side]
    EXTERIOR['crew'+side] = (73,(2.81,0.,2.641),(-.16,s,.05),1.079)
    EXTERIOR['cap'+side] = (1,(2.80,0.,2.64),(.10,s,.11),1.079)
    EXTERIOR['above'+side] = (73,(2.935,.075*s,2.495),(.58,s,.82),1.696)


def light(view):
    if view in UPPER:
        return 'upper'
    if view.startswith('soft'):
        return 'shade'
    if view.startswith('low'):
        return 'oblique'
    return 'ordinary'


def shoot():
    import bpy
    import render
    study.setup(render)
    render.DETAIL.update(DETAIL)
    render.DETAIL.update(UPPER)
    render.EXTERIOR.update(EXTERIOR)
    render.JOBS = study.JOBS = JOBS
    look,camera = render.look,render.camera
    # The ordinary night pilot view keeps the C08 grade. The two side
    # close-ups and the seat use an inspection bracket on the scratch copy.
    scene = bpy.context.scene
    daylight = scene.world
    exposure = scene.view_settings.exposure
    style = None
    def activate(view):
        nonlocal style
        style = light(view)
        bracket = {'seat':3.,'linerL':1.5,'linerR':1.5}
        scene.view_settings.exposure = exposure+(bracket.get(view,0.) if scene.world!=daylight else 0.)
        return camera(view)

    def fill(at,direction):
        if tuple(direction)==(.06,-.04,-.41):
            if style=='upper':
                return look((3.188,.208,2.788),(-.41,-.17,-.13))
            if style in ('shade','oblique'):
                return look((3.073,-.216,2.612),(-.32,-.1,.08))
        if style=='oblique' and tuple(direction)==(.2,0,-.113) and at[1]<0:
            return look((3.341,-.092,2.250),(-.104,.084,.054))
        return look(at,direction)
    render.camera,render.look = activate,fill
    study.capture(render)
    args = sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args = args[:-2]
    for job in args[3:] or JOBS:
        filename = Path(args[0])/(job+'.json')
        record = json.loads(filename.read_text(encoding='utf8'))
        record.update(cabin=render.sha(Path(__file__)),reverse=render.sha(Path(reverse.__file__)),
                      bounce=light(job.split('.')[0]))
        filename.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
