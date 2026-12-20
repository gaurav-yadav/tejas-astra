"""Directions towards temporary review cameras, aim positions and
horizontal fields. Values refer to visual 36 only. No simulator data.
Every image uses the same scene frame across the four review tracks.
"""
TRACKS=['whole','station','paired','detail']
REVISION='12290193fd4d87ac0d2e5a987d5588b4eee5fad1b11250b9f4aadd46cc942146'
# Each tuple starts a new view. Fix the camera on the studio for the loaded
# poses and on the aircraft in the air. The first and last directions match
# for shots where a fixed reference matters more than a change of aspect.
CUTS={
 'whole':[
    (1,'parked','floor',((.74,1,.252),(-.624,.4,2.16),13.37),((.39,1,.247),(-.19,.08,2.14),14.344)),
    (145,'groundRoll','floor',((.332,-1,.119),(.06,-.02,2.24),14.37)),
    (241,'lift','air',((.33,1,-.32),(.03,-.11,1.67),14.53),((.263,1,-.669),(.04,-.11,1.614),14.445)),
    (349,'bank','air',((-.648,-1,.436),(-.45,.6,2.19),13.48),((-1,-.73,.491),(-.706,.563,2.01),12.22)),
    (457,'extend','air',((-.393,-1,-.53),(.026,-.15,2.374),14.34),((-.25,-1,-.387),(.038,-.051,1.95),14.48)),
    (577,'finish','floor',((-1,.902,.217),(-.713,-.493,1.784),12.494),((-1,.783,.23),(-.767,-.497,1.874),12.379))],
 'paired':[
    (1,'otherSide','floor',((1,-.85,.23),(-.981,-.37,2.348),12.35),((.68,-1,.254),(-.548,-.31,2.275),13.568)),
    (145,'tread','floor',((-1,.202,.038),(-1.539,1.346,.627),2.622)),
    (241,'pairedLift','air',((.46,-1,-.659),(-.1,.091,1.466),14.46),((.106,-.835,-.806),(-.154,.263,1.256),14.517)),
    (349,'overhead','air',((.43,1,.996),(-.313,.343,2.23),14.105),((-.096,1,.887),(-.128,.032,2.253),14.681)),
    (457,'pairedReach','air',((.331,1,-.754),(-.004,-.133,1.687),14.227),((.446,1,-.409),(-.11,-.12,1.531),14.103)),
    (577,'foot','floor',((-1,-.136,.021),(-1.535,0,.626),4.314)),
    (614,'otherFinish','floor',((.098,-1,.455),(-4.74,-.577,2.32),2.61))],
 'detail':[
    (1,'rim','floor',((.647,1,.267),(3.11,-.201,2.613),3.604)),
    (145,'lamp','floor',((1,.271,.088),(2.591,.03,.76),3.491)),
    (241,'nose','air',((.298,-1,-.462),(3.324,0,1.066),4.511)),
    (349,'rear','air',((-1,.069,.202),(-3.763,0,2.339),9.629)),
    (457,'wells','cross',((.346,0,-1.),(-1.105,0,1.353),5.49)),
    (577,'leaves','floor',((-.65,.06,1.386),(-4.692,0,2.298),3.835))],
 'station':[(1,'atSeat','eye',None)]}
# Head turns and zoom only. The eye does not translate. Hold the
# overhead rim across the complete 25 to 145 canopy cycle.
GLANCES=[(1,-32,20,102),(145,-32,20,102),(207,0,-17,92),(220,0,-17,92),
    (267,0,-30,61),(324,0,-30,61),(371,15.2,-29.25,52.5),
    (388,15.2,-29.25,52.5),(440,-15.2,-29.25,52.5),(457,-15.2,-29.25,52.5),
    (497,0,-33.3,61),(553,0,-33.3,61),(599,0,-54,75),(613,0,-54,75),
    (662,0,-17,92),(673,0,-17,92)]
def tween(x,y,t):
    if isinstance(x,tuple):return tuple(tween(a,b,t) for a,b in zip(x,y,strict=True))
    return round(x+t*(y-x),7)
def gaze(frame):
    for (a,*pre),(b,*post)in zip(GLANCES,GLANCES[1:]):
        if frame<=b:
            t=(frame-a)/(b-a)
            return tween(tuple(pre),tuple(post),t*t*t*(10+t*(-15+t*6)))
def shot(track,frame):
    assert track in TRACKS and 1<=frame<=673
    shots=CUTS[track]
    ix=max(i for i,cut in enumerate(shots)if cut[0]<=frame)
    start,key,anchor,field,*end=shots[ix]
    if anchor=='eye':field=gaze(frame)
    elif end:
        stop=673 if ix==len(shots)-1 else shots[ix+1][0]-1
        t=(frame-start)/(stop-start)
        field=tween(field,end[0],t*t*(3-2*t))
    return key,anchor,field
def filekey(track,f):
    return shot(track,f)[0]+('Pair' if track=='paired' else '')+f'-{f:04d}'
