"""C14 paired close-ups. Reuse V84's original art_views.py for the shared groups."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import station
import art_views as prior

SHARED={key:row for key,row in prior.GROUPS.items() if key not in {'reverse','neutral'}}
EXTRA={
    'toes':(1600,32,('frontToe.day','frontOther.day','outerToe.day','overFeet.day')),
    'guide':(1700,36,('mould.day','mouldHi.day','runL.day','linL.day','linR.day','mid.day')),
    'dials':(1780,40,('keyRows.day','outboardR.day','keyRows.night','mould.night')),
    'cloth':(1680,36,('seat.day','pad.day','trackL.day','trackR.day','hip.day','rearBoot.day')),
    'outside':(1984,40,('lidL.day','lidR.day','glassL.day','glassR.day')),
    'shade':(2000,44,('stick.night','starboardBank.night','portIdle.night','portFull.night')),
}
GROUPS={**SHARED,**EXTRA}
JOBS=tuple(job for w,n,keys in GROUPS.values() for job in keys)
REPEAT=tuple(job for w,n,keys in SHARED.values() for job in keys)
NEW=tuple(job for w,n,keys in EXTRA.values() for job in keys)
DETAIL={
    'mould':((3.050,.151,2.486),(3.21,.243,2.39),.144,1.52),
    'mouldHi':((3.108,.21,2.614),(3.21,.241,2.392),.167,1.35),
    'outboardR':((3.259,-.178,2.374),(3.192,-.24,2.261),.214,1.34),
    'keyRows':((3.185,-.196,2.453),(3.204,-.244,2.271),.196,1.24),
    'linL':((3.118,.067,2.515),(3.204,.313,2.328),.382,1.69),
    'linR':((3.118,-.067,2.515),(3.204,-.313,2.328),.382,1.69),
    'overFeet':((3.05,.046,2.353),(3.39,0.,2.188),.436,1.57),
    'outerToe':((3.250,.041,2.24),(3.373,.127,2.188),.251,1.4),
    'frontToe':((3.235,.101,2.276),(3.377,.121,2.194),.208,1.21),
    'frontOther':((3.235,-.101,2.276),(3.377,-.121,2.194),.208,1.21),
    'runL':((3.206,.125,2.446),(3.310,.258,2.272),.244,1.43),
    'trackL':((3.075,.169,2.644),(3.147,.252,2.272),.321,.84),
    'trackR':((3.075,-.169,2.644),(3.147,-.252,2.272),.321,.84),
    'rearBoot':prior.reverse.DETAIL['rearBoot'],
}
# One pair per side. Compare the canopy position without moving the camera.
EXTERIOR={state+side:(frame,(3.136,0.,2.426),ray,span)
          for state,frame in [('lid',73),('glass',1)]
          for side,ray,span in [('L',(-.64,1.,.95),1.74),('R',(-.39,-.27,1.25),1.91)]}


def shoot():
    import bpy
    import render
    args=sys.argv[sys.argv.index('--')+1:]
    if args[-2:]==['--cycles-device','METAL']:
        args=args[:-2]
    jobs=args[3:]
    if not bpy.app.background or not jobs or not set(jobs)<=set(NEW):
        raise ValueError('Use the shared V84 rig or request a new group in a background session')
    prior.study.setup(render)
    render.DETAIL.update(DETAIL)
    render.EXTERIOR.update(EXTERIOR)
    render.JOBS=prior.study.JOBS=NEW
    prior.study.capture(render)
    for job in jobs:
        path=Path(args[0])/(job+'.json')
        data=json.loads(path.read_text(encoding='utf8'))
        data['views']=render.sha(Path(__file__))
        path.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    shoot()
